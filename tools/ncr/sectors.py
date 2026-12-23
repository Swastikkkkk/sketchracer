# Numbered sectors the area list misses, found from the shops, banks and stations named after them. Run in the data folder after mapimg.py: python3 sectors.py places.json
import duckdb,json,re,sys,numpy as np
from pyproj import Transformer
from scipy.cluster.hierarchy import fcluster,linkage
T=Transformer.from_crs(4326,32643,always_xy=True); O=T.transform(77.229510,28.612912); f=sys.argv[1]; J=json.load(open(f)); idx=json.load(open('tiles/index.json')); c=duckdb.connect(); c.execute("LOAD spatial")
R=c.execute("select name,st_x(geometry),st_y(geometry) from 'place.parquet' where regexp_matches(name,'(?i)\\bsec(tor)?\\b')").fetchall(); by={}
for n,x,y in R:
    m={int(v) for v in re.findall(r'(?i)\bsec(?:tor)?\.?[\s-]*(\d{1,3})\b',n)}
    if len(m)==1: X,Z=T.transform(x,y); by.setdefault(m.pop(),[]).append((X-O[0],O[1]-Z))
have=[(int(n[7:]),x,z) for n,x,z in J['a'] if re.fullmatch(r'Sector \d+',n)]; new=[]; C=[]
for k,p in by.items():
    p=np.array(p)
    if len(p)<3 or not 0<k<200: continue
    l=fcluster(linkage(p,'average'),1400,'distance')
    for g in np.unique(l):
        q=p[l==g]; m=np.median(q,0); n=int((np.hypot(*(q-m).T)<600).sum())
        if n>=3: C.append((n,k,*m.round().astype(int).tolist()))
for n,k,x,z in sorted(C,reverse=True): # the best supported first. The same number again close by is a branch office, not a sector
    if f'{x//1024}_{z//1024}' in idx and not any(h[0]==k and np.hypot(h[1]-x,h[2]-z)<7500 for h in have): new.append([f'Sector {k}',x,z]); have.append((k,x,z))
J['a']+=new; json.dump(J,open(f,'w'),separators=(',',':')); print('added',len(new),[n for n in new if 5000<n[1]<20000 and 0<n[2]<14000])
