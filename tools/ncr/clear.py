# python3 clear.py ncrdir [tile,tile] -- run last, on the finished tiles. House outlines and street widths come from different sources and overlap by a metre or two in places: outlines are cut back so that nothing solid stands on a street,
# trees on the carriageway go, and every tile learns the streets next door that come near its border (text 'o': x0 z0 x1 z1 half width in decimetres from the middle, class). Running it again changes nothing
import sys,gzip,glob,os,json,struct,collections,numpy as np,shapely,multiprocessing as mp
from shapely.strtree import STRtree
src=open(os.path.dirname(os.path.abspath(__file__))+'/repair.py').read();D=sys.argv[1]
N='dem ground text nv hh type bn bx bz dx dz rc rf rw rn rk rd ra rb gx gz gh tx tz th px pz lt ln lx lz'.split();T16=set('dem bx bz dx dz gx gz tx tz px pz lx lz'.split());U16={'bn','rn'};U32={'ra','rb'};exec(src[src.index('def rd(k)'):src.index('area=lambda')])
ALL=[os.path.basename(f)[:-4] for f in glob.glob(D+'/*_*.bin')]
def streets(k): # at ground level: x0 z0 x1 z1 half width class, metres
    ix,iz=map(int,k.split('_'));t=rd(k);n=t['rk'].astype(int)
    if not len(n): return k,np.zeros((0,6))
    e=np.repeat(np.arange(len(n)),n);X=t['gx']/10.+ix*1024+512;Z=t['gz']/10.+iz*1024+512;H=t['gh']/10.;a=np.nonzero(e[:-1]==e[1:])[0];q=e[a];ok=(t['rc'][q]<=9)&((t['rf'][q]&8)==0)&(np.minimum(H[a],H[a+1])<2.6);a=a[ok];q=q[ok];return k,np.c_[X[a],Z[a],X[a+1],Z[a+1],t['rw'][q]/20.,t['rc'][q]]
def job(k):
    ix,iz=map(int,k.split('_'));cx,cz=ix*1024+512,iz*1024+512;S=np.concatenate([SEG[f'{ix+a}_{iz+b}'] for a in(-1,0,1) for b in(-1,0,1) if f'{ix+a}_{iz+b}' in SEG] or [np.zeros((0,6))]);S=S[(np.minimum(S[:,0],S[:,2])<cx+560)&(np.maximum(S[:,0],S[:,2])>cx-560)&(np.minimum(S[:,1],S[:,3])<cz+560)&(np.maximum(S[:,1],S[:,3])>cz-560)]
    if not len(S): return 0,0,0
    t=rd(k);C=S[:,:4]-[cx,cz,cx,cz];L=shapely.linestrings(C.reshape(-1,2,2));cl=S[:,5];R=shapely.buffer(L,S[:,4]+np.where(cl<=5,1.0,.4),quad_segs=2);T=STRtree(R);cut=gone=0
    n=t['nv'].astype(int);m=len(n);st=np.r_[0,np.cumsum(n)];sd=np.r_[0,np.cumsum(n-1)];P=[np.cumsum(np.r_[[[int(t['bx'][i]),int(t['bz'][i])]],np.c_[t['dx'][sd[i]:sd[i+1]],t['dz'][sd[i]:sd[i+1]]].astype(int)],0) for i in range(m)]
    if m:
        G=np.array([shapely.Polygon(p/10.) if len(p)>2 else None for p in P],object);G=np.where(shapely.is_valid(G),G,shapely.buffer(G,0));h=T.query(G,'intersects');by=collections.defaultdict(list)
        for i,j in h.T: by[i].append(j)
        A=shapely.area(G);out=[]
        for i in range(m):
            keep=[P[i]];js=by.get(i)
            if js and A[i]>2500: js=[j for j in js if cl[j]<8]
            if js:
                q=G[i].difference(shapely.union_all(R[js]))
                if G[i].area-q.area>.3:
                    cut+=1;keep=[]
                    for g in sorted(shapely.get_parts(q),key=lambda g:-g.area):
                        g=g.buffer(-.35,join_style=2).buffer(.35,join_style=2).simplify(.12) if g.geom_type=='Polygon' else g
                        for v in shapely.get_parts(g):
                            if v.geom_type!='Polygon' or v.area<(8 if not keep else 30) or v.area<.12*A[i]: continue
                            r=np.round(np.array(v.exterior.coords)[:-1]*10).astype(int);r=r[np.r_[True,np.any(np.diff(r,axis=0)!=0,axis=1)]]
                            if len(r)<3 or len(r)>250 or len(v.interiors): r=np.round(np.array(v.minimum_rotated_rectangle.exterior.coords)[:-1]*10).astype(int) if len(r)<3 else r[::max(1,len(r)//200+1)] if len(r)>250 else r
                            s0=np.sum(P[i][:,0]*np.roll(P[i][:,1],-1)-np.roll(P[i][:,0],-1)*P[i][:,1]);s1=np.sum(r[:,0]*np.roll(r[:,1],-1)-np.roll(r[:,0],-1)*r[:,1]);keep.append(r if s0*s1>0 else r[::-1])
                    gone+=not keep
            for j,p in enumerate(keep): out.append((i,p,j))
        I=np.array([o[0] for o in out],int);t['nv']=np.array([len(o[1]) for o in out],int)
        for c in('hh','type'): t[c]=t[c][I]
        t['bn']=np.array([t['bn'][i] if j==0 else 0 for i,_,j in out],int);t['bx']=np.array([o[1][0,0] for o in out]);t['bz']=np.array([o[1][0,1] for o in out]);d=[np.diff(o[1],axis=0) for o in out];d=np.concatenate(d) if d else np.zeros((0,2),int);t['dx'],t['dz']=d[:,0],d[:,1]
    K=STRtree(shapely.buffer(L,S[:,4]+np.where(cl<=5,1.0,.6),quad_segs=2));bx=shapely.box(-512,-512,512,512);rim=bx.buffer(14);o=[]
    for g,s in zip(L,S):
        c=np.array(g.coords)
        if np.abs(c).max()<=512: continue
        for v in shapely.get_parts(g.intersection(rim).difference(bx)):
            if v.geom_type=='LineString' and v.length>.2: a,b=v.coords[0],v.coords[-1];o+=[int(round(q)) for q in(a[0]*10,a[1]*10,b[0]*10,b[1]*10,s[4]*10,s[5])]
    t['text']['o']=o;off=lambda X,Z:(lambda b:(b.__setitem__(np.unique(K.query(shapely.points(X,Z),'intersects')[0]),False),b)[1])(np.ones(len(X),bool))
    ok=off(t['tx']/10.,t['tz']/10.);t['tx'],t['tz'],t['th']=(t[c][ok] for c in('tx','tz','th'));wr(k,t);tr=0;f=f'{D}/v/{k}.bin'
    if os.path.exists(f):
        raw=gzip.decompress(open(f,'rb').read());n=raw[0]|raw[1]<<8|raw[2]<<16;q=np.frombuffer(raw[8196:],np.uint8);g=lambda j:q[j*n:(j+1)*n].astype(int);Z=np.cumsum(g(0)<<8|g(1));X=g(2)<<8|g(3);H=g(4);ok=off(X/2+.25-512,Z/2+.25-512);tr=int(n-ok.sum())
        if tr: X,Z,H=X[ok],Z[ok],H[ok];n=len(X);dz=np.diff(np.r_[0,Z]);open(f,'wb').write(gzip.compress(bytes([n&255,n>>8&255,n>>16,raw[3]])+raw[4:8196]+b''.join(a.astype(np.uint8).tobytes() for a in(dz>>8,dz&255,X>>8,X&255,H)),9,mtime=0))
    return cut,gone,tr
if __name__=='__main__':
    with mp.get_context('fork').Pool(2) as p: SEG=dict(p.imap_unordered(streets,ALL,16))
    W=sys.argv[2].split(',') if len(sys.argv)>2 else ALL
    with mp.get_context('fork').Pool(2) as p: r=np.array(list(p.imap_unordered(job,W,4)))
    print('cut back',r[:,0].sum(),'taken away',r[:,1].sum(),'trees',r[:,2].sum())
