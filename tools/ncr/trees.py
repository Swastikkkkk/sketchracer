import os,numpy as np,rasterio,time
from rasterio.windows import from_bounds,Window; from rasterio.warp import transform_bounds,transform
from scipy.ndimage import maximum_filter,gaussian_filter
t=time.time(); B=transform_bounds('EPSG:4326','EPSG:3857',76.84,28.32,77.60,28.90); XS=[];YS=[];HS=[]
from pyproj import Transformer; T=Transformer.from_crs(3857,32643,always_xy=True)
cnt=0
for k in open('qk.txt').read().split():
    with rasterio.open(f'{k}.tif') as d:
        print(k,d.res,d.shape,d.dtypes,d.nodata,flush=True); w=from_bounds(max(B[0],d.bounds.left),max(B[1],d.bounds.bottom),min(B[2],d.bounds.right),min(B[3],d.bounds.top),d.transform).round_offsets().round_lengths(); S=4096
        for oy in range(0,int(w.height),S):
            for ox in range(0,int(w.width),S):
                q=Window(w.col_off+ox,w.row_off+oy,min(S,w.width-ox),min(S,w.height-oy)); a=d.read(1,window=q).astype(np.float32); a[(a>60)|~np.isfinite(a)]=0; g=gaussian_filter(a,1.0); f=np.where(g>12,7,5); m=(g==maximum_filter(g,size=7))&(a>=2.5)&(g>1.6); y,x=np.nonzero(m); h=a[y,x]; X=d.transform.c+(q.col_off+x+.5)*d.transform.a; Y=d.transform.f+(q.row_off+y+.5)*d.transform.e; x2,y2=T.transform(X,Y); XS.append(np.float32(np.array(x2)-600000));YS.append(np.float32(np.array(y2)-3100000));HS.append(np.uint8(np.clip(h,0,60))); cnt+=len(h)
        print(cnt,round(time.time()-t),flush=True)
np.savez_compressed('trees.npz',x=np.concatenate(XS),y=np.concatenate(YS),h=np.concatenate(HS)); h=np.concatenate(HS); print('trees',len(h),np.percentile(h,[10,50,90,99]))
