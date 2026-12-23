# Scanned CC0 plants (up to 7M triangles, polyhaven.com) -> near crowns built from a few high-resolution sprays, decimated trunks, 8-view impostors.
# run in the folder that holds ph/ and rast.so (gcc -O3 -march=native -shared -fPIC tools/rast.c): python3 tools/bake_trees.py [kind ...]
import json,numpy as np,cv2,ctypes,sys,os,time
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.ndimage import gaussian_filter,map_coordinates
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../public/a/trees/')
R=ctypes.CDLL('/home/claude/dl/rast.so');F=np.ctypeslib.ndpointer(np.float32,flags='C');U=np.ctypeslib.ndpointer(np.uint32,flags='C');B=np.ctypeslib.ndpointer(np.uint8,flags='C')
R.raster.argtypes=[F,F,F,U,ctypes.c_long,B,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,F,F,F]
f32=lambda *a:np.array(a,np.float32)
def load(m,node):
    d=f'ph/{m}/';g=json.load(open(d+m+'.gltf'));bins=[np.memmap(d+b['uri'],np.uint8,'r') for b in g['buffers']]
    def acc(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];t={5126:np.float32,5125:np.uint32,5123:np.uint16}[a['componentType']]
        o=v.get('byteOffset',0)+a.get('byteOffset',0);return np.frombuffer(bins[v['buffer']][o:o+a['count']*n*np.dtype(t).itemsize].tobytes(),t).reshape(-1,n)
    N=[n for n in g['nodes'] if n.get('name','').startswith(node)][0];T=np.array(N.get('translation',[0,0,0]),np.float32);out=[]
    for p in g['meshes'][N['mesh']]['primitives']:
        mt=g['materials'][p['material']];im=g['images'][g['textures'][mt['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['uri'];rgb=cv2.imread(d+im);nm=mt['name'].replace(m,'').strip('_');al=np.full(rgb.shape[:2],255,np.uint8)
        for af in (f'{d}alpha_{nm}.png',f'{d}alpha_.png',f'{d}alpha_twig.png' if 'dead' in nm else ''):
            if af and os.path.exists(af): al=cv2.resize(cv2.imread(af,0),rgb.shape[1::-1]);break
        wood='trunk' in nm or 'bark' in nm or (nm=='' and any('leaves' in g['materials'][q['material']]['name'] for q in g['meshes'][N['mesh']]['primitives']))
        wood=wood or (nm=='branches' and not any('trunk' in x['name'] or x['name'].endswith(m) for x in g['materials']))
        I=acc(p['indices']).reshape(-1);out.append(dict(name=nm,wood=wood,leaf=not wood and 'branch' not in nm,P=acc(p['attributes']['POSITION'])+T,N=acc(p['attributes']['NORMAL']),UV=acc(p['attributes']['TEXCOORD_0']),I=I,T=np.dstack([rgb,al]).copy(),tex=d+im))
    return out
def render(prims,ax,ay,az,org,sx,sy,W,H,ss,aof=None,sel=None):
    # orthographic view, sx/sy: pixels per metre. returns linear colour, coverage, mean normal
    w,h=W*ss,H*ss;zb=np.full(w*h,-1e9,np.float32);col=np.zeros(w*h*3,np.float32);nor=np.zeros(w*h*3,np.float32);M=np.stack([ax,-ay,az],1).astype(np.float32)
    for k,p in enumerate(prims):
        m=None if sel is None else sel[k]
        if m is not None and not m.any(): continue
        t=(lambda a:a) if m is None else (lambda a:a.reshape(-1,3,a.shape[1])[m].reshape(-1,a.shape[1]))
        V=(t(p['P'])-org).astype(np.float32)@M;V[:,0]=V[:,0]*sx*ss+w/2;V[:,1]=V[:,1]*sy*ss+h/2;n=len(V)//3
        R.raster(np.ascontiguousarray(V,np.float32),np.ascontiguousarray(t(p['SN']),np.float32),np.ascontiguousarray(t(p['UV']),np.float32),np.arange(n*3,dtype=np.uint32),n,p['T'],p['T'].shape[1],p['T'].shape[0],w,h,zb,col,nor)
    a=(zb>-1e8).astype(np.float32).reshape(h,w);c=(col.reshape(h,w,3)/255)**2.2;n=nor.reshape(h,w,3)
    if aof is not None:
        yy,xx=np.nonzero(a);P=org+((xx+.5-w/2)/sx/ss)[:,None]*ax-((yy+.5-h/2)/sy/ss)[:,None]*ay+zb.reshape(h,w)[yy,xx][:,None]*az;c[yy,xx]*=aof(P)[:,None]
    dn=lambda q:cv2.resize(q*np.atleast_3d(a),(W,H),interpolation=cv2.INTER_AREA);A=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA);C=dn(c)/np.maximum(A,1e-4)[...,None];Nn=dn(n);return C,A,Nn/np.maximum(np.linalg.norm(Nn,axis=2,keepdims=True),1e-4)
def bleed(C,A):
    # push colour into empty texels so mips do not fringe
    c=C*(A>.02)[...,None];ww=(A>.02).astype(np.float32);out=c.copy();cw=ww.copy()
    for r in (3,7,15,31,63): k=cv2.blur(c,(r,r));kw=cv2.blur(ww,(r,r));m=(cw<.5)&(kw>1e-4);out[m]=k[m]/kw[m][:,None];cw[m]=1
    out[cw<.5]=C[A>.3].mean(0) if (A>.3).any() else 0;return out
def save(name,C,A,q): cv2.imwrite(OUT+name+'.webp',np.dstack([np.clip(np.clip(C,0,1)**(1/2.2)*255+.5,0,255),np.clip(A*255+.5,0,255)]).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])
def decimate(p,n):
    import bpy;I=p['I'].reshape(-1,3);me=bpy.data.meshes.new('t');me.from_pydata(p['P'].tolist(),[],I.tolist());uv=me.uv_layers.new();uv.data.foreach_set('uv',p['UV'][I.reshape(-1)].reshape(-1));o=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(o)
    w=o.modifiers.new('w','WELD');w.merge_threshold=.0005;d=o.modifiers.new('d','DECIMATE');d.ratio=min(1,n/len(I));d.use_collapse_triangulate=True;e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();e.calc_loop_triangles();P=np.empty(len(e.vertices)*3,np.float32);e.vertices.foreach_get('co',P);P=P.reshape(-1,3);N=np.empty(len(P)*3,np.float32);e.vertices.foreach_get('normal',N);N=N.reshape(-1,3)
    L=np.array([list(t.loops) for t in e.loop_triangles]).reshape(-1);vi=np.empty(len(e.loops),np.int32);e.loops.foreach_get('vertex_index',vi);u=np.empty(len(e.loops)*2,np.float32);e.uv_layers[0].data.foreach_get('uv',u);u=u.reshape(-1,2);bpy.data.objects.remove(o);return P[vi[L]],N[vi[L]],u[L]
meta=json.load(open(OUT+'trees.json')) if os.path.exists(OUT+'trees.json') else {}
if any('pos' in v for v in meta.values()): meta={}
def bake(key,m,node,K=150,remap=None,lum=None,fw=256,fh=512,ts=256,wood=420,sig=1.,size=1.,limbs=9,rigid=False,dens=.40):
    t0=time.time();rs=np.random.default_rng(3);pr=load(m,node);allP=np.concatenate([p['P'] for p in pr]);y0=allP[:,1].min();low=allP[allP[:,1]<y0+(allP[:,1].max()-y0)*.04];base=f32(low[:,0].mean(),max(y0,-.05),low[:,2].mean());del allP
    for p in pr: p['P']=(p['P']-base)*size
    # only the trunk and the biggest limbs stay solid, thin branches join the sprays
    for p in [p for p in pr if p['wood']]:
        _,inv=np.unique(np.round(p['P']*2000).astype(np.int64),axis=0,return_inverse=True);T=inv.reshape(-1)[p['I']].reshape(-1,3);n,cl=connected_components(coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),(inv.max()+1,)*2),False);tc=cl[T[:,0]];Q=p['P'][p['I']].reshape(-1,3,3);ar=np.bincount(tc,np.linalg.norm(np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]),axis=1),n);big=np.argsort(-ar)[:limbs];big=big[ar[big]>ar.max()*.02];k=np.isin(tc,big);I=p['I'].reshape(-1,3)
        if (~k).any(): pr.append(dict(p,wood=False,leaf=False,I=I[~k].reshape(-1)));p['I']=I[k].reshape(-1)
    fol=[p for p in pr if not p['wood']];woods=[p for p in pr if p['wood']]
    # split the crown into sprays, then move whole sprays to reshape it (needles stay undistorted)
    for p in fol: p['P']=p['P'][p['I']];p['N']=p['N'][p['I']];p['UV']=p['UV'][p['I']]
    cen=[p['P'].reshape(-1,3,3).mean(1) for p in fol];ac=np.concatenate(cen);rem=remap or (lambda q:q);sc=f32(1,1.5,1);S=ac[rs.choice(len(ac),min(60000,len(ac)),False)];S2=rem(S).astype(np.float32)
    _,_,cc=cv2.kmeans(S2*sc,K,None,(3,25,1e-3),1,cv2.KMEANS_PP_CENTERS);lab=[]
    if rigid:
        _,_,c0=cv2.kmeans(S*sc,900,None,(3,8,1e-3),1,cv2.KMEANS_PP_CENTERS);d0=(rem(c0/sc)-c0/sc).astype(np.float32)
    near=lambda q,c:np.concatenate([((c**2).sum(1)[None]-2*q[i:i+100000]@c.T).argmin(1) for i in range(0,len(q),100000)])
    for p,c in zip(fol,cen):
        if rigid: d=d0[near(c*sc,c0)];p['P']=(p['P'].reshape(-1,3,3)+d[:,None]).reshape(-1,3);c+=d
        elif remap: p['P']=rem(p['P']).astype(np.float32);c[:]=p['P'].reshape(-1,3,3).mean(1)
        lab.append(near((c*sc).astype(np.float32),cc))
    ac=np.concatenate(cen)
    for p in woods: p['P']=rem(p['P']).astype(np.float32)
    top=max(ac[:,1].max(),max([p['P'][:,1].max() for p in woods] or [0]));H=float(top);rad=float(np.percentile(np.hypot(ac[:,0],ac[:,2]),99.9))
    # leaf density grid: occlusion inside the crown, and normals that follow its lumps
    g=max(H,rad*2)/52;lo=f32(ac[:,0].min(),0,ac[:,2].min())-4*g;dim=((ac.max(0)-lo)/g+5).astype(int);D=np.zeros(dim,np.float32);sub=ac[rs.choice(len(ac),min(1500000,len(ac)),False)];np.add.at(D,tuple(((sub-lo)/g).astype(int).T),1);D/=np.percentile(D[D>0],75);D=np.minimum(D,2);D=gaussian_filter(D,.8)
    ix=np.stack(np.meshgrid(*[np.arange(n) for n in dim],indexing='ij')).astype(np.float32);AO=np.zeros_like(D);W=0
    for i in range(18):
        y=1-(i+.5)/18*1.5;a=i*2.39996;r=np.sqrt(max(0,1-y*y));dv=f32(np.cos(a)*r,y,np.sin(a)*r);T=np.zeros_like(D)
        for s in (1.2,2.4,3.8,5.5,7.5,10,13): T+=map_coordinates(D,ix+dv[:,None,None,None]*s,order=1,mode='constant')*(1.2+s*.18)
        w=1+.8*y;AO+=w*np.exp(-.30*sig*T);W+=w
    AO=.16+.84*AO/W;G=gaussian_filter(D,2.6);gr=-np.stack(np.gradient(G));cy=(ac[:,1].min()+H)/2;C3=np.stack([(ix[i]*g+lo[i])-[0,cy,0][i] for i in range(3)]);C3[1]*=1.6*rad/max(H-ac[:,1].min(),.1);C3/=np.linalg.norm(C3,axis=0)+1e-5;gr/=np.linalg.norm(gr,axis=0)+1e-4;NG=gr*.8+C3;NG[1]+=.12;NG/=np.linalg.norm(NG,axis=0)+1e-5
    smp=lambda Q,P:map_coordinates(Q,((P-lo)/g-.5).T,order=1,mode='nearest');aof=lambda P:smp(AO,P);nof=lambda P:np.stack([smp(NG[i],P) for i in range(3)],1).astype(np.float32)
    amb=float(np.percentile(aof(sub[::50]),97));AO=np.clip(AO/amb,0,1.05)
    for p in fol: p['SN']=nof(p['P'])
    for p in woods: p['ix']=p['P'],p['N'];p['P0']=p['P'];p['UV0']=p['UV'];
    wd=[dict(p,P=p['P'][p['I']],SN=p['N'][p['I']],UV=p['UV'][p['I']]) for p in woods]
    if lum: # leaf albedo: keep the scan's variation, set its mean
        s=np.zeros(3);n=0
        for p in fol:
            if p['leaf']: u=p['UV'][rs.integers(0,len(p['UV']),60000)]%1;t=p['T'][(u[:,1]*(p['T'].shape[0]-1)).astype(int),(u[:,0]*(p['T'].shape[1]-1)).astype(int)];t=t[t[:,3]>100];s+=((t[:,:3]/255.)**2.2).sum(0);n+=len(t)
        k=np.array(lum[::-1])/(s/n)
        for p in fol:
            if p['leaf']: p['T'][...,:3]=np.clip(((p['T'][...,:3]/255.)**2.2*k)**(1/2.2)*255,0,255).astype(np.uint8)
    # impostor views
    hh=H*1.02;ww=max(rad*2.06,hh*fw/fh);s=min(fw/ww,fh/hh);hh=fh/s;ww=fw/s;C=np.zeros((fh*2,fw*4,3),np.float32);A=np.zeros((fh*2,fw*4),np.float32);N=np.zeros_like(C);view=[]
    for v in range(8):
        a=v/8*2*np.pi;az=f32(np.sin(a),0,np.cos(a));ax=f32(np.cos(a),0,-np.sin(a));c,al,n=render(fol+wd,ax,f32(0,1,0),az,f32(0,hh/2-.01*H,0),s,s,fw,fh,3,aof)
        X,Y=(v%4)*fw,(v//4)*fh;C[Y:Y+fh,X:X+fw]=bleed(c,al);A[Y:Y+fh,X:X+fw]=al;N[Y:Y+fh,X:X+fw]=np.dstack([n@ax,n[...,1],n@az]);view.append((ax,az))
    if lum: vis=C[A>.5].mean(0);kk=np.clip(np.array(lum[::-1])*.74/vis,.3,2.5);C*=kk
    wr=lambda n,i,q:cv2.imwrite(OUT+key+n+'.webp',np.clip(i*255+.5,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q]);wr('_i',np.clip(C,0,1)**(1/2.2),80);wr('_a',np.repeat(np.clip(A*1.2,0,1)[...,None],3,2),78);nn=np.where((A>.05)[...,None],N,f32(0,0,1))*.5+.5;cv2.imwrite(OUT+key+'_n.webp',cv2.resize((nn[...,::-1]*255+.5).astype(np.uint8),(fw*2,fh),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,78]);print(key,'imp',round(time.time()-t0,1),flush=True)
    # near crown: every spray is drawn with one of a few photographed ones, from three sides
    fr=[]
    for k in range(K):
        pt=np.concatenate([c[l==k] for c,l in zip(cen,lab)])
        if len(pt)<12: continue
        ce=pt.mean(0);h=np.hypot(ce[0],ce[2]);o=f32(ce[0],0,ce[2])/h if h>.06*H*.3 else f32(1,0,0);sd=f32(-o[2],0,o[0]);up=f32(0,1,0);fm=np.stack([o,up,sd]);q=(pt-ce)@fm.T;a,b=np.percentile(q,[2,98],0);fr.append(dict(c=ce+((a+b)/2)@fm,f=fm,e=np.maximum(np.minimum((b-a)*1.22,3.2*np.sort(b-a)[1]),.04*H*.3),n=len(pt),top=ce[1]))
    vol=np.array([f['n']/np.prod(f['e'])**.67 for f in fr]);it=int(np.argmax([f['top'] for f in fr]));nT=5;order=np.argsort(-vol);E=np.log(np.array([f['e'] for f in fr]));cand=[i for i in order if i!=it and fr[i]['e'].max()<2.3*np.sort(fr[i]['e'])[1]][:max(12,len(fr)//3)];src=[cand[0]]
    while len(src)<min(nT,len(cand)): src.append(max(cand,key=lambda i:min(np.linalg.norm(E[i]-E[j]) for j in src)+.15*rs.random()))
    src=[it]+src;TX=np.zeros((ts*4,ts*4,3),np.float32);TA=np.zeros((ts*4,ts*4),np.float32);VW=((2,1,0),(0,1,2),(0,2,1));slot=[(i,j) for i in range(len(src)) for j in range(3 if i else 1)][:16];tile={}
    for t,(i,j) in enumerate(slot):
        f=fr[src[i]];a,b,d=VW[j];ax,ay=f['f'][a],f['f'][b];az=np.cross(ax,ay);U_=[rs.random(len(c)) for c in cen]
        for th in (.12,.2,.32,.5,.8,1.3): # as thin a slice of the crown as still covers half of the card: single twigs stay readable
            sel=[]
            for p,c,u in zip(fol,cen,U_): q=((c-f['c'])@f['f'].T)/(f['e']/2);r=np.linalg.norm(q,axis=1);sel.append((u<np.clip((1.08-r)/.22,0,1))&(np.abs(q[:,d])<th))
            c,al,_=render(fol,ax,ay,az,f['c'],ts*.98/f['e'][a],ts*.98/f['e'][b],ts,ts,2,None,sel)
            if al.mean()>dens: break
        c,al,_=render(fol,ax,ay,az,f['c'],ts*.98/f['e'][a],ts*.98/f['e'][b],ts,ts,4,lambda Q:.30+.80*np.clip(((Q-f['c'])@az)/f['e'][d]/th+.5,0,1)**1.3,sel);X,Y=t%4*ts,t//4*ts;al[[0,-1]]=0;al[:,[0,-1]]=0;TX[Y:Y+ts,X:X+ts]=bleed(c,al);TA[Y:Y+ts,X:X+ts]=al;tile[(i,j)]=t
    P=[];Nn=[];UV=[];Q=[];sz=ts*4
    for i,f in enumerate(fr):
        dd=[np.linalg.norm(np.log(f['e'])-np.log(fr[s]['e']))+rs.random()*.35 for s in src];dd[0]=9;si=0 if i==it else int(np.argmin(dd));fl=rs.random()<.5;tw=rs.normal(0,.16,3);jit=np.eye(3)+np.array([[0,tw[0],tw[1]],[-tw[0],0,tw[2]],[-tw[1],-tw[2],0]]);fm=(f['f']@jit.T).astype(np.float32);cv=[]
        for j in range(3):
            if (si,j) not in tile and si or si and j==1+(i&1): continue
            a,b,d=VW[j];t=tile[(si,j if si else 0)];X,Y=t%4*ts,t//4*ts;u0,u1,v0,v1=(X+1)/sz,(X+ts-1)/sz,1-(Y+ts-1)/sz,1-(Y+1)/sz;u0,u1=(u1,u0) if fl and a==2 else (u0,u1);ex,ey=fm[a]*f['e'][a]/2,fm[b]*f['e'][b]/2;sh=fm[d]*f['e'][d]*rs.uniform(-.12,.2)*(1 if d!=1 else -.5)
            q=np.array([f['c']+sh-ex-ey,f['c']+sh+ex-ey,f['c']+sh+ex+ey,f['c']+sh-ex+ey],np.float32);b0=len(P);P+=list(q);nq=nof(q*.75+f['c']*.25)*.8+nof(f['c'][None])*.5+rs.normal(0,.14,3);Nn+=list(nq/np.linalg.norm(nq,axis=1,keepdims=True));UV+=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)];Q+=[b0,b0+1,b0+2,b0,b0+2,b0+3]
    P,Nn,UV,Q=np.array(P,np.float32),np.array(Nn,np.float32),np.array(UV,np.float32),np.array(Q);ao=aof(P*.8+np.repeat(np.array([x.mean(0) for x in P.reshape(-1,4,3)]),4,0)*.2)
    # match brightness and cover of the far version
    TT=np.dstack([np.clip(np.clip(TX,0,1)**(1/2.2)*255,0,255),np.where(TA>.3,255,0)]).astype(np.uint8);TT=np.flipud(TT).copy();cm=[dict(P=P[Q],SN=np.repeat(ao[Q][:,None],3,1).astype(np.float32),UV=UV[Q],T=TT)];cs=[];ca=[];A3=A.copy()
    for v in range(0,8,2):
        ax,az=view[v];w,h=fw,fh;zb=np.full(w*h,-1e9,np.float32);co=np.zeros(w*h*3,np.float32);no=np.zeros(w*h*3,np.float32);M=np.stack([ax,f32(0,-1,0),az],1);V=(cm[0]['P']-f32(0,hh/2-.01*H,0))@M;V[:,:2]=V[:,:2]*s+f32(w/2,h/2);R.raster(np.ascontiguousarray(V,np.float32),cm[0]['SN'],cm[0]['UV'],np.arange(len(V),dtype=np.uint32),len(V)//3,TT,sz,sz,w,h,zb,co,no);a=zb>-1e8;cs.append(((co.reshape(-1,3)/255)**2.2*no.reshape(-1,3))[a].mean(0));ca.append(a.mean())
    al=A[:, :];w=al>.5;far=C[w].mean(0);cov=float(np.mean(ca)/w.mean());gain=np.clip(far/np.mean(cs,0),.25,3);TX*=gain
    save(key,TX,np.clip(TA*1.25,0,1),82)
    # trunk
    nf=len(P);wp=[];lay=[]
    if woods:
        tot=sum(len(p['I']) for p in woods)
        for li,p in enumerate(woods):
            q=dict(p,P=p['P0'],UV=p['UV0']);n=wood if len(woods)==1 else int(wood*(.62 if 'trunk' in p['name'] or len(woods)==1 else .38));a,b,c=decimate(q,n);wp.append((a,b,c,li));bk=cv2.imread(p['tex']);cv2.imwrite(OUT+f'{key}_b{li}.webp',cv2.resize(bk,(512,512),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,72])
    WP=np.concatenate([w[0] for w in wp]) if wp else np.zeros((0,3),np.float32);WN=np.concatenate([w[1] for w in wp]) if wp else WP;WU=np.concatenate([w[2] for w in wp]) if wp else np.zeros((0,2),np.float32);WL=np.concatenate([np.full(len(w[0]),w[3]) for w in wp]) if wp else np.zeros(0);wa=np.clip(aof(WP),.2,1) if len(WP) else np.zeros(0)
    ps=max(H,rad)*1.15;us=16. if len(WU) else 1
    blob=[np.round(np.concatenate([P,WP])/ps*32767).astype('<i2').tobytes(),np.round(UV*65535).astype('<u2').tobytes(),np.round(np.clip(WU/us,-1,1)*32767).astype('<i2').tobytes(),np.round(np.clip(np.concatenate([Nn,WN]),-1,1)*127).astype(np.int8).tobytes(),np.round(np.clip(np.concatenate([ao,wa]),0,1)*255).astype(np.uint8).tobytes(),WL.astype(np.uint8).tobytes(),Q.astype('<u2').tobytes()]
    open(OUT+key+'.bin','wb').write(b''.join(blob));meta[key]=dict(h=round(H,3),r=round(rad,3),iw=round(ww,4),ih=round(hh,4),ps=ps,us=us,nf=nf,nw=len(WP),ni=len(Q),nb=len(wp));json.dump(meta,open(OUT+'trees.json','w'),separators=(',',':'))
    print(key,'h',round(H,1),'r',round(rad,1),'cards',nf//4,'wood',len(WP)//3,'gain',gain.round(2),'cover',round(cov,2),'far rgb',far[::-1].round(3),round(time.time()-t0,1),'s',flush=True)
def full(y0,H,y1,w): # branches down to the ground, as on the edge of a wood
    def f(q): q=q.copy();t=np.clip((H-q[:,1])/(H-y0),0,None);n=H-t*(H-y1);k=(1+w*np.clip(t,0,1))*np.clip((H+.35-q[:,1])/(.22*(H-y0)),0,1)**.75;m=q[:,1]>y0*.3;q[:,1]=np.where(q[:,1]>y0,n,q[:,1]*y1/y0);q[:,0]*=np.where(m,k,1);q[:,2]*=np.where(m,k,1);return q
    return f
def dome(y0,H,b,t,w): # umbrella pine: crown pressed into a wide flat dome
    def f(q):
        q=q.copy();r=np.hypot(q[:,0],q[:,2]);u=np.clip((q[:,1]-y0)/(H-y0),0,1);c=q[:,1]>y0;q[:,1]=np.where(c,b+u*(t-b)*1.0-np.minimum((r*w)**2*.045,(t-b)*.55),q[:,1]*b/y0);k=np.where(c,w*(1-.45*u**2),1);q[:,0]*=k;q[:,2]*=k;return q
    return f
def column(y0,H,y1,w):
    def f(q): q=q.copy();t=np.clip((q[:,1]-y0)/(H-y0),0,1);r=np.hypot(q[:,0],q[:,2])+1e-4;R=w*np.sin(np.pi*np.clip(t*.86+.12,0,1))**.7;c=q[:,1]>y0*.6;k=np.where(c,np.minimum(1,(R*(r/(r+.8)))/r*1.0),1);q[:,0]*=k;q[:,2]*=k;q[:,1]=np.where(q[:,1]>y0,y1+t*(H-y1),q[:,1]*y1/y0);return q
    return f
JOBS=dict(
 spruce=dict(m='fir_tree_01',node='fir_tree_01_a',K=300,remap=full(5.4,18.6,.7,.55),lum=(.046,.070,.026)),
 fir=dict(m='fir_tree_01',node='fir_tree_01_b',K=230,remap=full(4.2,13.6,2.2,.25),lum=(.056,.080,.028)),
 pine=dict(m='pine_tree_01',node='pine_tree_01_c',K=250,lum=(.064,.076,.034)),
 sapling=dict(m='fir_sapling_medium',node='fir_sapling_medium',K=100,lum=(.060,.092,.030),wood=60),
 leaf=dict(m='tree_small_02',node='tree_small_02',K=250,lum=(.070,.108,.026)),
 ash=dict(m='jacaranda_tree',node='jac',K=330,lum=(.066,.094,.028),wood=700),
 umbrella=dict(m='pine_tree_01',node='pine_tree_01_b',K=270,rigid=True,remap=dome(4.6,14.2,7.2,10.2,2.0),lum=(.058,.082,.030)),
 cypress=dict(m='fir_tree_01',node='fir_tree_01_b',K=230,dens=.62,rigid=True,remap=column(4.2,13.6,.5,1.5),lum=(.034,.050,.022),sig=.6),
 bush=dict(m='searsia_lucida',node='searsia_lucida_a',K=46,lum=(.074,.098,.032),wood=80,fh=256),
 scrub=dict(m='searsia_burchellii',node='searsia_burchellii_large',K=60,lum=(.120,.122,.052),wood=160,fh=256),
 juniper=dict(m='island_tree_02',node='island_tree_02',K=90,lum=(.072,.082,.034),wood=300),
 dry=dict(m='wild_rooibos_bush',node='wild',K=20,lum=(.200,.150,.075),wood=24,limbs=3,fh=256))
if __name__=='__main__':
    for k in sys.argv[1:] or JOBS: bake(k,**JOBS[k])
