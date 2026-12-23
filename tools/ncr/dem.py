import urllib.request,math,numpy as np,cv2,concurrent.futures as cf
from pyproj import Transformer
from scipy.ndimage import gaussian_filter,map_coordinates
Z=12; n=2**Z; tx=lambda lon:(lon+180)/360*n; ty=lambda lat:(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
x0,x1=int(tx(76.80)),int(tx(77.65)); y0,y1=int(ty(28.95)),int(ty(28.27)); M=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
def g(t):
    x,y=t; b=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png',timeout=60).read(); a=cv2.imdecode(np.frombuffer(b,np.uint8),1).astype(np.float32); return x,y,a[:,:,2]*256+a[:,:,1]+a[:,:,0]/256-32768
with cf.ThreadPoolExecutor(12) as ex:
    for x,y,a in ex.map(g,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]): M[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a
# surface model minus the roofs: a low percentile, then a wide blur, so roads stay as flat as they really are
S=cv2.resize(cv2.erode(cv2.medianBlur(M,5),np.ones((7,7))),None,fx=1,fy=1); S=gaussian_filter(S,7); T=Transformer.from_crs(4326,32643,always_xy=True); OX,OY=T.transform(77.229510,28.612912); I=Transformer.from_crs(32643,4326,always_xy=True)
G=64; X=np.arange(-41984,40961,G); Zg=np.arange(-35840,35841,G); xx,zz=np.meshgrid(X,Zg); lo,la=I.transform(xx+OX,OY-zz); px=(np.array(lo)+180)/360*n; py=(1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n; H=map_coordinates(S,[(py-y0)*256-.5,(px-x0)*256-.5],order=1,mode='nearest'); H0=float(H[np.argmin(abs(Zg)),np.argmin(abs(X))]); print(H.shape,H0,H.min(),H.max(),'max slope',np.abs(np.diff(H,axis=1)).max()/G,np.percentile(np.abs(np.diff(H,axis=1))/G,[50,99])); np.savez_compressed('dem.npz',H=(H-H0).astype(np.float32),x0=X[0],z0=Zg[0],g=G)
