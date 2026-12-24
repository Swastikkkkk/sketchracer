# python3 tools/land_maps.py public/a/land -- the aerial pictures of the six lands for the drawing screen: painted ground, sun on the relief, water
# b_<id>_c.webp is stored opaque with the soil apart in b_<id>_a.webp (see split() below)
import sys,json,numpy as np,cv2
O=sys.argv[1]
def split(i):
    p=f'{O}/b_{i}_c.webp';a=cv2.imread(p,cv2.IMREAD_UNCHANGED)
    if a.shape[2]==4: cv2.imwrite(f'{O}/b_{i}_a.webp',cv2.resize(a[...,3],(1280,1280),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,60]);cv2.imwrite(p,a[...,:3],[cv2.IMWRITE_WEBP_QUALITY,78])
[split(i) for i in('valdorna','costa','redrock','kurogane','nordfjell','varrich')]
J=json.load(open(O+'/land.json'))
W={'valdorna':('l',-18.4157),'costa':('s',-14),'nordfjell':('l',-29.484),'varrich':('l',-17.6137)}
for id in('valdorna','costa','redrock','kurogane','nordfjell','varrich'):
    h=cv2.imread(f'{O}/b_{id}_h.webp',cv2.IMREAD_UNCHANGED).astype(int);lo,hi=J['b_'+id]['h'];H=lo+((h[...,2]<<5)|(h[...,1]>>3))*(hi-lo)/8191;c=cv2.imread(f'{O}/b_{id}_c.webp',cv2.IMREAD_UNCHANGED)[...,:3].astype(np.float32)/255;S=1536;c=cv2.resize(c,(S,S),interpolation=cv2.INTER_AREA)**2.2;h2=cv2.resize(H.astype(np.float32),(S,S),interpolation=cv2.INTER_CUBIC);gy,gx=np.gradient(h2,2560/S);n=np.dstack([-gx*1.5,np.ones_like(h2),-gy*1.5]);n/=np.linalg.norm(n,axis=2,keepdims=True);s=np.array([-.55,.62,-.56]);s/=np.linalg.norm(s);l=np.clip(n@s,0,1);c=c*(.35+1.25*l)[...,None]*(1.25 if id!='nordfjell' else .9)
    if id in W:
        w=W[id][1];d=np.clip((w-h2)/9,0,1);m=np.clip((w-h2)/.8+.5,0,1)[...,None];sea=np.array([.115,.075,.022] if id=='costa' else [.075,.052,.020],np.float32);c=c*(1-m)+(sea*(1.6-1.0*d[...,None]))*m
        if id!='costa': # only the lake itself is water: hollows elsewhere stay dry
            pass
    c=np.clip(c,0,1)**(1/2.2)*255;cv2.imwrite(f'{O}/map_{id}.webp',c.astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,74])
