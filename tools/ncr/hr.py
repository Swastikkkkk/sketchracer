import os,rasterio,numpy as np,concurrent.futures as cf,time
from rasterio.windows import from_bounds; from rasterio.warp import transform_bounds
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MULTIPLEX='YES',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_MAX_RETRY='5',GDAL_HTTP_RETRY_DELAY='1',VSI_CACHE='TRUE',CPL_TMPDIR='/tmp')
B=transform_bounds('EPSG:4326','EPSG:32643',76.84,28.32,77.60,28.90); X0,Y0,X1,Y1=[round(v/100)*100 for v in B]; G=4; W=int((X1-X0)/G);H=int((Y1-Y0)/G); print(W,H,X0,Y0)
F=open('ht_files.txt').read().split()
def info(f):
    try:
        with rasterio.open('/vsicurl/https://storage.googleapis.com/open-buildings-temporal-data/'+f) as d: return f,d.crs.to_epsg(),tuple(d.bounds),d.res[0],d.overviews(1),d.count,d.descriptions,d.dtypes[1],d.block_shapes[0]
    except Exception as e: return f,None,str(e)[:80]
t=time.time()
with cf.ThreadPoolExecutor(24) as ex: I=list(ex.map(info,F))
ok=[i for i in I if i[1]]; print(len(ok),'of',len(F),ok[0],round(time.time()-t))
hit=[i for i in ok if i[1]==32643 and i[2][0]<X1 and i[2][2]>X0 and i[2][1]<Y1 and i[2][3]>Y0]; print('hit',len(hit),[i[1:3] for i in I if not i[1]][:2])
out=np.zeros((H,W),np.uint8)
def rd(i):
    f,_,b=i[:3]; x0,y0,x1,y1=max(b[0],X0),max(b[1],Y0),min(b[2],X1),min(b[3],Y1); w=round((x1-x0)/G);h=round((y1-y0)/G)
    if w<2 or h<2: return
    with rasterio.open('/vsicurl/https://storage.googleapis.com/open-buildings-temporal-data/'+f) as d: a=d.read(2,window=from_bounds(x0,y0,x1,y1,d.transform),out_shape=(h,w),resampling=rasterio.enums.Resampling.nearest).astype(np.float32); 
    a=np.nan_to_num(a); return round((x0-X0)/G),round((Y1-y1)/G),np.clip(a*2,0,255).astype(np.uint8)
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(rd,hit):
        if r: x,y,a=r; h=min(a.shape[0],H-y); w=min(a.shape[1],W-x); out[y:y+h,x:x+w]=np.maximum(out[y:y+h,x:x+w],a[:h,:w])
np.savez_compressed('height4m.npz',h=out,x0=X0,y1=Y1,g=G); print('done',round(time.time()-t),(out>0).mean(),np.percentile(out[out>0]/2,[10,50,90,99,99.9]))
