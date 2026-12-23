import duckdb,json; from pyproj import Transformer
c=duckdb.connect(); c.execute("install spatial;load spatial;install httpfs;load httpfs;set s3_region='us-west-2'")
r=c.execute("select names.common['en'], names.primary,subtype,class,st_x(geometry),st_y(geometry),population from read_parquet('s3://overturemaps-us-west-2/release/2026-12-16.0/theme=divisions/type=division/*') where bbox.xmin between 76.83 and 77.62 and bbox.ymin between 28.30 and 28.92").fetchall()
T=Transformer.from_crs(4326,32643,always_xy=True); O=T.transform(77.229510,28.612912); o=[]
import collections; print(len(r),collections.Counter((a[2],a[3]) for a in r).most_common(12))
for en,n,s,k,x,y,p in r: e,nn=T.transform(x,y); o.append([en or n,s,round(e-O[0]),round(O[1]-nn)])
json.dump(o,open('areas.json','w'),ensure_ascii=False)
