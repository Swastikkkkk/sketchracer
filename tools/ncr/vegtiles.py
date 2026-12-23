import numpy as np,json,gzip,os
S=np.load('sat.npz')['a'].astype(np.float32); nd=(S[...,3]-S[...,0])/(S[...,3]+S[...,0]+1); print('ndvi',np.percentile(nd[::9,::9],[5,25,50,75,95])); X0,Z0=-38912,-32768
T=np.load('trees2.npz'); x,z,h=T['x'],T['z'],T['h']; k=(np.floor(x/1024).astype(np.int32)+100)*1000+np.floor(z/1024).astype(np.int32)+100; o=np.lexsort((x,z,k)); x,z,h,k=x[o],z[o],h[o],k[o]; idx=json.load(open('tiles/index.json')); O='/home/claude/sketchracer/public/ncr/v'; os.makedirs(O,exist_ok=True); tot=0
for t in idx:
    i,j=map(int,t.split('_')); c=int((i*1024-X0)/8); r=int((j*1024-Z0)/8); g=nd[r:r+128,c:c+128]
    if g.shape!=(128,128): print('skip',t); continue
    q=np.clip(np.round((g-.05)/.60*15),0,15).astype(np.uint8); q=(q[:,::2]<<4)|q[:,1::2]
    K=(i+100)*1000+j+100; a,b=np.searchsorted(k,K),np.searchsorted(k,K,'right'); px=np.clip((x[a:b]-i*1024)*2,0,2047).astype(np.uint16); pz=np.clip((z[a:b]-j*1024)*2,0,2047).astype(np.uint16); n=b-a
    dz=np.diff(pz.astype(np.int32),prepend=0).astype(np.uint16)
    raw=np.array([n],np.uint32).tobytes()+q.tobytes()+(dz>>8).astype(np.uint8).tobytes()+(dz&255).astype(np.uint8).tobytes()+(px>>8).astype(np.uint8).tobytes()+(px&255).astype(np.uint8).tobytes()+h[a:b].tobytes()
    d=gzip.compress(raw,7,mtime=0); open(f'{O}/{t}.bin','wb').write(d); tot+=len(d)
print(tot/1e6,'MB')
