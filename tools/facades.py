# CC0 facades from ambientcg.com -> public/a/city/{c,e,n}N.webp. c: colour, glass in alpha. e: the lit rooms. n: normal xy, relief shade
import numpy as np;from PIL import Image
F='/tmp/fc/';O='/home/claude/sketchracer/public/a/city/';import os;os.makedirs(O,exist_ok=True)
L=[('001','001'),('006','006'),('018A','018B'),('019A','019B'),('020A','020B'),('021B','021B'),('022B','022B'),('023B','023B'),('024B','024B'),('025B','025B')]
def op(a,k,n=1024):
    p=f'{F}z{a}/Facade{a}_2K-JPG_{k}.jpg'
    return np.asarray(Image.open(p).convert('RGB').resize((n,n),Image.LANCZOS)).astype(float)/255 if os.path.exists(p) else None
def gray(p,n=1024):
    m=Image.open(p); a=np.asarray(m).astype(float); a=a/(65535. if a.max()>255 else 255.); a=a if a.ndim==2 else a[...,0]; return np.asarray(Image.fromarray((a*255).astype('uint8')).resize((n,n),Image.LANCZOS)).astype(float)/255
for i,(a,b) in enumerate(L):
    if not os.path.exists(f'{F}z{a}'):
        os.system(f'mkdir -p {F}z{a}; cd {F}z{a}; curl -s -L -m 120 -o ../z.zip "https://ambientcg.com/get?file=Facade{a}_2K-JPG.zip"; unzip -qo ../z.zip')
    c=op(a,'Color');r=gray(f'{F}z{a}/Facade{a}_2K-JPG_Roughness.jpg');m=f'{F}z{a}/Facade{a}_2K-JPG_Metalness.jpg';m=gray(m) if os.path.exists(m) else None;e=op(b,'Emission');h=gray(f'{F}z{a}/Facade{a}_2K-JPG_Displacement.jpg');n=op(a,'NormalGL')
    print(a,'mean',c.mean().round(3),'rough',np.percentile(r,[5,50,95]).round(2),'metal',None if m is None else np.percentile(m,[5,50,95]).round(2),'disp',np.percentile(h,[5,50,95]).round(2),'emis',None if e is None else e.mean().round(3))
from scipy.ndimage import gaussian_filter as G
E7=op('023B','Emission')
def sv(x,p,q): Image.fromarray((np.clip(x,0,1)*255+.5).astype('uint8')).save(p,quality=q,method=6,**({'exact':True} if x.shape[2]==4 else {}))
R=[];lum=np.array([.3,.59,.11])
for i,(a,b) in enumerate(L):
    c=op(a,'Color');r=gray(f'{F}z{a}/Facade{a}_2K-JPG_Roughness.jpg');h=gray(f'{F}z{a}/Facade{a}_2K-JPG_Displacement.jpg');n=op(a,'NormalGL')
    g=np.clip((.20-r)/.12,0,1)
    if a in('001','006'): g=np.clip((.12-r)/.08,0,1)
    e=op(b,'Emission')
    if e is None: k=E7 if b=='006' else np.concatenate([E7,E7[:256]]); e=np.asarray(Image.fromarray((k*255).astype('uint8')).resize((1024,1024),Image.LANCZOS)).astype(float)/255; e=np.roll(e,137 if b=='006' else 411,1)
    # normals: what the set has, and the real steps from its height map
    hb=G(h,.8,mode='wrap');dx=np.roll(hb,-1,1)-np.roll(hb,1,1);dy=np.roll(hb,-1,0)-np.roll(hb,1,0);nx=(n[...,0]*2-1)-dx*2.2;ny=(n[...,1]*2-1)+dy*2.2
    sh=np.clip(1-1.25*np.clip(np.maximum(np.roll(G(h,3,mode='wrap'),7,0),G(h,7,mode='wrap'))-h,0,1),.15,1) # shade under every ledge
    f=lambda s:[int(np.argmax(np.abs(np.fft.rfft(s-s.mean()))[2:40])+2)]; w=(1-g)
    print(i,a,'cols',f(w.mean(0)),'rows',f(w.mean(1)),'glass',g.mean().round(2),'wall lum',(c@lum)[g<.1].mean().round(3))
    sv(np.dstack([c,g]),f'{O}c{i}.webp',74);sv(e,f'{O}e{i}.webp',66);sv(np.dstack([nx*.5+.5,ny*.5+.5,sh]),f'{O}n{i}.webp',70)
