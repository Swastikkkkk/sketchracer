# Overture segments -> graph edges split at connectors, in local metres (x east, z south, origin India Gate), with bridge heights
import duckdb,numpy as np,pickle,heapq,time
from collections import defaultdict
from pyproj import Transformer
T=Transformer.from_crs(4326,32643,always_xy=True); OX,OY=T.transform(77.229510,28.612912); t0=time.time()
c=duckdb.connect(); c.execute("LOAD spatial")
CL={'motorway':0,'trunk':1,'primary':2,'secondary':3,'tertiary':4,'unclassified':5,'residential':6,'living_street':7,'service':8,'unknown':9,'pedestrian':10,'track':11,'footway':12,'cycleway':12,'path':12}
W1={0:11.2,1:10.6,2:10,3:8,4:7,5:6,6:5.6,7:4.6,8:4.2,9:4.2,10:5,11:3.2}; W2={0:14.5,1:14.5,2:13.5,3:10.5,4:8,5:6.4,6:5.6,7:4.6,8:4.4,9:4.4,10:5,11:3.2}
def sub(rules,a,b,key='value'): # rule value over [a,b]
    if not rules: return None
    m=(a+b)/2
    for r in rules:
        q=r['between']
        if q is None or (q[0]<=m<=q[1]): return r[key]
    return None
E=[];deg=defaultdict(int);RL=[];names={}
R=c.execute("select id,connectors,class,subclass,name,level_rules,road_surface,road_flags,width_rules,access_restrictions,subtype,st_aswkb(geometry) from 'seg.parquet'"); import struct
n=0
while True:
    rows=R.fetchmany(50000)
    if not rows: break
    for id_,con,cl,scl,name,lv,sf,fl,wr,ar,st,wkb in rows:
        k=struct.unpack_from('<I',wkb,5)[0]; p=np.frombuffer(wkb,'<f8',k*2,9).reshape(-1,2); x,y=T.transform(p[:,0],p[:,1]); P=np.stack([np.array(x)-OX,OY-np.array(y)],1); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; L=d[-1]
        if L<.5: continue
        if st=='rail':
            RL.append((cl,name,lv,P,d/L)); continue
        if cl not in CL or CL[cl]==12: continue
        ci=CL[cl]; one=any(a['access_type']=='denied' and a['when'] and a['when'].get('heading')=='backward' and not a['when'].get('mode') and not a['when'].get('using') for a in ar or [])
        if ci<2 and not one and cl=='motorway': one=True
        link=scl=='link' or (scl or '').endswith('link'); cuts=sorted({0.,1.}|{round(q['at'],7) for q in con or []}|{b for r in lv or [] if r['between'] for b in r['between']})
        ids={round(q['at'],7):q['connector_id'] for q in con or []}
        for a,b in zip(cuts,cuts[1:]):
            if (b-a)*L<.3: continue
            s=(d/L>a+1e-7)&(d/L<b-1e-7); pt=lambda f:(np.interp(f*L,d,P[:,0]),np.interp(f*L,d,P[:,1])); Q=np.array([pt(a),*P[s],pt(b)])
            na=ids.get(a) or f'{id_}:{a}'; nb=ids.get(b) or f'{id_}:{b}'; w=sub(wr,a,b) or (W1 if one else W2)[ci]
            if link: w=min(w,6.2)
            if ar and not wr and ci==1 and False: pass
            E.append([na,nb,ci,one,link,int(sub(lv,a,b) or 0),float(w),name or '',Q,sub(sf,a,b) in('gravel','dirt','unpaved')]); deg[na]+=1;deg[nb]+=1; n+=1
print('edges',len(E),'rail',len(RL),round(time.time()-t0))
# bridges: height at the nodes of an elevated edge, ramping down along through roads
Hn=defaultdict(float);adj=defaultdict(list); LEN=[float(np.hypot(*np.diff(e[8],axis=0).T).sum()) for e in E]
for i,e in enumerate(E):
    adj[e[0]].append((e[1],i)); adj[e[1]].append((e[0],i))
pq=[]
for i,e in enumerate(E):
    if e[5]>0:
        h=6.6*min(3,e[5]) if (e[2]<=5) else 3.
        if LEN[i]<26 and e[2]>=4: h=1.2 # culverts and drains
        for q in (e[0],e[1]):
            if h>Hn[q]: Hn[q]=h; heapq.heappush(pq,(-h,q,e[2]))
G=.052
while pq:
    h,u,cu=heapq.heappop(pq); h=-h
    if h<Hn[u]-1e-6 or h<.25: continue
    for v,i in adj[u]:
        e=E[i]
        if e[5]>0 or e[2]>cu+1 or e[2]>5: continue
        g=h-G*LEN[i]
        if g>Hn[v]+.05: Hn[v]=g; heapq.heappush(pq,(-g,v,cu))
pickle.dump((E,dict(Hn),dict(deg),RL,LEN,(OX,OY)),open('roads.pkl','wb')); import collections
print('raised nodes',sum(v>.3 for v in Hn.values()),'bridges',sum(e[5]>0 for e in E),collections.Counter(e[2] for e in E),round(time.time()-t0))
