# HDR sky -> compact webp (upper hemisphere, x/(1+x) curve, gamma 2.2) + sun data. usage: bake_sky.py src.hdr name out
import cv2,numpy as np,json,sys,os
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
src,name,out=sys.argv[1:4]
im=cv2.imread(src,cv2.IMREAD_UNCHANGED).astype(np.float32)[:,:,:3]
H,W=im.shape[:2]; up=im[:H//2]; lum=up@np.array([.0722,.7152,.2126],np.float32)
th=(np.arange(H//2)+.5)/H*np.pi; sa=np.sin(th)[:,None]*(np.pi/H)*(2*np.pi/W)
b=cv2.GaussianBlur(np.minimum(lum,2e4),(0,0),6); y,x=np.unravel_index(b.argmax(),b.shape)
el=np.pi/2-th[y]; az=(x+.5)/W*2*np.pi
cap=max(np.percentile(lum,97)*4,1e-3); m=lum>cap
yy,xx=np.mgrid[0:H//2,0:W]; near=(np.abs(yy-y)<H*.05)&(np.abs((xx-x+W//2)%W-W//2)<W*.05/ max(.15,np.cos(el)))
sunE=((up-np.minimum(up,cap))*(sa*near)[...,None]).sum((0,1))
sky=np.where((m&near)[...,None],up*(cap/np.maximum(lum,1e-6))[...,None],up)
E=(sky*sa[...,None]*np.cos(th)[:,None,None]).sum((0,1)); mean=float((sky*sa[...,None]).sum((0,1))@np.array([.0722,.7152,.2126])/(2*np.pi))
k=.45/mean; s=np.clip(sky*k,0,40); e=(s/(1+s))**(1/2.2)
e=cv2.resize(e,(4096,1024),interpolation=cv2.INTER_AREA)
cv2.imwrite(f'{out}/{name}.webp',np.clip(e*255+.5,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86])
hor=(sky[int(H*.46):int(H*.495)].mean((0,1))*k)
d=dict(az=float(az),el=float(el),sun=[float(v) for v in (sunE*k)[::-1]],skyE=[float(v) for v in (E*k)[::-1]],hor=[float(v) for v in hor[::-1]])
p=f'{out}/sky.json'; J=json.load(open(p)) if os.path.exists(p) else {}; J[name]=d; json.dump(J,open(p,'w'))
print(name,'el',round(np.degrees(el),1),'az',round(np.degrees(az),1),'sun',np.round(sunE*k,2)[::-1],'sky',np.round(E*k,2)[::-1],'hor',np.round(hor,2)[::-1],os.path.getsize(f'{out}/{name}.webp')//1024,'KB')
