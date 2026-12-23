# real NCR -> streamed 1024 m tiles. x east, z south, metres from India Gate. Everything little-endian, arrays of one kind together so gzip works well
import duckdb,numpy as np,shapely,pickle,struct,gzip,os,sys,time,json
from shapely import STRtree; from pyproj import Transformer; from rasterio.features import rasterize; from rasterio.transform import Affine; from scipy.ndimage import distance_transform_edt
t0=time.time(); log=lambda *a:print(round(time.time()-t0),*a,flush=True)
TS=1024; OUT='tiles'; os.makedirs(OUT,exist_ok=True); T=Transformer.from_crs(4326,32643,always_xy=True)
E,HN,deg,RL,LEN,(OX,OY)=pickle.load(open('roads.pkl','rb')); c=duckdb.connect(); c.execute("LOAD spatial; SET geometry_always_xy=true; SET memory_limit='1500MB'")
def loc(g): 
    def f(a): x,y=T.transform(a[:,0],a[:,1]); return np.stack([np.array(x)-OX,OY-np.array(y)],1)
    return shapely.transform(g,f)
hz=np.load('height4m.npz'); HM=hz['h']; hx0,hy1=float(hz['x0']),float(hz['y1'])
def hsample(x,z): i=((OY-z)*-1+hy1)/4; j=(x+OX-hx0)/4; i=np.clip(i.astype(int),0,HM.shape[0]-1); j=np.clip(j.astype(int),0,HM.shape[1]-1); return HM[i,j]/2.
dem=np.load('dem.npz'); DH=dem['H']; dx0,dz0=float(dem['x0']),float(dem['z0'])
# ---- ground classes. 0 bare earth 1 lawn 2 paved ground 3 farmland 4 wood and scrub 5 water 6 river sand 7 concrete apron 8 garden/park 9 railway ballast
UC={'park':8,'garden':8,'village_green':8,'pitch':1,'grass':1,'golf_course':1,'green':1,'recreation_ground':1,'stadium':1,'track':0,'playground':0,'cemetery':1,'grave_yard':1,'meadow':1,'farmland':3,'farmyard':0,'plant_nursery':4,'orchard':4,'commercial':2,'retail':2,'industrial':2,'works':2,'pedestrian':2,'railway':9,'military':4,'construction':0,'landfill':0,'brownfield':0,'greenfield':0,'quarry':0,'bunker':6,'water_hazard':5,'school':0,'college':8,'university':8,'hospital':2,'institutional':8}
ZC={'commercial':1,'retail':2,'industrial':3,'works':3,'school':4,'college':4,'university':4,'education':4,'hospital':4,'institutional':4,'military':4,'residential':5,'religious':6}
def lay(f): r=c.execute(f"select coalesce(class,subtype),st_aswkb(geometry) from '{f}.parquet'").fetchall(); g=loc(shapely.from_wkb([bytes(b) for _,b in r])); return [a for a,_ in r],g
uc,ug=lay('use'); lc,lg=lay('land'); wc,wg=lay('water'); G=[];V=[]
POLY=(3,6)
for k,g in zip(uc,ug):
    if k in UC and shapely.get_type_id(g) in POLY: G.append(g);V.append(UC[k])
for k,g in zip(lc,lg):
    v={'wood':4,'forest':4,'scrub':4,'grassland':1,'grass':1,'heath':4,'wetland':4,'bare_rock':0}.get(k)
    if v is not None and shapely.get_type_id(g) in POLY: G.append(g);V.append(v)
for k,g in zip(wc,wg):
    ty=shapely.get_type_id(g)
    if ty in POLY and k not in('swimming_pool',): 
        if k=='river': G.append(shapely.buffer(g,55));V.append(6)
    elif ty in(1,5): g=shapely.buffer(g,{'river':22,'canal':9,'drain':4,'ditch':1.5,'stream':3}.get(k,2)); 
    else: continue
    wc2=k
WG=[shapely.buffer(g,{'river':22,'canal':9,'drain':4,'ditch':1.5,'stream':3}.get(k,2)) if shapely.get_type_id(g) in(1,5) else g for k,g in zip(wc,wg) if shapely.get_type_id(g)!=0]
G+=WG;V+=[5]*len(WG); G=np.array(G,object); V=np.array(V); ar=shapely.area(G); pr=np.where(V==5,2e12,np.where(V==6,1e12,0))-ar; od=np.argsort(pr); G=G[od];V=V[od]; GT=STRtree(G); log('ground polys',len(G))
zi=[i for i,k in enumerate(uc) if k in ZC and shapely.get_type_id(ug[i]) in POLY]; ZG=ug[zi]; ZV=np.array([ZC[uc[i]] for i in zi]); ZA=shapely.area(ZG); ZT=STRtree(ZG)
# ---- roads per tile
def rs(p): return p
RT={}
for i,e in enumerate(E):
    m=e[8][len(e[8])//2]; RT.setdefault((int(m[0]//TS),int(m[1]//TS)),[]).append(i)
nid={}
def node(k): return nid.setdefault(k,len(nid))
# ---- trees
tr=np.load('trees.npz'); tx=tr['x']+600000-OX; tz=OY-(tr['y']+3100000); th=tr['h']; tk=(np.floor(tx/TS).astype(np.int32)*1000+np.floor(tz/TS).astype(np.int32)); o=np.argsort(tk,kind='stable'); tx,tz,th,tk=tx[o],tz[o],th[o],tk[o]; log('trees',len(tx))
def trees(ix,iz): a,b=np.searchsorted(tk,ix*1000+iz),np.searchsorted(tk,ix*1000+iz,'right'); return tx[a:b],tz[a:b],th[a:b]
# ---- places (real shop and landmark names)
pl=c.execute("select name,cat,confidence,st_x(geometry),st_y(geometry) from 'place.parquet' where confidence>.55 and name is not null and length(name)<34").fetchall(); px,py=T.transform([p[3] for p in pl],[p[4] for p in pl]); px=np.array(px)-OX; pz=OY-np.array(py); PT={}
for i in range(len(pl)): PT.setdefault((int(px[i]//TS),int(pz[i]//TS)),[]).append(i)
log('places',len(pl))
# ---- metro and rail
RS=[]
for cl,name,lv,P,f in RL:
    el=any((r['value'] or 0)>0 for r in lv or []); ug_=any((r['value'] or 0)<0 for r in lv or []); 
    if ug_ and cl in('subway','light_rail','monorail'): continue
    RS.append((cl,el,P))
RLT={}
for cl,el,P in RS:
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; n=max(1,int(d[-1]//400)); 
    for k in range(n):
        a,b=d[-1]*k/n,d[-1]*(k+1)/n; s=(d>a+.01)&(d<b-.01); Q=np.array([[np.interp(a,d,P[:,0]),np.interp(a,d,P[:,1])],*P[s],[np.interp(b,d,P[:,0]),np.interp(b,d,P[:,1])]]); m=Q[len(Q)//2]; RLT.setdefault((int(m[0]//TS),int(m[1]//TS)),[]).append((cl,el,Q))
log('rail',len(RS))
BT={'temple':5,'mosque':5,'church':5,'religious':5,'shrine':5,'gurdwara':5,'apartments':1,'residential':0,'house':0,'detached':0,'commercial':2,'office':2,'retail':4,'hotel':2,'industrial':3,'warehouse':3,'hangar':3,'school':6,'university':6,'college':6,'hospital':6,'government':6,'public':6,'train_station':6,'transportation':6,'hut':7,'shed':7,'roof':8,'garage':7,'parking':2}
c.execute("create temp table b as select id,class,name,height,num_floors,min_height,is_underground,st_xmin(geometry) x,file_row_number r from read_parquet('bld.parquet',file_row_number=true)") if 0 else None
STR=[float(a) for a in (sys.argv[1:3] if len(sys.argv)>2 else (76.84,77.60))]
only=None
if len(sys.argv)>3: only=[float(a) for a in sys.argv[3].split(',')] # x0,z0,x1,z1 metres
inv=Transformer.from_crs(32643,4326,always_xy=True)
IX0,IX1=(-38,37) if not only else (int(only[0]//TS),int(only[2]//TS)); IZ0,IZ1=(-32,32) if not only else (int(only[1]//TS),int(only[3]//TS)); idx={}; tot=dict(b=0,r=0,t=0,p=0,bytes=0,drop=0)
SC=4 # tile columns at once
for cx in range(IX0,IX1+1,SC):
    xa,xb=cx*TS,(min(cx+SC,IX1+1))*TS; lo=[inv.transform(x+OX,OY-z)[0] for x in(xa,xb) for z in(IZ0*TS,(IZ1+1)*TS)]; la=[inv.transform(x+OX,OY-z)[1] for x in(xa,xb) for z in(IZ0*TS,(IZ1+1)*TS)]
    r=c.execute(f"select coalesce(class,subtype),name,height,num_floors,min_height,has_parts,st_aswkb(geometry) from 'bld.parquet' where st_xmin(geometry)>{min(lo)-.003} and st_xmin(geometry)<{max(lo)+.001} and st_ymin(geometry)>{min(la)-.003} and st_ymin(geometry)<{max(la)+.001} and coalesce(is_underground,false)=false").fetchall()
    if not r: continue
    g=loc(shapely.from_wkb([bytes(q[6]) for q in r])); ty=shapely.get_type_id(g); g=np.where(ty==6,shapely.get_geometry(g,0),g); g=shapely.polygons(shapely.get_exterior_ring(g)); A=shapely.area(g); s=shapely.simplify(g,.45,preserve_topology=False); bad=shapely.is_empty(s)|(shapely.get_type_id(s)!=3); s=np.where(bad,g,s); s=np.where(shapely.get_num_coordinates(s)>120,shapely.simplify(s,1.5),s); ce=shapely.centroid(s); X=shapely.get_x(ce);Z=shapely.get_y(ce); IX=np.floor(X/TS).astype(int); IZ=np.floor(Z/TS).astype(int); keep=(IX>=cx)&(IX<min(cx+SC,IX1+1))&(A>7)&(shapely.get_type_id(s)==3); sel=np.nonzero(keep)[0]; log('col',cx,'buildings',len(sel))
    # height: tagged, else floors, else the satellite height inside the walls
    co,ci=shapely.get_coordinates(s[sel],return_index=True); cxx=X[sel][ci];czz=Z[sel][ci]; ph=np.zeros((len(co),3)); 
    for k,f in enumerate((.35,.62,.8)): ph[:,k]=hsample(cxx+(co[:,0]-cxx)*f,czz+(co[:,1]-czz)*f)
    st=np.r_[np.nonzero(np.r_[True,ci[1:]!=ci[:-1]])[0]]; mx=np.maximum.reduceat(ph.max(1),st); mean=np.add.reduceat(ph.mean(1),st)/np.diff(np.r_[st,len(ci)]); hs=mean*.45+mx*.55; HB=np.zeros(len(s)); HB[sel]=hs
    zq=np.zeros(len(s),int); qa,qb=ZT.query(ce[sel],predicate='within'); oo=np.argsort(-ZA[qb]); zq[sel[qa[oo]]]=ZV[qb[oo]]
    for iz in range(IZ0,IZ1+1):
        for ix in range(cx,min(cx+SC,IX1+1)):
            bi=sel[(IX[sel]==ix)&(IZ[sel]==iz)]; ri=RT.get((ix,iz),[]); x0,z0=ix*TS+TS/2,iz*TS+TS/2; tX,tZ,tH=trees(ix,iz)
            if not len(bi) and not ri and len(tX)<40: continue
            bg=s[bi]; names=[]; nm={}
            def sid(t):
                if not t: return 0
                if t not in nm: nm[t]=len(names)+1; names.append(t)
                return nm[t]
            # roads: narrow them where real walls stand closer, drop footprints that sit on a carriageway
            drop=np.zeros(len(bi),bool); W={}
            if len(bi) and ri:
                bt=STRtree(bg); pts=[];own=[]
                for i in ri:
                    P=E[i][8]; L=LEN[i]; d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; q=np.linspace(0,d[-1],max(3,int(L/7)))[1:-1]; pts.append(np.stack([np.interp(q,d,P[:,0]),np.interp(q,d,P[:,1])],1)); own.append(np.full(len(q),i))
                pts=np.concatenate(pts);own=np.concatenate(own); sp=shapely.points(pts); (qi,qj),dist=bt.query_nearest(sp,max_distance=16,return_distance=True,all_matches=False); D=np.full(len(pts),16.); D[qi]=dist
                on=(dist<.4); cls=np.array([E[i][2] for i in own[qi]],int); lev=np.array([E[i][5]>0 for i in own[qi]],bool); hit=on&(cls<=7)&~lev; drop[np.unique(qj[hit&(shapely.area(bg[qj])<900)])]=True; so=np.argsort(own,kind='stable')
                D=np.where(D<.4,16,D); ow=own[so];dd=D[so]; u,us=np.unique(ow,return_index=True)
                for k,i in enumerate(u): q=dd[us[k]:(us[k+1] if k+1<len(us) else None)]; W[i]=max(2.8,2*(np.percentile(q,20)-.35))
            tot['drop']+=int(drop.sum()); bi=bi[~drop]; bg=bg[~drop]
            nv=[];hh=[];tt=[];bx=[];bz=[];dx=[];dz=[];bn=[]
            o2=np.argsort((np.floor((X[bi]-x0+512)/128)*16+np.floor((Z[bi]-z0+512)/128)),kind='stable')
            for j in o2:
                b=bi[j]; q=shapely.get_coordinates(bg[j])[:-1]
                if len(q)<3: continue
                if np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1])<0: q=q[::-1]
                q=q[:250]; I=np.round((q-[x0,z0])*10).astype(int); cl,name,hgt,fl,mh,parts=r[b][:6]; zc=zq[b]; a=A[b]; h=hgt or (fl*3.15+.6 if fl else 0) or max(3.2,min(110,HB[b]*1.12+.4)); k=BT.get(cl)
                if k is None: k=1 if h>21 and zc not in(1,2) else 2 if zc==1 and h>9 else 4 if zc in(1,2) else 3 if zc==3 or(a>1500 and h<14) else 6 if zc==4 else 5 if zc==6 else 7 if a<28 and h<5 else 0
                if k==0 and h>21: k=1
                nv.append(len(I));hh.append(int(min(255,round(h*2)))) ;tt.append(k);bx.append(I[0,0]);bz.append(I[0,1]);df=np.diff(I,axis=0);dx+=df[:,0].tolist();dz+=df[:,1].tolist();bn.append(sid(name))
            rc=[];rf=[];rw=[];rn=[];rk=[];ra=[];rb=[];gx=[];gz=[];gh=[];pd=[]
            for i in ri:
                na,nb,cl,one,link,lv,w,name,P,unp=E[i]; w=min(w,W.get(i,99)) if lv<=0 else w; d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; h0,h1=HN.get(na,0.),HN.get(nb,0.)
                if h0<.25:h0=0
                if h1<.25:h1=0
                if len(P)>2: P=shapely.get_coordinates(shapely.simplify(shapely.linestrings(P),.18)); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
                if (h0 or h1) and d[-1]>24: q=np.unique(np.r_[d,np.linspace(0,d[-1],int(d[-1]//12)+1)]); P=np.stack([np.interp(q,d,P[:,0]),np.interp(q,d,P[:,1])],1); d=q
                f=d/max(d[-1],.1)
                if lv<=0 and (h0 or h1): h=np.maximum(np.maximum(h0-.052*d,h1-.052*(d[-1]-d)),0) if abs(h0-h1)/max(d[-1],1)<.052 else h0+(h1-h0)*f
                else: h=h0+(h1-h0)*f
                k=len(P); 
                if k>255: continue
                rc.append(cl);rf.append(one|link<<1|(lv>0)<<2|(lv<0)<<3|unp<<4);rw.append(int(min(255,w*10)));rn.append(sid(name));rk.append(k);ra.append(node(na));rb.append(node(nb));pd+= [min(15,deg[na])|min(15,deg[nb])<<4];I=np.round((P-[x0,z0])*10).astype(int);gx+=I[:,0].tolist();gz+=I[:,1].tolist();gh+=np.clip(np.round(h*10),0,255).astype(int).tolist()
            # ground raster, 2 m
            N=512; tf=Affine(TS/N,0,x0-512,0,TS/N,z0-512); q=GT.query(shapely.box(x0-514,z0-514,x0+514,z0+514)); q=np.sort(q); urb=min(1,len(bi)/900.); img=np.zeros((N,N),np.uint8)
            if len(q): rasterize([(G[k],int(V[k])) for k in q],out=img,transform=tf)
            if len(bg): 
                bm=rasterize([(b,1) for b in bg],out_shape=(N,N),transform=tf); near=distance_transform_edt(bm==0)*2; img[(img==0)&(near<7)]=2
                if urb<.12: img[(img==0)&(near>40)]=3
            elif urb==0: img[img==0]=3
            # trees that do not stand in a wall, on a road or in water
            if len(tX):
                u=np.clip(((tX-x0+512)/2).astype(int),0,N-1);v=np.clip(((tZ-z0+512)/2).astype(int),0,N-1); ok=(img[v,u]!=5)
                if len(bg): ok&=bm[v,u]==0
                if ri:
                    ln=np.array([shapely.linestrings(E[i][8]) for i in ri],object); ww=np.array([min(E[i][6],W.get(i,99))/2+.6 for i in ri]); lt=STRtree(ln); (qi,qj),ds=lt.query_nearest(shapely.points(tX,tZ),max_distance=9,return_distance=True,all_matches=False); on=np.zeros(len(tX),bool); on[qi]=ds<ww[qj]; ok&=~on
                tX,tZ,tH=tX[ok],tZ[ok],tH[ok]
            so=np.lexsort((np.floor(tZ/64),np.floor(tX/64))); tX,tZ,tH=tX[so],tZ[so],tH[so]
            pi=PT.get((ix,iz),[]); hd=DH[int((iz*TS-dz0)/64):int((iz*TS-dz0)/64)+17,int((ix*TS-dx0)/64):int((ix*TS-dx0)/64)+17]
            if hd.shape!=(17,17): continue
            rl=RLT.get((ix,iz),[]); B=[]; 
            def arr(a,t): b=np.asarray(a).astype(t).tobytes(); B.append(struct.pack('<I',len(b))+b)
            pn=[pl[i][0] for i in pi]; js=json.dumps({'n':names,'p':pn,'c':[(pl[i][1] or '')[:22] for i in pi]},ensure_ascii=False).encode()
            arr(np.round(hd*10),'<i2');arr(img,'u1');arr(np.frombuffer(js,'u1'),'u1')
            for a,t in((nv,'u1'),(hh,'u1'),(tt,'u1'),(bn,'<u2'),(bx,'<i2'),(bz,'<i2'),(dx,'<i2'),(dz,'<i2'),(rc,'u1'),(rf,'u1'),(rw,'u1'),(rn,'<u2'),(rk,'u1'),(pd,'u1'),(ra,'<u4'),(rb,'<u4'),(gx,'<i2'),(gz,'<i2'),(gh,'u1'),((tX-x0)*10,'<i2'),((tZ-z0)*10,'<i2'),(tH,'u1'),((px[pi]-x0)*10,'<i2'),((pz[pi]-z0)*10,'<i2')): arr(a,t)
            arr([{'subway':0,'light_rail':0,'monorail':0}.get(q[0],1)|q[1]<<1 for q in rl],'u1');arr([len(q[2]) for q in rl],'u1');Q=np.concatenate([q[2] for q in rl]) if rl else np.zeros((0,2));arr((Q[:,0]-x0)*10,'<i2');arr((Q[:,1]-z0)*10,'<i2')
            z=gzip.compress(b'NCR1'+struct.pack('<hh',ix,iz)+b''.join(B),9,mtime=0); open(f'{OUT}/{ix}_{iz}.bin','wb').write(z); idx[f'{ix}_{iz}']=len(z); tot['b']+=len(nv);tot['r']+=len(rc);tot['t']+=len(tX);tot['p']+=len(pi);tot['bytes']+=len(z)
json.dump(idx,open(f'{OUT}/index.json','w'),separators=(',',':')); log(tot,len(idx))
