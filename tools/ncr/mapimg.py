# the overview map (roads and water) and the list of area names
import pickle,json,numpy as np,cv2,re
R=pickle.load(open("roads.pkl","rb")); RL=(R[0] if len(R)<20 else R)
idx=json.load(open('tiles/index.json')); K=[tuple(map(int,k.split('_'))) for k in idx]; x0=min(k[0] for k in K)*1024; x1=max(k[0] for k in K)*1024+1024; z0=min(k[1] for k in K)*1024; z1=max(k[1] for k in K)*1024+1024
S=1600; cx=(x0+x1)/2; cz=(z0+z1)/2; W=max(x1-x0,z1-z0); f=S/W; print(W,len(RL))
img=np.zeros((S,S),np.uint8); wat=np.zeros((S,S),np.uint8); lay={0:[],1:[],2:[],3:[],4:[],5:[],6:[]}
for e in RL:
    cl=e[2]
    if cl<=6: P=np.asarray(e[8]); lay[cl].append(np.round(((P[:,:2]-[cx,cz])*f+S/2)*16).astype(np.int32))
for cl,(a,t) in {6:(46,1),5:(60,1),4:(105,1),3:(150,1),2:(195,2),1:(235,2),0:(255,3)}.items():
    m=np.zeros_like(img); cv2.polylines(m,lay[cl],False,a,t,cv2.LINE_AA,4); img=np.maximum(img,m)
import duckdb,shapely; from pyproj import Transformer
T=Transformer.from_crs(4326,32643,always_xy=True); O=T.transform(77.229510,28.612912)
for (g,) in duckdb.connect().execute("load spatial; select st_aswkb(geometry) from 'water.parquet' where subtype in ('river','lake','reservoir','canal') or class in ('river','lake','canal')").fetchall():
    g=shapely.from_wkb(bytes(g)); 
    for p in shapely.get_parts(g):
        a=shapely.get_coordinates(p.exterior if p.geom_type=='Polygon' else p); x,y=T.transform(a[:,0],a[:,1]); q=np.round((np.c_[np.array(x)-O[0]-cx,O[1]-np.array(y)-cz]*f+S/2)*16).astype(np.int32)
        if p.geom_type=='Polygon': cv2.fillPoly(wat,[q],150,cv2.LINE_AA,4)
        elif p.geom_type=='LineString': cv2.polylines(wat,[q],False,90,1,cv2.LINE_AA,4)
rgb=np.zeros((S,S,4),np.uint8); a=np.maximum(img,wat).astype(float); w=(wat>img)[...,None]; rgb[...,:3]=np.where(w,[190,130,70],[238,243,243]); rgb[...,3]=a; cv2.imwrite('map.webp',rgb,[cv2.IMWRITE_WEBP_QUALITY,72])
A=json.load(open('areas.json')); seen=set(); o=[]
order={'region':0,'county':1,'locality':2,'macrohood':3,'neighborhood':4,'microhood':5}
for n,s,x,z in sorted(A,key=lambda r:order.get(r[1],9)):
    if not n or not n.isascii() or len(n)>34 or s in('region','county') or f'{x//1024}_{z//1024}' not in idx: continue
    k=(n.lower(),x//3000,z//3000)
    if k in seen: continue
    seen.add(k); o.append([n,x,z])
json.dump({'map':[cx,cz,W],'a':o},open('places.json','w'),separators=(',',':')); print(len(o)); import os; print(os.path.getsize('map.webp'),os.path.getsize('places.json'))
