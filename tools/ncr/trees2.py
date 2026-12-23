import numpy as np,rasterio,time,ctypes,sys
from rasterio.windows import from_bounds,Window; from rasterio.warp import transform_bounds; from pyproj import Transformer
from numpy.ctypeslib import ndpointer as P
L=ctypes.CDLL('./pack.so').pack; L.argtypes=[P(np.uint8),ctypes.c_int,ctypes.c_int,ctypes.c_float,P(np.int32),P(np.int32),P(np.uint8),ctypes.c_int]
t=time.time(); B=transform_bounds('EPSG:4326','EPSG:3857',76.84,28.32,77.60,28.90); T=Transformer.from_crs(3857,32643,always_xy=True); O=Transformer.from_crs(4326,32643,always_xy=True).transform(77.229510,28.612912); X_=[];Z_=[];H_=[];cov=0;tot=0
for k in open('qk.txt').read().split():
    with rasterio.open(f'{k}.tif') as d:
        w=from_bounds(max(B[0],d.bounds.left),max(B[1],d.bounds.bottom),min(B[2],d.bounds.right),min(B[3],d.bounds.top),d.transform).round_offsets().round_lengths(); S=4096
        for oy in range(0,int(w.height),S):
            for ox in range(0,int(w.width),S):
                q=Window(w.col_off+ox,w.row_off+oy,min(S,w.width-ox),min(S,w.height-oy)); a=d.read(1,window=q); a=np.ascontiguousarray(np.where(a>60,0,a).astype(np.uint8)); c=int((a>=2).sum()); cov+=c; tot+=a.size; cap=c//4+10; x=np.zeros(cap,np.int32);y=np.zeros(cap,np.int32);h=np.zeros(cap,np.uint8); n=L(a,a.shape[1],a.shape[0],d.res[0]*.878,x,y,h,cap)
                X=d.transform.c+(q.col_off+x[:n]+.5)*d.transform.a; Y=d.transform.f+(q.row_off+y[:n]+.5)*d.transform.e; u,v=T.transform(X,Y); X_.append(np.float32(np.array(u)-O[0]));Z_.append(np.float32(O[1]-np.array(v)));H_.append(h[:n].copy())
    print(k,sum(map(len,H_)),'cover',round(cov/tot,3),round(time.time()-t),flush=True)
np.savez_compressed('trees2.npz',x=np.concatenate(X_),z=np.concatenate(Z_),h=np.concatenate(H_)); h=np.concatenate(H_); print(len(h),np.percentile(h,[10,50,90,99]))
