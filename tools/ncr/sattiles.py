import numpy as np,json,cv2,os
a=np.load('sat.npz')['a'].astype(np.float32)/10000; X0,Z0=-38912,-32768; idx=json.load(open('tiles/index.json')); O='/home/claude/sketchracer/public/ncr/s'; os.makedirs(O,exist_ok=True); print(np.percentile(a[...,:3].reshape(-1,3)[::97],[1,50,90,99],axis=0)); n=0
for k in idx:
    i,j=map(int,k.split('_')); c=int((i*1024-X0)/8); r=int((j*1024-Z0)/8); p=a[r:r+128,c:c+128,:3]
    if p.shape!=(128,128,3): print('skip',k,p.shape); continue
    q=np.sqrt(np.clip(p/.6,0,1)); q=(q*255).round().astype(np.uint8)[...,::-1]; cv2.imwrite(f'{O}/{k}.webp',q,[cv2.IMWRITE_WEBP_QUALITY,78]); n+=os.path.getsize(f'{O}/{k}.webp')
print(n/1e6,'MB'); y=a[2600:5600:2,2600:7600:2,:3]; cv2.imwrite('/tmp/m.jpg',(np.clip(y*2.6,0,1)**(1/2.2)*255).astype(np.uint8)[::2,::2,::-1])
