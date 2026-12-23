# The street graph for navigation. roads.pkl -> graph.bin (every through road of the region) and graph/<i>_<j>.bin (the small streets of one 6 km square,
# fetched only around the start and the end of a route). Run: python3 graph.py <outdir>, after roads.py, bake.py and hidden.mjs. Read by src/ncr/graph.js
import pickle,json,sys,os,gzip,time,shutil,numpy as np,struct
from collections import defaultdict
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import shapely
out=sys.argv[1]; CELL=6144; TS=1024; t0=time.time(); log=lambda *a: print(*a,f'{time.time()-t0:.0f}s',flush=True)
E,HN,deg,RL,LEN,O=pickle.load(open('roads.pkl','rb')); del HN,deg,RL; idx=set(json.load(open('tiles/index.json'))); hid=np.array(json.load(open('hidden.json')))
# streets the game really has: on a baked tile, and not one of the underpasses it leaves out
ends=np.array([[*e[8][0],*e[8][-1]] for e in E]); gone=set(cKDTree(ends).query(hid,distance_upper_bound=.5)[1].tolist())
nid={}; A=[];B=[];F=[];P=[];nm=[]; names={'':0}; NL=['']
for i,(a,b,cl,one,link,lv,w,name,p,unp) in enumerate(E):
    m=p[len(p)//2]
    if i in gone or f'{int(m[0]//TS)}_{int(m[1]//TS)}' not in idx or f'{int(p[0,0]//TS)}_{int(p[0,1]//TS)}' not in idx or f'{int(p[-1,0]//TS)}_{int(p[-1,1]//TS)}' not in idx: continue
    if a==b and LEN[i]<40: continue
    if name not in names: names[name]=len(NL); NL.append(name)
    A.append(nid.setdefault(a,len(nid)));B.append(nid.setdefault(b,len(nid)));F.append(cl|bool(one)<<4|bool(link)<<5|(lv>0 and cl<6 and LEN[i]>45)<<6);P.append(p);nm.append(names[name])
del E,ends; A=np.array(A);B=np.array(B);F=np.array(F);nm=np.array(nm); N=len(nid); del nid; log('edges',len(A),'nodes',N)
def giant(a,b,f,n,sel):
    s=np.flatnonzero(sel); two=s[(f[s]&16)==0]; r=np.r_[a[s],b[two]]; c=np.r_[b[s],a[two]]; _,lab=connected_components(coo_matrix((np.ones(len(r),np.int8),(r,c)),shape=(n,n)),directed=True,connection='strong'); k=np.bincount(lab[a[s]]).argmax(); return lab==k
# roundabouts: small, round and drawn clockwise. The map data often forgets to call them one-way, so that is put right here
outg=defaultdict(list)
for i in np.flatnonzero((F&15)<=6): outg[A[i]].append(i)
h0=np.array([np.arctan2(*(p[1]-p[0])[::-1]) for p in P]); h1=np.array([np.arctan2(*(p[-1]-p[-2])[::-1]) for p in P]); ln=np.array([np.hypot(*np.diff(p,axis=0).T).sum() for p in P]); ring=np.zeros(len(A),bool); wrap=lambda a:(a+np.pi)%(2*np.pi)-np.pi; nr=0
for i in np.flatnonzero((F&15)<=6):
    if ring[i] or ln[i]>800: continue
    path=[i];L=ln[i];u=B[i];cur=i;good=False
    while L<800 and len(path)<40:
        if u==A[i]: good=True; break
        best=None;bt=-.7
        for j in outg.get(u,()):
            t=wrap(h0[j]-h1[cur])
            if t<1.3 and t>bt: bt=t;best=j
        if best is None or best in path: break
        path.append(best);L+=ln[best];u=B[best];cur=best
    if good and L>22:
        pts=np.concatenate([P[j][:-1] for j in path]); x,y=pts.T; ar=(x*np.roll(y,-1)-np.roll(x,-1)*y).sum()/2
        one=((F[path]&16)>0).all(); c=4*np.pi*ar/L**2
        if ar>0 and c>(.74 if one else .88) and (one or L<(800 if (F[path]&15).max()<6 else 260)): ring[path]=True; nr+=1
F=F|ring<<7|ring<<4; log('roundabouts',nr)
g=giant(A,B,F,N,np.ones(len(A),bool)); ok=g[A]&g[B]; log('kept in the connected part',ok.sum(),'of',len(ok)); q=np.flatnonzero(ok); A=A[q];B=B[q];F=F[q];nm=nm[q];P=[P[i] for i in q]
# streets become one edge from junction to junction
D=np.bincount(np.r_[A,B],minlength=N); adj=defaultdict(list)
for i,(a,b) in enumerate(zip(A.tolist(),B.tolist())):
    if D[a]==2: adj[a].append(i)
    if D[b]==2: adj[b].append(i)
def through(u):
    if D[u]!=2 or len(adj[u])!=2: return False
    i,j=adj[u]
    if i==j or F[i]!=F[j] or nm[i]!=nm[j]: return False
    return not F[i]&16 or (B[i]==u)!=(B[j]==u)
T=np.array([through(u) for u in range(N)]); used=np.zeros(len(A),bool); CA=[];CB=[];CF=[];CN=[];CP=[]
def walk(i,u): # follow the chain from edge i away from node u
    pts=[]; 
    while True:
        used[i]=True; fw=A[i]==u; pts.append(P[i] if fw else P[i][::-1]); u=B[i] if fw else A[i]
        if not T[u]: return u,pts,fw
        j=[k for k in adj[u] if k!=i][0]
        if used[j]: return u,pts,fw
        i=j
for rnd in (0,1):
    for i in range(len(A)):
        if used[i]: continue
        for u in (A[i],B[i]):
            if rnd==1 or not T[u]:
                v,pts,fw=walk(i,u); p=np.concatenate([pts[0],*[q[1:] for q in pts[1:]]])
                if F[i]&16 and not fw: u,v,p=v,u,p[::-1]
                CA.append(u);CB.append(v);CF.append(F[i]);CN.append(nm[i]);CP.append(p); break
A=np.array(CA);B=np.array(CB);F=np.array(CF);nm=np.array(CN);P=CP; ln=np.array([np.hypot(*np.diff(p,axis=0).T).sum() for p in P]); log('merged edges',len(A),'nodes',len(np.unique(np.r_[A,B])))
# the through network: tertiary and up, plus short streets that join two of them, as far as it hangs together by itself
c=F&15; main=c<=5; isM=np.zeros(N,bool); isM[A[main]]=isM[B[main]]=True; main|=(c<=9)&isM[A]&isM[B]&(ln<260); g=giant(A,B,F,N,main); lost=main&~(g[A]&g[B]); log('through edges',main.sum(),'moved to local files',lost.sum(),f'{ln[lost].sum()/1000:.0f} km, of class 0-2 {ln[lost&(c<=2)].sum()/1000:.1f} km'); main&=~lost
pos=np.zeros((N,2)); 
for a,b,p in zip(A,B,P): pos[a]=p[0]; pos[b]=p[-1]
pos=np.round(pos).astype(int); isM[:]=False; isM[A[main]]=isM[B[main]]=True; usedN=np.zeros(N,bool); usedN[A]=usedN[B]=True
def hilbert(x,y,k=17):
    x=x.copy();y=y.copy();d=np.zeros(len(x),np.int64); s=1<<(k-1)
    while s:
        rx=(x&s)>0; ry=(y&s)>0; d+=s*s*((3*rx)^ry); r=~ry; f=r&rx; x[f]=(1<<k)-1-x[f]; y[f]=(1<<k)-1-y[f]; x[r],y[r]=y[r].copy(),x[r].copy(); s>>=1
    return d
H=hilbert(pos[:,0]+65536,pos[:,1]+65536); cell=np.floor(pos/CELL).astype(int); new=np.full(N,-1); m=np.flatnonzero(isM); m=m[np.argsort(H[m])]; new[m]=np.arange(len(m)); M=len(m)
loc=np.flatnonzero(usedN&~isM); loc=loc[np.lexsort((H[loc],cell[loc,1],cell[loc,0]))]; new[loc]=M+np.arange(len(loc)); cells={}
for k,i in zip(range(len(loc)),loc): cells.setdefault((int(cell[i,0]),int(cell[i,1])),[M+k,0])[1]+=1
# names by how often they are used
cnt=np.bincount(nm,minlength=len(NL)); cnt[0]=1<<40; od=np.argsort(-cnt,kind='stable'); od=od[cnt[od]>0]; rk=np.zeros(len(NL),int); rk[od]=np.arange(len(od)); NL=[NL[i] for i in od]; nm=rk[nm]
zz=lambda v:v<<1 if v>=0 else (-v<<1)-1
class W:
    def __init__(s): s.b=bytearray()
    def u(s,v):
        v=int(v)
        while v>127: s.b.append(v&127|128); v>>=7
        s.b.append(v)
    def z(s,v): s.u(zz(int(v)))
def pack(own,base,n,edges):
    X,Y=W(),W(); x=y=0; o=pos[own]
    for px,py in o.tolist(): X.z(px-x);Y.z(py-y);x=px;y=py
    cA,cB,cF,cN,cK,cX,cY=[W() for _ in range(7)]; la=0;lm=0;lf=0; key=[]
    def kind(v): return 0 if base<=v<base+n else 1 if v<M else 2
    rows=[]
    for i in edges:
        a,b=new[A[i]],new[B[i]]; p=P[i]; 
        if not F[i]&16 and (kind(a),a)>(kind(b),b): a,b=b,a; p=p[::-1]
        rows.append((a,b,i,p))
    rows.sort(key=lambda r:(kind(r[0]),r[0],r[1]))
    for a,b,i,p in rows:
        for col,v,first in ((cA,int(a),1),(cB,int(b),0)):
            k=kind(v)
            if k==0: d=v-base-(la if first else int(a)-base if kind(a)==0 else la); col.u(zz(d)<<2)
            else: col.u(zz(v-lm)<<2|k); lm=v
            if first and k==0: la=v-base
        q=shapely.get_coordinates(shapely.simplify(shapely.linestrings(p),1.6)); q=np.round(q).astype(int); s=pos[A[i]] if new[A[i]]==a else pos[B[i]]; q=q[1:] if kind(b)==2 else q[1:-1] # an end that lives in another file is spelled out
        cF.b.append(int(F[i])); cN.u(nm[i]); cK.u(len(q)); 
        for (u,v) in q.tolist(): cX.z(u-s[0]);cY.z(v-s[1]);s=(u,v)
    raw=struct.pack('<4sII',b'SKG1',n,len(rows))+b''.join(struct.pack('<I',len(w.b))+bytes(w.b) for w in (X,Y,cA,cB,cF,cN,cK,cX,cY)); return raw
gz=lambda b:gzip.compress(b,9,mtime=0)
os.makedirs(out+'/graph',exist_ok=True); own=np.flatnonzero(isM); own=own[np.argsort(new[own])]; raw=pack(own,0,M,np.flatnonzero(main)); log('through network packed',M,'nodes')
by=defaultdict(list)
for i in np.flatnonzero(~main):
    a,b=A[i],B[i]; n=a if not isM[a] else b if not isM[b] else None; k=cell[n] if n is not None else np.floor(P[i][len(P[i])//2]/CELL); by[(int(k[0]),int(k[1]))].append(i)
sz=[]
for k in by: cells.setdefault(k,[M+len(loc),0])
for f in os.listdir(out+'/graph'): os.remove(f'{out}/graph/{f}')
for k,(b,n) in cells.items(): d=gz(pack(loc[b-M:b-M+n],b,n,by[k])); sz.append(len(d)); open(f'{out}/graph/{k[0]}_{k[1]}.bin','wb').write(d)
head=json.dumps({'n':M+len(loc),'m':M,'cell':CELL,'cells':{f'{k[0]}_{k[1]}':v for k,v in cells.items()},'names':NL},separators=(',',':'),ensure_ascii=False).encode(); d=gz(struct.pack('<4sI',b'SKGH',len(head))+head+raw); open(out+'/graph.bin','wb').write(d)
log('graph.bin',len(d),'local files',len(sz),'median',int(np.median(sz)),'max',max(sz),'sum',sum(sz),'names',len(NL))
