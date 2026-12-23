# Wall colours and materials that mappers recorded for real buildings -> public/ncr/paint.json: tile -> [x, z in dm from the tile middle, paint number, ...]
import duckdb,pickle,json,numpy as np,re,collections,cv2
src=open('bake.py').read(); E,HN,deg,RL,LEN,(OX,OY)=pickle.load(open('roads.pkl','rb')); from pyproj import Transformer
T=Transformer.from_crs(4326,32643,always_xy=True); c=duckdb.connect(); c.execute("LOAD spatial; SET geometry_always_xy=true")
R=c.execute("select facade_color,facade_material,st_x(st_pointonsurface(geometry)),st_y(st_pointonsurface(geometry)) from 'bld.parquet' where facade_color is not null or facade_material in ('brick','stone','concrete','plaster','cement_block')").fetchall()
fs=open('/home/claude/sketchracer/src/ncr/facade.js').read(); m=re.search(r'const vec3 PAL\[ 24 \] = vec3\[ 24 \]\((.*?)\);',fs,re.S)[1]; P=np.array([(lambda v:v*3 if len(v)==1 else v)([float(q) for q in a.split(',')]) for a in re.findall(r'vec3\(([^)]*)\)',m)],np.float32)[:24]
lab=lambda l:cv2.cvtColor(np.clip(np.where(l<=.0031308,l*12.92,1.055*np.clip(l,1e-6,1)**(1/2.4)-.055),0,1).astype(np.float32)[None],cv2.COLOR_RGB2LAB)[0]
L=lab(P/.66); mat={'brick':5,'stone':17,'concrete':9,'cement_block':9,'plaster':1}; O=collections.defaultdict(list); n=collections.Counter()
for col,ma,lo,la in R:
    x,y=T.transform(lo,la); x-=OX; z=OY-y; kx,kz=int(np.floor(x/1024)),int(np.floor(z/1024))
    if col: s=np.array([int(col[i:i+2],16)/255 for i in (1,3,5)],np.float32); l=np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)[None]; k=int(np.argmin(((lab(l)-L)**2).sum(1)))
    else: k=mat[ma]
    n[(col or ma,k)]+=1; O[f'{kx}_{kz}']+=[round((x-kx*1024-512)*10),round((z-kz*1024-512)*10),k]
json.dump(O,open('/home/claude/sketchracer/public/ncr/paint.json','w'),separators=(',',':')); print(len(R),'buildings',len(O),'tiles',n.most_common(30)); print(sorted(((len(v)//3,k) for k,v in O.items()),reverse=True)[:12])
