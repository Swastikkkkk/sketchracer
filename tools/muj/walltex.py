# The wall textures of the campus, made from noise: 7 rubble stone (albedo, square root coded), 8 its relief (rg) and how far a spot is from the joint (b), 9 weather (r rain streaks, g blotches, b hairline cracks). Row 0 is the foot of the wall, all tile
# python3 walltex.py   writes public/a/fac/m7..m9.webp, 512 px, about 200 KB in all
import os,numpy as np;from PIL import Image;from scipy.spatial import cKDTree;from scipy.ndimage import gaussian_filter as gf,map_coordinates
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../public/a/fac/');N=512;S=2;M=N*S;rng=np.random.default_rng(11)
def fbm(n,f0,k=1.0,oct=8,aniso=(1,1)): # noise with a 1/f^k spectrum that wraps round
    f=np.fft.fftfreq(n)*n;fy,fx=np.meshgrid(f*aniso[0],f*aniso[1],indexing='ij');r=np.hypot(fx,fy);a=np.where(r<f0,0,1/np.maximum(r,1e-6)**(k+1));a[r>f0*2**oct]=0;z=np.fft.ifft2(np.fft.fft2(rng.normal(size=(n,n)))*a).real;return z/z.std()
def save(i,A,q): Image.fromarray(np.uint8(np.clip(A,0,1)*255+.5)).save(OUT+f'm{i}.webp',quality=q,method=6);print(i,os.path.getsize(OUT+f'm{i}.webp')//1024,'KB')
down=lambda a:a.reshape(N,S,N,S,*a.shape[2:]).mean((1,3))
# ---- stones: weighted cells of two sizes, wavy edges
T=3.0;px=M/T
P=[]
def fill(R,k):
    for _ in range(k):
        p=rng.random(2)*T;s=R*rng.uniform(.8,1.25)
        if all(np.hypot(*((p-q[:2]+T/2)%T-T/2))>(s+q[2])*.86 for q in P): P.append((*p,s,rng.uniform(0,np.pi),rng.uniform(1.0,1.55)))
fill(.215,900);fill(.13,2600);fill(.07,2500);P=np.array(P);print('stones',len(P))
y,x=np.meshgrid((np.arange(M)+.5)/px,(np.arange(M)+.5)/px,indexing='ij');wx=x+.016*fbm(M,3,1.2,5)+.005*fbm(M,14,1.0,4);wy=y+.016*fbm(M,3,1.2,5)+.005*fbm(M,14,1.0,4)
d1=np.full((M,M),9.);d2=np.full((M,M),9.);id=np.zeros((M,M),int)
for i,(px_,py_,s,a,e) in enumerate(P):
    dx=(wx-px_+T/2)%T-T/2;dy=(wy-py_+T/2)%T-T/2;c,q=np.cos(a),np.sin(a);u=(dx*c+dy*q)/e**.5;v=(-dx*q+dy*c)*e**.5
    d=(np.abs(u)**2.6+np.abs(v)**2.6)**(1/2.6)-s;m=d<d1;d2=np.where(m,d1,np.minimum(d2,d));id=np.where(m,i,id);d1=np.where(m,d,d1)
e=np.maximum(0,(d2-d1)*.5) # about metres to the joint
j=1/(1+np.exp(-(e-.0125+.004*fbm(M,20,.8,4))/.0022)) # 0 in the mortar
n=len(P);tilt=rng.normal(0,.16,(n,2));lift=rng.uniform(-.006,.006,n);cx=(wx-P[id,0]+T/2)%T-T/2;cy=(wy-P[id,1]+T/2)%T-T/2
rough=fbm(M,5,1.15,7);chip=np.maximum(0,fbm(M,9,1.3,5)-.6)
face=np.minimum(e,.05)**.5*.075+tilt[id,0]*cx*.55+tilt[id,1]*cy*.55+lift[id]+.0042*rough-.004*chip
ridge=.006*np.exp(-(e/.007)**2)+.0009*fbm(M,30,.6,4) # the pointing stands a little proud, as a cord
h=face*j+(ridge+.004)*(1-j);h=gf(h,1.0,mode='wrap')
gy,gx=[(np.roll(h,-1,a)-np.roll(h,1,a))*px/2 for a in(0,1)]
pal=np.array([(.245,.205,.150),(.200,.180,.150),(.300,.245,.170),(.155,.145,.130),(.345,.285,.200),(.215,.165,.115),(.255,.235,.195)]);w=[.24,.20,.18,.11,.10,.09,.08]
col=pal[rng.choice(7,n,p=w)]*rng.uniform(.80,1.22,(n,1))*(1+rng.normal(0,.035,(n,3)));A=col[id]
vein=fbm(M,4,1.4,6,(1,.45));A=A*(1+.13*vein+.10*fbm(M,24,.7,5))[...,None];A=A*(1+np.clip(fbm(M,3,1.5,4)-.4,0,2)[...,None]*np.array([.16,.05,-.10])) # iron in some faces
mort=np.array((.185,.160,.128))*(1+.16*fbm(M,18,.8,5)+.10*fbm(M,3,1.4,3))[...,None];A=A*j[...,None]+mort*(1-j[...,None])
A*=(1-.55*np.exp(-((e-.016)/.007)**2))[...,None]*(1-.16*np.clip(1-e/.05,0,1))[...,None] # dirt and shade along the joints
save(7,down(np.sqrt(np.clip(A,0,1))),80);save(8,np.dstack([down(np.clip(.5-gx*.42,0,1)),down(np.clip(.5-gy*.42,0,1)),down(j*(.55+.45*np.clip(e/.06,0,1)))]),78)
# ---- weather
t=np.zeros((N,N))
for _ in range(330): # single runs of dirty water, dense at the top of each and thinning downwards
    c,top,l,wd,a=rng.uniform(0,N),rng.uniform(0,N),rng.uniform(40,330),rng.uniform(.8,6.5)*rng.uniform(.5,1),rng.uniform(.12,.6);Y=np.arange(int(l));f=1-Y/l;cxs=c+np.cumsum(rng.normal(0,.10,len(Y)));X=np.arange(-14,15)
    for k,yy in enumerate(Y): t[int(top-yy)%N,(int(cxs[k])+X)%N]+=a*f[k]**1.3*min(1,k/6)*np.exp(-((X-(cxs[k]%1))/wd)**2)
t=t*(1+.35*fbm(N,6,.8,6))+.10*fbm(N,3,1.0,6,(6,1));t=np.clip(t*.42,0,1)
b=.5+.10*fbm(N,1.5,1.2,8)+.085*fbm(N,4,1.0,7)
k=np.ones((N*2,N*2)) # cracks: walks that wander, fork and thin out
def walk(p,a,l,w):
    a0=a
    while l>0:
        a=a0+(a-a0)*.90+rng.normal(0,.15)+(.45*rng.normal() if rng.random()<.08 else 0);p=p+np.array((np.sin(a),np.cos(a)))*.8;l-=.8;yy,xx=int(p[0]),int(p[1])
        for dy in(0,1):
            for dx in(0,1): f=abs(1-dy-p[0]%1)*abs(1-dx-p[1]%1);q=(yy+dy)%(2*N),(xx+dx)%(2*N);k[q]=min(k[q],1-min(1,w*(.35+f*1.3)))
        if rng.random()<.004 and l>60: walk(p.copy(),a+rng.choice((-1,1))*rng.uniform(.5,1.2),l*rng.uniform(.25,.6),w*.75)
        if l<60: w*=.985
for _ in range(9): walk(rng.random(2)*2*N,rng.choice((0,np.pi/2,np.pi,-np.pi/2))+rng.normal(0,.5),rng.uniform(220,700),rng.uniform(.6,1.0))
k=k.reshape(N,2,N,2).mean((1,3));k=1-np.clip((1-k)*1.9,0,1)
save(9,np.dstack([t,b,k]),90)
