# True surface colours: the median of clear Sentinel-2 scenes from the dry weeks after the monsoon (Copernicus Sentinel data 2026), 5 m grid in city metres
import os; os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MULTIRANGE='YES',GDAL_NUM_THREADS='2')
import rasterio,numpy as np,cv2,time
from rasterio.windows import from_bounds,Window; from rasterio.enums import Resampling; from pyproj import Transformer
T=Transformer.from_crs(4326,32643,always_xy=True); OX,OY=T.transform(77.229510,28.612912)
X0,X1,Z0,Z1=-38912,38912,-32768,33792; R=8.0; W=int((X1-X0)/R); H=int((Z1-Z0)/R); B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/43/R/'
D=[('S2B',2026,11,24,'0','0'),('S2A',2026,11,11,'0','1'),('S2B',2026,11,4,'0','0'),('S2B',2026,10,25,'0','0'),('S2A',2026,10,22,'0','1')]
out=np.zeros((H,W,4),np.uint16); t=time.time()
for bi,b in enumerate(['B04','B03','B02','B08']):
    S=[]
    for s,y,m,d,ne,ng in D:
        a=np.zeros((H,W),np.uint16)
        for g in('FM','GM','FN','GN'):
            n=ng if g[0]=='G' else ne
            u=f"{B}{g}/{y}/{m}/{s}_43R{g}_{y}{m:02d}{d:02d}_{n}_L2A/{b}.tif"
            try:
                with rasterio.open(u) as r:
                    l,bt,rt,tp=r.bounds; # overlap with the city grid
                    ax0=max(X0,l-OX);ax1=min(X1,rt-OX);az0=max(Z0,OY-tp);az1=min(Z1,OY-bt)
                    if ax1-ax0<R or az1-az0<R: continue
                    c0=int(np.ceil((ax0-X0)/R));c1=int((ax1-X0)/R);r0=int(np.ceil((az0-Z0)/R));r1=int((az1-Z0)/R)
                    w=from_bounds(X0+c0*R+OX,OY-(Z0+r1*R),X0+c1*R+OX,OY-(Z0+r0*R),r.transform); v=r.read(1,window=w,out_shape=(r1-r0,c1-c0),resampling=Resampling.cubic)
                    q=a[r0:r1,c0:c1]; q[q==0]=v[q==0]
            except Exception as e: print(u,str(e)[:120],flush=True)
        S.append(a); print(b,m,d,round(time.time()-t),(a==0).mean().round(4),flush=True)
    M=np.stack(S); 
    for k in range(0,H,512): z=np.ma.masked_equal(M[:,k:k+512],0); out[k:k+512,:,bi]=np.ma.median(z,axis=0).filled(0).astype(np.uint16)
np.savez_compressed('sat.npz',a=out); print('done',round(time.time()-t))
