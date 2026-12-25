# Manipal University Jaipur, 1 km round the campus: live OpenStreetMap -> the inputs that tools/ncr/bake.py and graph.py read. Run in the data folder, see build.sh
#  roads.pkl streets, cut at the edge of the four tiles; g/roads.pkl the same, cut at the 1 km circle, for navigation
#  bld.parquet OSM footprints, and those of Overture where OSM has none, with measured heights; use.parquet, land.parquet, water.parquet, place.parquet
#  est.json what is known of the campus buildings (paint, floors); far.json what stands beyond the circle
import sys,os,json,pickle,re,collections,numpy as np,cv2,shapely,duckdb,shapely.affinity as af
from shapely.ops import split,unary_union
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from osm import *
N,NT,W,Wd,REL=read();S=2047.;R=1720.;ANG=-20.7 # the campus grid runs 20.7 degrees north of east
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__))));from campus import *
z=np.load('height4m.npz');HM=z['h'];HX=float(z['x0'])-OX;HZ=OY-float(z['y1']);poly=lambda w:shapely.Polygon([N[n] for n in Wd[w][2]]).buffer(0)
def height(g,q=85): # the measured height inside an outline
    a,b,c,d=g.bounds;xx,zz=np.meshgrid(np.arange(a+1,c,2),np.arange(b+1,d,2));k=shapely.contains_xy(g,xx.ravel(),zz.ravel());x=xx.ravel()[k];y=zz.ravel()[k]
    if not len(x): return 0
    return float(np.percentile(HM[np.clip(((y-HZ)/4).astype(int),0,HM.shape[0]-1),np.clip(((x-HX)/4).astype(int),0,HM.shape[1]-1)]/2.,q))
# ---- streets
CL={'motorway':0,'trunk':1,'trunk_link':1,'primary':2,'secondary':3,'tertiary':4,'tertiary_link':4,'unclassified':5,'residential':6,'living_street':7,'service':8,'pedestrian':10,'track':11};W2={0:11,1:11,2:9,3:7,4:8.4,5:6,6:5.2,7:4.6,8:4.6,10:4.4,11:3.2};use=collections.Counter()
RW=[w for w in W if CL.get(w[1].get('highway'))is not None and w[1].get('area')!='yes' and not (w[1]['highway']=='pedestrian' and w[1].get('tunnel:name'))]
for _,t,nn in RW:
    for n in dict.fromkeys(nn): use[n]+=1
    use[nn[0]]+=1;use[nn[-1]]+=1
def edges(clip):
    E=[];deg=collections.Counter();ex=0;box=shapely.box(-S,-S,S,S) if clip is None else clip
    for id,t,nn in RW:
        cl=CL[t['highway']];s=0;cuts=[i for i,n in enumerate(nn) if use[n]>1];cuts=sorted({0,len(nn)-1,*cuts})
        for a,b in zip(cuts,cuts[1:]):
            P=np.array([N[n] for n in nn[a:b+1]]);ln=shapely.LineString(P)
            if ln.length<.3: continue
            parts=[ln] if box.contains(ln) else [g for g in shapely.get_parts(ln.intersection(box)) if g.geom_type=='LineString' and g.length>1]
            for g in parts:
                Q=np.array(g.coords);e=[f'x{ex}a',f'x{ex}b'];ex+=1
                if np.allclose(Q[0],P[0]): e[0]=nn[a]
                if np.allclose(Q[-1],P[-1]): e[1]=nn[b]
                name=ROADS.get(id) or t.get('name','');name='' if re.search(r'(?i)subway|corridor|academic block|footway|footpath|tarck|track',name) else name;name=re.sub(r'\s*,.*','',name).replace('MUJ campus road','MUJ Campus Road').replace('MUJ Campus road','MUJ Campus Road');lv=int(float(t.get('layer','0'))) if t.get('bridge') else 0
                w=(12.4 if id=='758426673' and -125<Q[:,1].mean()<300 else 0) or WIDTH.get(id) or float(re.sub('[^0-9.]','',t.get('width',''))or 0) or (6.8 if t.get('oneway')=='yes' and cl==4 else W2[cl]);unp=cl==11 or t.get('surface') in('unpaved','dirt','gravel','sand','ground') or cl==6 and 100<Q[:,0].mean()<640 and 430<Q[:,1].mean()<640 or id in DIRT and Q[:,1].mean()<DIRT[id]
                E.append([e[0],e[1],cl,t.get('oneway')=='yes',t['highway'].endswith('link'),lv,w,name,Q,unp]);deg[e[0]]+=1;deg[e[1]]+=1
    LEN=[float(np.hypot(*np.diff(e[8],axis=0).T).sum()) for e in E];return E,{},dict(deg),[],LEN,(OX,OY)
E=edges(None);pickle.dump(E,open('roads.pkl','wb'));os.makedirs('g/tiles',exist_ok=True);G=edges(shapely.Point(0,0).buffer(R-22,64));pickle.dump(G,open('g/roads.pkl','wb'));json.dump([[1e6,1e6,1e6,1e6]],open('g/hidden.json','w'));print('streets',len(E[0]),'inside',len(G[0]),round(sum(G[4])/1000,1),'km')
# ---- buildings
HOTC=unary_union(zones(E[0])+[shapely.Point(236,1080).buffer(19)])
UNI=unary_union([poly(i) for i in CAMPUSAREA])
def pieces(g,L,out,seed=0): # an outline falls apart into sections of about L metres along the campus grid; courtyards end up between them
    g=af.rotate(g,-ANG,origin=(0,0));st=[g]
    while st:
        p=st.pop();a,b,c,d=p.bounds;hole=list(p.interiors);w,h=c-a,d-b
        if hole: q=shapely.Polygon(hole[0]);x=q.centroid.x if w>=h else None;y=q.centroid.y;cut=shapely.LineString([(x,b-9),(x,d+9)]) if x is not None else shapely.LineString([(a-9,y),(c+9,y)])
        elif max(w,h)>1.5*L or p.area<.62*w*h and p.area>260 and max(w,h)>L*.9:
            V=np.array(p.exterior.coords);ax=0 if w>=h else 1;lo,hi=(a,c) if w>=h else (b,d);m=(lo+hi)/2 if max(w,h)<3*L else lo+L*1.1;k=V[:,ax];k=k[(k>lo+8)&(k<hi-8)];m=k[np.argmin(abs(k-m))]+.01 if len(k) and abs(k-m).min()<L*.45 else m;cut=shapely.LineString([(m,b-9),(m,d+9)]) if ax==0 else shapely.LineString([(a-9,m),(c+9,m)])
        else: out.append(af.rotate(p,ANG,origin=(0,0)));continue
        st+=[q for q in shapely.get_parts(split(p,cut)) if q.area>12]
    return out
from grounds import B7W;LMS=unary_union([poly(o) for o in MODELS]).buffer(1);B=[];EST=[];have=[]
def add(g,cls,name,h,fl=None,paint=None,seed=0):
    if g.is_empty or g.area<7: return
    B.append((g,cls,name,h,fl));have.append(g)
    if paint is not None: q=g.representative_point();EST.append([q.x,q.y,paint,seed,0])
outer={i for _,t,m in REL if 'building' in t for k,i,ro in m if k=='way'};hostel=0;box=shapely.box(-2100,-2100,2100,2100)
items=[(id,t,poly(id)) for id,t,nn in W if 'building' in t and id not in outer and id not in SKIP and len(nn)>3]
for id,t,m in REL:
    if 'building' in t and any(k=='way' for k,_,_ in m): g=unary_union([poly(i) for k,i,ro in m if ro=='outer']);items.append((id,t,g.difference(unary_union([poly(i) for k,i,ro in m if ro=='inner']))))
for id,t,g in items:
    if g.is_empty or g.representative_point().within(LMS) or not g.within(box): continue
    g=max(shapely.get_parts(g),key=lambda q:q.area);c=g.centroid;K=CAMPUS.get(id);name=t.get('name','')
    if 'Faculty' not in name and 'Good Host' in t.get('operator','') or id in HOSTELS or re.match(r'Block B\d+|G-1',name):
        if id=='1141643440': g=max(shapely.get_parts(g.difference(shapely.Polygon(B7W).buffer(.6,join_style=2)).buffer(-.5,join_style=2).buffer(.5,join_style=2)),key=lambda q:q.area) # the low wing is a model
        P=pieces(g,HOSTELS.get(id,{}).get('L',17),[]);k0=HOSTELS.get(id,{});col=k0.get('paint',OLDSET);fl=k0.get('floors');big=max(P,key=lambda q:q.area);rng=np.random.default_rng(int(id)%9973);last=None;nm=NAMES.get(id,name)
        for q in sorted(P,key=lambda q:(round((q.centroid.x*np.cos(np.radians(ANG))+q.centroid.y*np.sin(np.radians(ANG)))/6),q.centroid.y)):
            m=height(q);h=(fl+int(rng.integers(-1,2) if k0.get('step') else 0)+int(q is big and bool(k0.get('step'))))*3.2+1 if fl else max(9.5,round(m/3.2)*3.2+1) if m>5 else 13.8
            w=[c for c in col if c!=last];last=w[int(rng.integers(len(w)))];add(q,'university',nm if q is big else '',h,None,last,200+int(rng.integers(32)))
        hostel+=len(P);continue
    m=height(g);lv=t.get('building:levels');h=float(re.sub('[^0-9.]','',t['height'])) if t.get('height') else None;K=K or {}
    h=K.get('h') or h or (m if m>2.2 else 0) or (float(lv)*3.3+.6 if lv else 0) or 3.4;name=NAMES.get(id,name);cls=K.get('cls') or {'apartments':'apartments','university':'university','commercial':'commercial','shed':'shed','transformer':'shed'}.get(t['building'])
    add(g,cls,name if len(name)<34 else '',h,None,K.get('paint',OCHRE if UNI.contains(g.representative_point()) else None),K.get('seed',9))
for k in EXTRA:
    g=shapely.Polygon(k['p']).buffer(0)
    if 'model' in k: have.append(g);continue
    if 'floors' in k:
        P=pieces(g,k['L'],[]);rng=np.random.default_rng(k['id']);last=None
        for q in sorted(P,key=lambda q:q.centroid.x+q.centroid.y*.3): w=[c for c in k['paint'] if c!=last];last=w[int(rng.integers(len(w)))];add(q,'university','',(k['floors']+int(rng.integers(-1,2)) if isinstance(k['floors'],int) else int(rng.integers(k['floors'][0],k['floors'][1]+1)))*3.2+1,None,last,200+int(rng.integers(32)))
    else: add(g,'commercial',k.get('name',''),k['h'],None,k['paint'],5)
no=len(B);T1=shapely.STRtree(have+[poly(o) for o in MODELS]+[shapely.Polygon(B7W)]);c=duckdb.connect();c.execute('load spatial');from grounds import GHSP;GHSZ=shapely.union_all([shapely.Polygon(grid([(a,e),(b,e),(b,f),(a,f)])) for a,b,e,f in GHSP])
def loc(b): return shapely.transform(shapely.from_wkb(bytes(b)),lambda a:np.c_[np.array(T.transform(a[:,0],a[:,1])[0])-OX,OY-np.array(T.transform(a[:,0],a[:,1])[1])])
from grounds import CANOPY as CPY,U as GU,V as GV;CPT=shapely.union_all([shapely.Polygon([np.array(p)+GU*i*(16.5 if k<7 else 11.2)+GV*j*3.8 for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]) for k,p in enumerate(CPY)])
for b,src,lv,cl in c.execute("select st_aswkb(geometry),src,num_floors,class from 'bld.src.parquet' where src!='OpenStreetMap'").fetchall():
    g=max(shapely.get_parts(loc(b)),key=lambda q:q.area)
    if not g.within(shapely.box(-3300,-3300,3300,3300)) or T1.query(g,'intersects').size and sum(g.intersection(T1.geometries[i]).area for i in T1.query(g,'intersects'))>.08*g.area: continue
    q=g.representative_point();sh=[s for s in SHEDS if shapely.Polygon(s).contains(q)]
    if min(np.hypot(q.x-x,q.y-y) for x,y in GATES)<17 or any(np.hypot(q.x-x,q.y-y)<r for _,_,x,z_,r in () ): continue
    if GHSZ.contains(q): continue # sheds of the building site
    if HOTC.distance(g)<1 or sh or CPT.intersects(g) or np.hypot(q.x+90,q.y+23)<16: continue # the last one is not there any more: a fence, a pavement and benches
    if not sh and UNI.contains(q): EST.append([q.x,q.y,OCHRE,int(abs(q.x*7+q.y))%255,0])
    m=height(g);B.append((g,'roof' if sh else None,'',2.6 if sh else m if m>2.2 else 3.2,None))
print('buildings',no,'from OSM of which hostel sections',hostel,'and',len(B)-no,'from Overture')
def out(f,rows,cols):
    c.execute(f"create or replace table t({cols},w blob)");c.executemany(f"insert into t values({','.join('?'*(cols.count(',')+2))})",rows) if rows else None;n=','.join(k.split()[0] for k in cols.split(','));c.execute(f"copy (select {n},st_geomfromwkb(w) as geometry from t) to '{f}' (format parquet)")
# no house stands on a street: outlines are cut back to 1.2 m from the edge of the wider ones, 0.5 m from a lane. What is left of a hut that was mostly road goes
CUT=[shapely.LineString(e[8]).buffer(e[6]/2+(1.2 if e[2]<=5 else .5)) for e in E[0] if e[2]<=9 and e[5]==0];CT=shapely.STRtree(CUT);n0=n1=0
for i in range(len(B)-1,-1,-1):
    g=B[i][0];h=CT.query(g,'intersects')
    if not len(h): continue
    q=g.difference(unary_union([CUT[j] for j in h]));q=max(shapely.get_parts(q),key=lambda p:p.area) if not q.is_empty else q;q=q if q.is_empty else q.buffer(-.4,join_style=2).buffer(.4,join_style=2).simplify(.15);q=q if q.is_empty else max(shapely.get_parts(q),key=lambda p:p.area)
    if q.is_empty or q.area<9 or q.area<.35*g.area: del B[i];n1+=1
    else: B[i]=(q,)+tuple(B[i][1:]);n0+=1
    no-=i<no and (q.is_empty or q.area<9 or q.area<.35*g.area)
print('buildings cut back from a street',n0,'taken away',n1)
I=Transformer.from_crs(32643,4326,always_xy=True);wkb=lambda g:shapely.to_wkb(shapely.transform(g,lambda a:np.c_[I.transform(a[:,0]+OX,OY-a[:,1])]))
near=[b for b in B if shapely.box(-2048,-2048,2048,2048).contains(b[0].centroid)];out('bld.parquet',[(b[1],None,b[2] or None,b[3],b[4],None,False,False,wkb(b[0])) for b in near],'class varchar,subtype varchar,name varchar,height double,num_floors int,min_height double,has_parts boolean,is_underground boolean')
# ---- ground: what the map says grows or is paved there
U=[]
for id,t,nn in W:
    if len(nn)<4 or nn[0]!=nn[-1] or id in GONE: continue
    k=t.get('landuse') or t.get('leisure') or t.get('natural') or t.get('amenity');v={'grass':'grass','flowerbed':'garden','forest':'wood','pitch':'pitch','parking':'pedestrian','motorcycle_parking':'pedestrian','groundwater_refill':'water','water':'water','swimming_pool':'water'}.get(k)
    if v=='pitch' and t.get('sport') not in('cricket',None): v='pedestrian'
    if v: U.append((v,wkb(poly(id))))
for id in CAMPUSAREA: U.append(('university',wkb(poly(id))))
bb=[b[0] for b in near[:no]]+[poly(o) for o in MODELS];U.append(('pedestrian',wkb(unary_union(bb).buffer(5))))
for q in shapely.get_parts(unary_union([shapely.LineString([N[n] for n in nn]).buffer(1.6) for id,t,nn in W if t.get('highway') in('footway','path','steps') and id not in GONE and len(nn)>1 and not t.get('tunnel') and np.hypot(*np.array(N[nn[0]]))<900 and 'corridor' not in t.get('name','').lower()])): U.append(('pedestrian',wkb(q)))
U+=[('pedestrian',wkb(shapely.Polygon(HKP)))]
out('use.parquet',[(k,None,b) for k,b in U if k not in('water','wood')],'class varchar,subtype varchar');out('land.parquet',[(k,None,b) for k,b in U if k=='wood'],'class varchar,subtype varchar');out('water.parquet',[('reservoir',None,b) for k,b in U if k=='water'],'class varchar,subtype varchar')
json.dump(EST,open('est.json','w'))
# ---- names of cafes and shops, put on the building they are in
c.execute("create or replace table pp as select name,cat,confidence,geometry from 'place.src.parquet'");TT=shapely.STRtree([b[0] for b in near])
c.execute("delete from pp where regexp_matches(lower(name),'sund[ae]r *one')")
for n,b_ in c.execute('select name,st_aswkb(geometry) from pp').fetchall(): # inside the campus only what is known to be there
    if UNI.contains(loc(b_).centroid): c.execute('delete from pp where name=?',[n])
for n,cat,x,z in SHOPS:
    p=shapely.Point(x,z);i=[j for j in TT.query(p.buffer(45),'intersects') if near[j][0].area>30];q=p
    if i: g=near[min(i,key=lambda j:near[j][0].distance(p))][0];q=g.representative_point() if not g.contains(p) else p
    a,b=I.transform(q.x+OX,OY-q.y);c.execute("delete from pp where name=?",[n]);c.execute("insert into pp values(?,?,0.99,st_point(?,?))",[n,cat,a,b])
c.execute("copy pp to 'place.parquet' (format parquet)")
# ---- beyond the four tiles: the buildings as plain boxes, the trees thinned out, for the view over the edge
A=[]
for g,_,_,h,_ in B:
    c0=g.centroid
    if max(abs(c0.x),abs(c0.y))<2054 or max(abs(c0.x),abs(c0.y))>3300 or g.area<25: continue
    (x,y),(w,d),a=cv2.minAreaRect(np.array(g.exterior.coords,np.float32));f=np.sqrt(min(1,g.area/max(w*d,1)));A.append([round(x),round(y),round(w*f*10),round(d*f*10),round(a*10),round(min(h,30)*10)])
q=np.load('trees2.src.npz');k=(np.maximum(abs(q['x']),abs(q['z']))>2050)&(np.maximum(abs(q['x']),abs(q['z']))<2850)&(q['h']>=3);x,y,h=q['x'][k],q['z'][k],q['h'][k];rng=np.random.default_rng(3);o=rng.permutation(len(x))[:1500];json.dump({'b':A,'t':[[round(float(x[i])),round(float(y[i])),int(h[i])] for i in o]},open('far.json','w'),separators=(',',':'));print('beyond',len(A),'buildings',k.sum(),'trees')
# trees stand in rows along both campus streets and the boulevard between the hostels, seen from the road; the canopy map is older than they are
q=dict(np.load('trees2.src.npz'));TX=[];rng=np.random.default_rng(11)
for id,z0,z1 in(('758426673',-330,425),('160118929',-90,425)):
    ln=shapely.LineString([N[n] for n in Wd[id][2]])
    for sd in(1,-1):
        s=0.
        while s<ln.length:
            s+=8.5+rng.uniform(-1.5,2.5);p,o=ln.interpolate(s),ln.interpolate(s+.5);w=12.4 if id=='758426673' and -125<p.y<300 else WIDTH[id];t=np.array([o.x-p.x,o.y-p.y]);l=np.hypot(*t)
            if l<.1 or not z0<p.y<z1: continue
            v=np.array([-t[1],t[0]])/l*sd*(w/2+3.0);a=(p.x+v[0],p.y+v[1])
            if sd*(1 if id=='758426673' else 1) and min(np.hypot(a[0]-x,a[1]-y) for x,y in GATES)>19: TX.append((*a,rng.uniform(4.5,8.5)))
from grounds import trees as gtrees;GT=gtrees(N,W,Wd,MODELS,np.random.default_rng(23));k=np.ones(len(q['x']),bool)
for i in range(len(k)): # the canopy map is older than the gardens: near what was planted from the picture its trees make room
    if abs(q['x'][i])<420 and abs(q['z'][i])<460 and np.hypot(GT[:,0]-q['x'][i],GT[:,1]-q['z'][i]).min()<3.2 or np.hypot(q['x'][i]-35.9,q['z'][i]+317.1)<85: k[i]=False
from grounds import plots as gplots,CANOPY
def bare(X,Z): # no tree on a court, a plaza or under a solar roof
    o=np.zeros(len(X),bool)
    for x,z,c,sn,w,h,r,ty in [p for p in gplots(N,W,Wd) if p[7] not in(0,9,12)]+[(x,z,.9354,-.3535,16.5 if i<7 else 11.5,4.6,0,1) for i,(x,z) in enumerate(CANOPY)]: o|=(np.abs((X-x)*c+(Z-z)*sn)<w+1.3)&(np.abs(-(X-x)*sn+(Z-z)*c)<h+1.3)
    return o
k&=~bare(q['x'],q['z']);GT=GT[~bare(GT[:,0],GT[:,1])];q={a:v[k] for a,v in q.items() if a in('x','z','h')};TX+=[tuple(t) for t in GT];print('garden trees',len(GT))
TX+=NEEMS
from grounds import ghstrees;TX+=ghstrees(N,Wd) # last, so that nothing before it changes
TX=np.array(TX);np.savez_compressed('trees2.npz',x=np.r_[q['x'],TX[:,0]].astype(np.float32),z=np.r_[q['z'],TX[:,1]].astype(np.float32),h=np.r_[q['h'],TX[:,2].astype(np.uint8)]);print('street trees',len(TX))
