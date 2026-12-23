# Scanned CC0 trees (4M+ triangles) -> ~600 triangle card trees + 8-view impostors.
import json,numpy as np,cv2,ctypes,sys,os,glob,time
R=ctypes.CDLL('/home/claude/dl/rast.so');F=np.ctypeslib.ndpointer(np.float32,flags='C');U=np.ctypeslib.ndpointer(np.uint32,flags='C');B=np.ctypeslib.ndpointer(np.uint8,flags='C')
R.raster.argtypes=[F,F,F,U,ctypes.c_long,B,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,F,F,F]
OUT='/home/claude/sketchracer/public/a/trees/'
def load(m,node):
    d=f'ph/{m}/';g=json.load(open(d+m+'.gltf'));bins=[np.memmap(d+b['uri'],np.uint8,'r') for b in g['buffers']]
    def acc(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];t={5126:np.float32,5125:np.uint32,5123:np.uint16}[a['componentType']]
        o=v.get('byteOffset',0)+a.get('byteOffset',0);return np.frombuffer(bins[v['buffer']][o:o+a['count']*n*np.dtype(t).itemsize].tobytes(),t).reshape(-1,n)
    N=[n for n in g['nodes'] if n.get('name','').startswith(node)][0];T=np.array(N.get('translation',[0,0,0]),np.float32);out=[]
    for p in g['meshes'][N['mesh']]['primitives']:
        mt=g['materials'][p['material']];im=g['images'][g['textures'][mt['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['uri'];rgb=cv2.imread(d+im);nm=mt['name'].replace(m,'').strip('_');af=f'{d}alpha_{nm}.png'
        al=np.full(rgb.shape[:2],255,np.uint8)
        if os.path.exists(af): al=cv2.resize(cv2.imread(af,0),rgb.shape[1::-1])
        out.append(dict(name=nm,P=acc(p['attributes']['POSITION'])+T,N=acc(p['attributes']['NORMAL']),UV=acc(p['attributes']['TEXCOORD_0']),I=acc(p['indices']).reshape(-1,3).astype(np.uint32),T=np.dstack([rgb,al]).copy(),tex=d+im,fol=os.path.exists(af) or 'twig' in nm or 'leaves' in nm))
    return out
def render(prims,ax,ay,az,org,scale,W,H,aof,ss=4,sel=None):
    w,h=W*ss,H*ss;zb=np.full(w*h,-1e9,np.float32);col=np.zeros(w*h*3,np.float32);nor=np.zeros(w*h*3,np.float32);M=np.stack([ax,-ay,az],1).astype(np.float32)
    for k,p in enumerate(prims):
        I=p['I'] if sel is None else sel[k]
        if I is None or len(I)==0: continue
        V=(p['P']-org).astype(np.float32)@M;V[:,0]=V[:,0]*scale*ss+w/2;V[:,1]=V[:,1]*scale*ss+h/2
        R.raster(np.ascontiguousarray(V,np.float32),np.ascontiguousarray(p['SN'],np.float32),np.ascontiguousarray(p['UV'],np.float32),np.ascontiguousarray(I),len(I),p['T'],p['T'].shape[1],p['T'].shape[0],w,h,zb,col,nor)
    a=(zb>-1e8).astype(np.float32).reshape(h,w)
    # position back out for ambient occlusion
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32);X=(xx+.5-w/2)/scale/ss;Y=-(yy+.5-h/2)/scale/ss;Z=zb.reshape(h,w)*a
    P=org+X[...,None]*ax+Y[...,None]*ay+Z[...,None]*az;ao=aof(P) if aof else 1
    c=(col.reshape(h,w,3)/255)**2.2*np.atleast_3d(ao);n=nor.reshape(h,w,3);dn=lambda q:cv2.resize(q*np.atleast_3d(a),(W,H),interpolation=cv2.INTER_AREA)
    A=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA);C=dn(c)/np.maximum(A,1e-4)[...,None];Nn=dn(n);Nn/=np.maximum(np.linalg.norm(Nn,axis=2,keepdims=True),1e-4);return C,A,Nn
def bleed(C,A):
    # push colour into empty texels so mips do not fringe
    C=C*(A>.02)[...,None];w=(A>.02).astype(np.float32)
    out=C.copy();cw=w.copy();c,ww=C,w
    for r in (3,7,15,31,63): k=cv2.blur(c,(r,r));kw=cv2.blur(ww,(r,r));m=(cw<.5)&(kw>1e-4);out[m]=k[m]/kw[m][:,None];cw[m]=1
    out[cw<.5]=(C.sum((0,1))/max(w.sum(),1));return out
def save(name,C,A=None,q=82):
    im=np.clip((np.clip(C,0,1)**(1/2.2))*255+.5,0,255).astype(np.uint8)
    if A is not None: im=np.dstack([im,np.clip(A*255+.5,0,255).astype(np.uint8)])
    cv2.imwrite(OUT+name+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q])
meta=json.load(open(OUT+'trees.json')) if os.path.exists(OUT+'trees.json') else {}
def bake(key,m,node,K=128,near=True,fw=256,fh=512,tint=None):
    t0=time.time();pr=load(m,node);fol=[p for p in pr if p['fol']] or pr
    allP=np.concatenate([p['P'] for p in pr]);y0=allP[:,1].min();low=allP[allP[:,1]<y0+(allP[:,1].max()-y0)*.04];base=np.array([low[:,0].mean(),max(y0,-.05),low[:,2].mean()],np.float32)
    for p in pr: p['P']=p['P']-base
    fp=np.concatenate([p['P'][::7] for p in fol]);H=float(np.percentile(np.concatenate([p['P'][:,1][::5] for p in pr]),99.98));r=np.hypot(fp[:,0],fp[:,2]);nb=24;bi=np.clip((fp[:,1]/H*nb).astype(int),0,nb-1);Rh=np.array([np.percentile(r[bi==i],96) if (bi==i).sum()>30 else 0 for i in range(nb)]);Rh=np.convolve(np.pad(Rh,1,'edge'),[.25,.5,.25],'valid');ylo=float(np.percentile(fp[:,1],1));cen=np.array([fp[:,0].mean(),(ylo+H)/2,fp[:,2].mean()])
    def aof(P):
        b=np.clip(P[...,1]/H*nb,0,nb-1.01);i=b.astype(int);RR=np.maximum(Rh[i],.12);q=np.clip(np.hypot(P[...,0],P[...,2])/RR,0,1);return (.42+.58*q**1.3)*(.72+.28*np.clip((P[...,1]-ylo)/(H-ylo+1e-3),0,1)) if H>2 else .7+.3*np.clip(P[...,1]/H,0,1)
    for p in pr:
        s=p['P']-cen;s[:,1]=s[:,1]/(H-ylo)*2*Rh.max()*1.0+Rh.max()*.35;s/=np.maximum(np.linalg.norm(s,axis=1,keepdims=True),1e-5);p['SN']=(s if p['fol'] else p['N']).astype(np.float32)
        if tint is not None and p['fol']: p['T'][...,:3]=np.clip(((p['T'][...,:3]/255.)**2.2*np.array(tint[::-1]))**(1/2.2)*255,0,255).astype(np.uint8)
    rad=float(np.percentile(np.hypot(allP[:,0]-base[0],allP[:,2]-base[2]),99.9))
    # impostor views
    hh=H*1.02;ww=max(rad*2.04,hh*fw/fh);sc=min(fw/ww,fh/hh);hh=fh/sc;ww=fw/sc;rows=[];C=np.zeros((fh*2,fw*4,3),np.float32);A=np.zeros((fh*2,fw*4),np.float32);N=np.zeros_like(C)
    for v in range(8):
        a=v/8*2*np.pi;az=np.array([np.sin(a),0,np.cos(a)],np.float32);ax=np.array([np.cos(a),0,-np.sin(a)],np.float32);c,al,n=render(pr,ax,np.array([0,1,0],np.float32),az,np.array([0,hh/2-.01*H,0],np.float32),sc,fw,fh,aof,4)
        X,Y=(v%4)*fw,(v//4)*fh;C[Y:Y+fh,X:X+fw]=bleed(c,al);A[Y:Y+fh,X:X+fw]=al;N[Y:Y+fh,X:X+fw]=np.dstack([n@ax,n[...,1],n@az])
    save(key+'_i',C,np.clip(A*1.25,0,1));nn=np.where((A>.05)[...,None],N,np.array([0,0,1.]))*.5+.5;cv2.imwrite(OUT+key+'_n.webp',(nn[...,::-1]*255+.5).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,75])
    M=dict(h=H,r=rad,iw=ww,ih=hh)
    if near:
        trunk=[p for p in pr if 'trunk' in p['name']] or [p for p in pr if not p['fol'] and 'branch' not in p['name']];cp=[p for p in pr if not any(p is q for q in trunk)]
        cents=[(p['P'][p['I'][:,0]]+p['P'][p['I'][:,1]]+p['P'][p['I'][:,2]])/3 for p in cp];allc=np.concatenate(cents);rs=np.random.default_rng(3);S=allc[rs.choice(len(allc),min(50000,len(allc)),False)].astype(np.float32);S2=S*np.array([1,1.6,1],np.float32)
        _,_,cc=cv2.kmeans(S2,K,None,(3,25,1e-3),1,cv2.KMEANS_PP_CENTERS);lab=[]
        for c in cents:
            l=np.empty(len(c),np.int32);q=(c*np.array([1,1.6,1],np.float32)).astype(np.float32)
            for i in range(0,len(c),200000): d=(cc**2).sum(1)[None]-2*q[i:i+200000]@cc.T;l[i:i+200000]=d.argmin(1)
            lab.append(l)
        ts=128;cols=16;rowsn=int(np.ceil(K*2/cols));C=np.zeros((rowsn*ts,cols*ts,3),np.float32);A=np.zeros((rowsn*ts,cols*ts),np.float32);pos=[];nor=[];uv=[]
        for k in range(K):
            sel=[p['I'][l==k] for p,l in zip(cp,lab)];pts=np.concatenate([p['P'][s[:,0]] for p,s in zip(cp,sel)])
            if len(pts)<8: continue
            ce=pts.mean(0);w,v=np.linalg.eigh(np.cov((pts-ce).T));e=[v[:,2],v[:,1],v[:,0]]
            for pl in range(2):
                ax=e[0];ay=e[1] if pl==0 else e[2];ay=ay-ax*(ay@ax);ay/=np.linalg.norm(ay);az=np.cross(ax,ay);out=az@(ce-cen)
                if out<0: ay=-ay;az=-az
                qx=(pts-ce)@ax;qy=(pts-ce)@ay;x0,x1=np.percentile(qx,[.7,99.3]);y0_,y1=np.percentile(qy,[.7,99.3]);ex=max(x1-x0,.05)*1.1;ey=max(y1-y0_,.05)*1.12;o=ce+ax*(x0+x1)/2+ay*(y0_+y1)/2
                # anisotropic tile: scale axes so both extents fill it
                S0=ts/ex;pp=[dict(p) for p in cp];st=ex/ey
                for p in pp: d=(p['P']-o);p['P']=(o+d+np.outer(d@ay,ay)*(st-1)).astype(np.float32)
                c,al,_=render(pp,ax.astype(np.float32),ay.astype(np.float32),az.astype(np.float32),o.astype(np.float32),S0,ts,ts,None,3,sel);t=k*2+pl;X,Y=(t%cols)*ts,(t//cols)*ts
                ao=float(np.mean(aof(ce[None])));C[Y:Y+ts,X:X+ts]=bleed(c,al)*(.35+.65*ao);A[Y:Y+ts,X:X+ts]=al;A[Y:Y+ts,[X,X+ts-1]]=0;A[[Y,Y+ts-1],X:X+ts]=0
                q=[o-ax*ex/2-ay*ey/2,o+ax*ex/2-ay*ey/2,o+ax*ex/2+ay*ey/2,o-ax*ex/2+ay*ey/2];u0,u1,v0,v1=(X+.5)/(cols*ts),(X+ts-.5)/(cols*ts),1-(Y+ts-.5)/(rowsn*ts),1-(Y+.5)/(rowsn*ts);T=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
                for i in (0,1,2,0,2,3):
                    s=q[i]-cen;s[1]=s[1]/(H-ylo)*2*Rh.max()+Rh.max()*.35;s/=np.linalg.norm(s);pos+=list(q[i]);nor+=list(s);uv+=list(T[i])
        save(key,C,np.clip(A*1.35,0,1),80);nf=len(pos)//3
        # trunk tube from the scanned trunk's own cross-sections
        tp=np.concatenate([p['P'] for p in trunk]);top=np.percentile(tp[:,1],99);ys=[-.4,0,.02,.08,.2,.4,.65,.95];ring=[]
        for f in ys:
            y=max(f,0)*top;s=tp[np.abs(tp[:,1]-y)<top*.02+.05]
            if len(s)<10: continue
            if H<9 or 'jac' in key: s=s[np.hypot(s[:,0]-(ring[-1][0] if ring else 0),s[:,2]-(ring[-1][2] if ring else 0))<max(.5,H*.05)]
            if len(s)<10: break
            c=np.median(s,0);ring.append((c[0],f*top if f>=0 else -.5,c[2],float(np.median(np.hypot(s[:,0]-c[0],s[:,2]-c[2])))))
        n=8
        for a,b in zip(ring[:-1],ring[1:]):
            for i in range(n):
                q=[]
                for g,j in ((a,i),(a,i+1),(b,i+1),(b,i)): t=j/n*2*np.pi;q.append(((g[0]+np.cos(t)*g[3],g[1],g[2]+np.sin(t)*g[3]),(np.cos(t),.1,np.sin(t)),(j/n*2,g[1]*.5)))
                for i2 in (0,2,1,0,3,2): pos+=list(q[i2][0]);nor+=list(q[i2][1]);uv+=list(q[i2][2])
        M.update(nf=nf,pos=[round(float(x),3) for x in pos],nor=[round(float(x),2) for x in nor],uv=[round(float(x),4) for x in uv]);bk=cv2.imread(trunk[0]['tex']);cv2.imwrite(OUT+key+'_b.webp',cv2.resize(bk,(512,512),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,75])
    meta[key]=M;json.dump(meta,open(OUT+'trees.json','w'),separators=(',',':'));print(key,'h',round(H,1),'r',round(rad,1),'verts',len(M.get('pos',[]))//3,round(time.time()-t0,1),'s',flush=True)
if __name__=='__main__':
    JOBS=dict(fir_a=('fir_tree_01','fir_tree_01_a'),fir_b=('fir_tree_01','fir_tree_01_b'),pine_a=('pine_tree_01','pine_tree_01_a'),pine_c=('pine_tree_01','pine_tree_01_c'),jac=('jacaranda_tree','jac'),small=('tree_small_02','tree'),island=('island_tree_02','isl'),quiver=('quiver_tree_01','quiv'))
    for k in sys.argv[1:] or JOBS: bake(k,*JOBS[k])
