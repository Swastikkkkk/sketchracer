# python3 street_trees.py ncrdir [tile,tile] -- run after repair.py, once. The canopy height map is some years old and has no young street trees. The greenness of October and November 2026 (sat.npz, Sentinel-2) does:
# trees are added along streets, on medians and in the yards between buildings where it is green now and no mapped crown stands near. Where they stand is measured to about 8 m; their height is the usual 5 to 9 m of such trees
import sys,gzip,glob,os,pickle,numpy as np,cv2,collections
src=open(os.path.dirname(os.path.abspath(__file__))+'/repair.py').read();import json,struct
D=sys.argv[1];N='dem ground text nv hh type bn bx bz dx dz rc rf rw rn rk rd ra rb gx gz gh tx tz th px pz lt ln lx lz'.split();T16=set('dem bx bz dx dz gx gz tx tz px pz lx lz'.split());U16={'bn','rn'};U32={'ra','rb'}
exec(src[src.index('def rd(k)'):src.index('def wr(k')])
S=np.load('/home/claude/ncr/sat.npz')['a'].astype(np.float32);ND=(S[...,3]-S[...,0])/(S[...,3]+S[...,0]+1);del S
E=pickle.load(open('/home/claude/ncr/roads.pkl','rb'))[0];RT=collections.defaultdict(list)
for i,e in enumerate(E):
    P=e[8];a=np.floor((P.min(0)-20)/1024).astype(int);b=np.floor((P.max(0)+20)/1024).astype(int)
    for u in range(a[0],b[0]+1):
        for v in range(a[1],b[1]+1): RT[u,v].append(i)
def nd(x,z): # bilinear
    u=np.clip((x+38912)/8-.5,0,ND.shape[1]-2);v=np.clip((z+32768)/8-.5,0,ND.shape[0]-2);i=u.astype(int);j=v.astype(int);u=u-i;v=v-j;return (ND[j,i]*(1-u)+ND[j,i+1]*u)*(1-v)+(ND[j+1,i]*(1-u)+ND[j+1,i+1]*u)*v
def job(k):
    ix,iz=map(int,k.split('_'));f=f'{D}/v/{k}.bin'
    if not os.path.exists(f): return 0,0
    raw=gzip.decompress(open(f,'rb').read());n=raw[0]|raw[1]<<8|raw[2]<<16;q=np.frombuffer(raw[4+8192:],np.uint8);g=lambda j:q[j*n:(j+1)*n].astype(int);Z=np.cumsum(g(0)<<8|g(1));X=g(2)<<8|g(3);HT=g(4);t=rd(k);R=np.random.default_rng((ix+100)*1000+iz+100)
    road=np.zeros((1024,1024),np.uint8);bld=np.zeros_like(road);O=np.array([ix*1024,iz*1024]);d=0
    for i in RT[ix,iz]:
        if E[i][5]>=0: cv2.polylines(road,[np.int32((E[i][8]-O)*16)],False,1,max(1,int(round(E[i][6]+2.6))),cv2.LINE_8,4)
    for i in range(len(t['nv'])):
        m=int(t['nv'][i]);p=np.zeros((m,2));p[0]=t['bx'][i],t['bz'][i];p[1:,0]=t['dx'][d:d+m-1];p[1:,1]=t['dz'][d:d+m-1];d+=m-1;cv2.fillPoly(bld,[np.int32((np.cumsum(p,0)/10+512)*16)],1,cv2.LINE_8,4)
    urb=cv2.blur(cv2.resize(bld.astype(np.float32),(128,128),interpolation=cv2.INTER_AREA),(27,27)); G=cv2.resize(t['ground'].reshape(512,512),(1024,1024),interpolation=cv2.INTER_NEAREST)
    bad=road|cv2.dilate(bld,np.ones((5,5),np.uint8))|(G==5)|(G==3)|(G==9);cr=np.zeros_like(road)
    for x,z in zip(X//2,Z//2): cv2.circle(cr,(int(x),int(z)),7,1,-1)
    bad|=cr;C=[]
    for i in RT[ix,iz]:
        e=E[i];P=e[8]
        if e[5]!=0 or e[2]>9: continue
        L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
        if L[-1]<14: continue
        s=np.arange(5+R.random()*3,L[-1]-5,7.5);s=s+R.uniform(-1.2,1.2,len(s));j=np.clip(np.searchsorted(L,s)-1,0,len(P)-2);u=(P[j+1]-P[j])/np.maximum(L[j+1]-L[j],1e-6)[:,None];c=P[j]+u*(s-L[j])[:,None]
        for sd in(-1,1): C.append(np.c_[c+np.c_[-u[:,1],u[:,0]]*sd*(e[6]/2+1.9+R.random(len(s))[:,None]*.6),np.zeros(len(s))])
    a=np.arange(6,1024,12.5);gx,gz=np.meshgrid(a,a);y=np.c_[gx.ravel(),gz.ravel()]+R.uniform(-4,4,(gx.size,2))+O;C.append(np.c_[y,np.ones(len(y))]);C=np.concatenate(C);l=C[:,:2]-O;ok=(l>1).all(1)&(l<1023).all(1);C=C[ok];l=l[ok].astype(int);v=nd(C[:,0],C[:,1]);U=urb[l[:,1]//8,l[:,0]//8];gr=G[l[:,1],l[:,0]]
    ok=(bad[l[:,1],l[:,0]]==0)&(U>.05)&np.where(C[:,2]==0,v>.29,(v>.36)&(gr!=1)&(gr!=8)&(R.random(len(C))<.7));C=C[ok];l=l[ok];v=v[ok];keep=[];occ=np.zeros_like(road)
    for i in range(len(C)):
        if occ[l[i,1],l[i,0]]: continue
        keep.append(i);cv2.circle(occ,(int(l[i,0]),int(l[i,1])),5,1,-1)
        if len(keep)>=2200: break
    lx=np.clip(X//2,0,1023);lz=np.clip(Z//2,0,1023);w=bld[lz,lx]==0
    if not keep and w.all(): return 0,n
    X=X[w];Z=Z[w];HT=HT[w] # no crown out of a wall
    C=C[keep];v=v[keep];h=np.clip(np.round(5+(v-.29)*9+R.uniform(-.6,1.8,len(v))),4,10).astype(int);X=np.r_[X,np.clip(((C[:,0]-O[0])*2),0,2047).astype(int)];Z=np.r_[Z,np.clip(((C[:,1]-O[1])*2),0,2047).astype(int)];HT=np.r_[HT,h];o=np.lexsort((X,Z));X,Z,HT=X[o],Z[o],HT[o];dz=np.diff(np.r_[0,Z]);m=len(X)
    b=bytes([m&255,m>>8&255,m>>16,raw[3]])+raw[4:4+8192]+b''.join(np.asarray(w).astype(np.uint8).tobytes() for w in(dz>>8,dz&255,X>>8,X&255,HT));open(f,'wb').write(gzip.compress(b,9,mtime=0));return len(keep),n
if __name__=='__main__':
    K=sys.argv[2].split(',') if len(sys.argv)>2 else [os.path.basename(f)[:-4] for f in glob.glob(D+'/*_*.bin')];import multiprocessing as mp;cv2.setNumThreads(1)
    with mp.get_context('fork').Pool(2) as p: r=np.array(p.map(job,K,8));print('added',r[:,0].sum(),'to',r[:,1].sum(),'worst tile',r[:,0].max())
