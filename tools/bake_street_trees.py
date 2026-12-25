# The trees along Indian streets, grown and painted from scratch: neem (two shapes), gulmohar, ashoka, keekar, a dusty shrub.
# Each gets a leaf atlas (single leaflets, painted), a crown of small cards in an order that can be thinned out with distance, a grown trunk in two
# levels of detail, bark, and eight pictures of itself for far away.
# python3 tools/bake_street_trees.py [kind ...]   (needs numpy, scipy, opencv and rast.so: gcc -O3 -march=native -shared -fPIC tools/rast.c -o rast.so; RAST=path)
import json,numpy as np,cv2,ctypes,sys,os,time
from scipy.ndimage import gaussian_filter,map_coordinates
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../public/a/trees/')
R=ctypes.CDLL(os.environ.get('RAST','/home/claude/dl/rast.so'));F=np.ctypeslib.ndpointer(np.float32,flags='C');U=np.ctypeslib.ndpointer(np.uint32,flags='C');B=np.ctypeslib.ndpointer(np.uint8,flags='C')
R.raster.argtypes=[F,F,F,U,ctypes.c_long,B,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,F,F,F]
f32=lambda *a:np.array(a,np.float32);nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-6);A=np.array
# ---------------------------------------------------------------- painting sprays. All in card units: x -.5..+.5, y 0 (where it joins the twig) .. 1
class Pad:
    def __init__(s,n,ss=4,z=.84): s.n,s.k,s.z=n,n*ss,z;s.C=np.zeros((s.k,s.k,3),np.float32);s.M=np.zeros((s.k,s.k),np.uint8)
    def px(s,p): p=np.asarray(p,float).reshape(-1,2);return np.round(np.stack([(p[:,0]*s.z+.5)*s.k,(1-p[:,1]*s.z)*s.k],1)*16).astype(np.int32)
    def poly(s,p,c,shade=0):
        q=s.px(p)
        if shade: # what lies under a leaf gets darker
            o=q+np.array([int(.010*s.k*16),int(.014*s.k*16)]);x0,y0=np.maximum(o.min(0)//16-1,0);x1,y1=np.minimum(o.max(0)//16+2,s.k)
            if x1>x0 and y1>y0: m=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillPoly(m,[o-A([x0,y0])*16],1,shift=4);s.C[y0:y1,x0:x1][m>0]*=shade
        cv2.fillPoly(s.C,[q],tuple(float(v) for v in c),shift=4);cv2.fillPoly(s.M,[q],255,shift=4)
    def line(s,p,w,c):
        q=s.px(p);t=max(1,int(round(w*s.k)));cv2.polylines(s.C,[q],False,tuple(float(v) for v in c),t,shift=4);cv2.polylines(s.M,[q],False,255,t,shift=4)
    def out(s): a=cv2.resize(s.M,(s.n,s.n),interpolation=cv2.INTER_AREA)/255.;c=cv2.resize(s.C*(s.M>0)[...,None],(s.n,s.n),interpolation=cv2.INTER_AREA)/np.maximum(a,1e-3)[...,None];a[[0,-1]]=0;a[:,[0,-1]]=0;return bleed(c,a),a
def bleed(C,a):
    c=C*(a>.02)[...,None];w=(a>.02).astype(np.float32);out=c.copy();cw=w.copy()
    for r in (3,7,15,31,63): k=cv2.blur(c,(r,r));kw=cv2.blur(w,(r,r));m=(cw<.5)&(kw>1e-4);out[m]=k[m]/kw[m][:,None];cw[m]=1
    out[cw<.5]=C[a>.3].mean(0) if (a>.3).any() else 0;return out.astype(np.float32)
rot=lambda v,a:A([v[0]*np.cos(a)-v[1]*np.sin(a),v[0]*np.sin(a)+v[1]*np.cos(a)])
def blade(P,o,d,L,W,c,r,bend=0.,wide=.42,wave=0,shade=.62):
    # one leaf: outline, one half lighter than the other, a pale midrib. r: random state
    t=np.linspace(0,1,8);an=bend*t;ax=np.cumsum(np.stack([np.cos(an),np.sin(an)],1)*L/7,0);ax-=ax[0];D=np.arctan2(d[1],d[0]);cs,sn=np.cos(D),np.sin(D);ax=np.stack([ax[:,0]*cs-ax[:,1]*sn,ax[:,0]*sn+ax[:,1]*cs],1)+o;nx=np.stack([-np.sin(an+D),np.cos(an+D)],1)
    w=(np.clip(t/wide,0,1)**.7*np.clip((1-t)/(1-wide),0,1)**.8)[:,None]*W/2;w2=w*(1+wave*np.sin(t*17+r.random()*6)[:,None]);k=r.uniform(.80,1.12);a,b=(1.13,.88) if r.random()<.5 else (.88,1.13)
    P.poly(np.r_[ax+nx*w2,ax[::-1]],c*k*a,shade);P.poly(np.r_[ax,(ax-nx*w2)[::-1]],c*k*b,0)
    if W*P.k>9: P.line(ax,W*.055,c*k*1.28+.006)
def pinnate(P,o,d,L,n,ll,lw,c,r,droop=0.,stem=(.16,.15,.06),sick=.35,wave=.0,open_=1.15,end=True):
    # a neem leaf: a curved stalk with pairs of sickle leaflets
    t=np.linspace(0,1,n*2+2);an=np.arctan2(d[1],d[0])+droop*t**1.3;ax=np.cumsum(np.stack([np.cos(an),np.sin(an)],1)*L/len(t),0)+o;P.line(ax,.0045,A(stem))
    for i in range(n):
        k=2+i*2;s=np.sin(np.pi*min(1,(i+1.6)/(n+.6)))**.5
        for sd in (1,-1):
            a=an[k]+sd*(open_-.45*i/n)+r.normal(0,.13);v=A([np.cos(a),np.sin(a)]);v=nrm(v+A([0,-.22]));blade(P,ax[k],v,ll*s*r.uniform(.85,1.1),lw*r.uniform(.75,1.05),c*r.uniform(.86,1.1),r,-sd*sick,wave=wave,shade=.72)
    if end: blade(P,ax[-1],A([np.cos(an[-1]),np.sin(an[-1])]),ll*.9,lw,c,r)
def feather(P,o,d,L,np_,pl,c,r,droop=0.,lw=.011,ll=.022):
    # a gulmohar or keekar leaf: a stalk with pairs of side stalks, each a comb of tiny leaflets
    t=np.linspace(0,1,np_*2+2);an=np.arctan2(d[1],d[0])+droop*t**1.3;ax=np.cumsum(np.stack([np.cos(an),np.sin(an)],1)*L/len(t),0)+o;P.line(ax,.005,c*.8+A([.02,.0,.0]))
    for i in range(np_):
        k=1+i*2;s=np.sin(np.pi*min(1,(i+1.4)/(np_+1.2)))**.6
        for sd in (1,-1):
            a=an[k]+sd*r.uniform(.95,1.2);b=np.linspace(0,1,7);q=np.cumsum(np.stack([np.cos(a-sd*b*.35),np.sin(a-sd*b*.35)-b*.12],1)*pl*s/7,0)+ax[k];w=ll*r.uniform(.8,1.1);cc=c*r.uniform(.82,1.16);nm=nrm(np.stack([-np.gradient(q[:,1]),np.gradient(q[:,0])],1));P.line(q,.003,cc*.7)
            m=max(5,int(pl*s/(lw*1.35)));u=np.linspace(.03,1,m)
            for e,uu in enumerate(u):
                p=A([np.interp(uu,b,q[:,0]),np.interp(uu,b,q[:,1])]);j=min(6,int(uu*6.9));g=w*np.sin(np.pi*min(1,uu*.75+.25))**.6;tg=A([nm[j][1],-nm[j][0]])
                for z in (1,-1): v=nm[j]*z*g+tg*g*.35;h=tg*lw*.42;P.poly([p-h*.6,p+v*.5-h,p+v,p+v*.55+h,p+h*.6],cc*(1.1 if z>0 else .9))
def twig(P,r,n=2,w=.012,c=(.10,.075,.05),reach=.8,sway=.12,side=.5):
    # the woody part of a spray: a wavy axis with side shoots. returns the points where leaves sit: place, direction, how far along
    t=np.linspace(0,1,12);ph=r.random()*6;x=np.sin(t*2.6+ph)*sway*t;x-=x[0];m=np.stack([x,t*reach],1);S=[]
    for i in range(11): P.line(m[i:i+2],w*(1-.75*t[i]),A(c)*(.9+.3*r.random()))
    g=nrm(np.gradient(m,axis=0));S+=[(m[i],g[i],t[i]) for i in range(3,12)]
    for j in range(n):
        i=2+int((j+.3)*8/max(n,1));sd=1 if j&1 else -1;d=rot(g[i],sd*r.uniform(.65,.95));L=side*r.uniform(.7,1.05)*(1-.45*t[i]);b=np.linspace(0,1,7);q=np.stack([m[i]+d*L*u+A([0,-.10*u*u*side]) for u in b])
        for e in range(6): P.line(q[e:e+2],w*.6*(1-.6*b[e]),A(c))
        h=nrm(np.gradient(q,axis=0));S+=[(q[e],h[e],.35+.65*b[e]) for e in range(1,7)]
    return S
NEEM=A([.082,.128,.036])
def s_neem(n,r,v):
    P=Pad(n);S=twig(P,r,3 if v%3 else 2,reach=.62,side=.42);r.shuffle(S);S.sort(key=lambda q:q[2])
    for lay in (.55,.78,1.):
        for o,d,t in S:
            if r.random()>.62: continue
            a=r.choice([-1,1])*r.uniform(.35,1.25)*(1.1-.55*t);dd=nrm(rot(d,a)+A([0,-.16*lay]));young=t>.85 and r.random()<.35;c=NEEM*lay*r.uniform(.85,1.12)
            if young: c=A([.130,.165,.040])*lay
            elif r.random()<.05: c=A([.24,.20,.045])*lay
            pinnate(P,o,dd,r.uniform(.25,.36),r.integers(5,8),.092,.026,c,r,droop=-np.sign(dd[0]+1e-6)*r.uniform(.25,.9))
    return P.out()
def s_gul(n,r,v):
    P=Pad(n);S=twig(P,r,2,w=.016,c=(.17,.14,.11),reach=.45,side=.32);S.sort(key=lambda q:q[2]);G=A([.092,.142,.036])
    for lay in (.6,.82,1.):
        for o,d,t in S:
            if t<.4 or r.random()>.46: continue
            a=r.choice([-1,1])*r.uniform(.15,1.35);dd=nrm(rot(d,a)+A([0,-.05]));feather(P,o,dd,r.uniform(.34,.48),r.integers(7,10),.125,G*lay*r.uniform(.85,1.12),r,droop=-np.sign(dd[0]+1e-6)*r.uniform(.2,.8))
    if v in (4,8): # two sprays carry flowers: five wide petals, one paler
        for k in range(15):
            o=S[int(r.integers(len(S)//2,len(S)))][0]+r.normal(0,.07,2)+A([0,.05]);c0=A([.62,.085,.018])*r.uniform(.7,1.15);a0=r.random()*6
            for i in range(5): a=a0+i*1.257;d=A([np.cos(a),np.sin(a)*.8]);blade(P,o+d*.006,d,.052,.040,(c0 if i else A([.70,.34,.16])),r,wide=.7,shade=.8)
    return P.out()
def s_ash(n,r,v): # polyalthia: long hanging wavy leaves on a hanging twig
    P=Pad(n);S=twig(P,r,1,w=.012,reach=.72,sway=.06,side=.4);G=A([.060,.110,.026])
    for lay in (.55,.8,1.):
        for k in range(17): u=(k+r.random())/17;o=A([np.interp(u*.72,[0,.72],[0,0])+S[min(len(S)-1,int(u*8))][0][0]*.8,u*.72+.02]);sd=1 if k&1 else -1;d=nrm(A([sd*r.uniform(.45,1.0),r.uniform(.25,.95)]));blade(P,o,d,r.uniform(.27,.36),.062,G*lay*r.uniform(.85,1.2)*(A([1.5,1.35,1.1]) if u>.88 else 1),r,-sd*r.uniform(.2,.7),wide=.35,wave=.16)
    return P.out()
def s_keek(n,r,v):
    P=Pad(n);S=twig(P,r,5,w=.011,c=(.15,.115,.075),reach=.9,sway=.16,side=.62);S.sort(key=lambda q:q[2]);G=A([.105,.135,.050])
    for lay in (.62,.85,1.05):
        for o,d,t in S:
            if r.random()>.52: continue
            for z in (1,-1):
                dd=nrm(rot(d,z*r.uniform(.6,1.4)));feather(P,o,dd,r.uniform(.045,.07),2,.085,G*lay*r.uniform(.8,1.15),r,lw=.010,ll=.015)
    for o,d,t in S[::4]:
        for z in (1,-1): P.line([o,o+rot(d,z*1.1)*.035],.003,A([.42,.38,.30]))
    return P.out()
def s_shrub(n,r,v):
    P=Pad(n);S=twig(P,r,4,w=.012,c=(.17,.14,.09),reach=.82,side=.5);S.sort(key=lambda q:q[2]);G=A([.100,.130,.052])
    for lay in (.55,.8,1.):
        for o,d,t in S:
            for z in range(2):
                if r.random()>.8: continue
                dd=nrm(rot(d,r.choice([-1,1])*r.uniform(.3,1.3)));blade(P,o,dd,r.uniform(.07,.115),.046,G*lay*r.uniform(.8,1.2)*(A([1.5,1.15,.8]) if r.random()<.09 else 1),r,r.normal(0,.3),wide=.5)
    return P.out()
def atlas(fn,ts,gx,gy,seed):
    T=np.zeros((ts*gy,ts*gx,3),np.float32);a=np.zeros((ts*gy,ts*gx),np.float32)
    for i in range(gx*gy): X,Y=i%gx*ts,i//gx*ts;c,al=fn(ts,np.random.default_rng(seed*100+i),i);T[Y:Y+ts,X:X+ts]=c;a[Y:Y+ts,X:X+ts]=al
    return T,a
# ---------------------------------------------------------------- bark, 512 px, tiles both ways: x once round the trunk, y two metres
def tnoise(n,fx,fy,r): # noise that repeats, by filtering white noise round the edges
    w=np.fft.rfft2(r.normal(size=(n,n)));kx=np.fft.rfftfreq(n)*n;ky=np.fft.fftfreq(n)*n;g=np.exp(-((kx[None]/fx)**2+(ky[:,None]/fy)**2)/2)*(((kx[None]/fx)**2+(ky[:,None]/fy)**2)>.12);q=np.fft.irfft2(w*g,(n,n));return (q/q.std()).astype(np.float32)
def bark(kind,seed):
    r=np.random.default_rng(seed);n=512
    if kind in('neem','keekar'): # plates between long interlaced cracks
        w=tnoise(n,5,3,r)*6;b=tnoise(n,26 if kind=='neem' else 30,6 if kind=='neem' else 9,r);b=map_coordinates(b,np.mgrid[0:n,0:n].astype(np.float32)+np.stack([np.zeros((n,n),np.float32),w]),order=1,mode='wrap');rd=np.clip(np.abs(b)*1.5,0,1)**.65;fine=tnoise(n,90,34,r);big=tnoise(n,3,3,r);h=rd*(1+.10*fine)
        lo,hi=(A([.030,.024,.019]),A([.150,.125,.100])) if kind=='neem' else (A([.040,.028,.018]),A([.165,.125,.088]));c=lo+(hi-lo)*np.clip(h,0,1.2)[...,None]*(1+.13*big+.10*fine)[...,None]
    else: # smooth and grey with rings and pores
        big=tnoise(n,4,6,r);ring=tnoise(n,5,60,r);fine=tnoise(n,70,70,r);po=np.clip(tnoise(n,46,120,r)-1.7,0,1);h=.7+.10*big+.10*np.clip(ring,-2,1)+.06*fine-.5*po;hi=A([.235,.205,.165]) if kind=='gulmohar' else A([.150,.130,.105]);c=hi*np.clip(h,.1,1.3)[...,None]*A([1,1,1])
    gx=np.roll(h,-1,1)-np.roll(h,1,1);gy=np.roll(h,-1,0)-np.roll(h,1,0);return np.clip(c*np.clip(1+.55*(gx-gy),.6,1.5)[...,None],0,1)
# ---------------------------------------------------------------- growing the wood: branches reach for points spread through the crown
def grow(r,att,stem,step,ki,kd,grav=0.,out=.0):
    P=[p for p in stem];Pa=[-1]+list(range(len(stem)-1));P=[A(p,float) for p in P];att=att.copy();alive=np.ones(len(att),bool)
    for it in range(400):
        X=np.array(P);d2=((att[alive][:,None]-X[None])**2).sum(2) if alive.any() else None
        if d2 is None: break
        j=d2.argmin(1);m=np.sqrt(d2[np.arange(len(j)),j]);ok=m<ki;al=np.flatnonzero(alive);kill=m<kd;V={}
        for q,n in zip(al[ok],j[ok]): V.setdefault(n,[]).append(nrm(att[q]-X[n]))
        new=0
        for n,l in V.items():
            v=np.mean(l,0);par=X[n]-X[Pa[n]] if Pa[n]>=0 else A([0,1,0]);v=nrm(nrm(v)+nrm(par)*.55+r.normal(0,.12,3)+A([0,-grav,0]));q=X[n]+v*step
            if min(((A(P[len(X):])-q)**2).sum(1).min() if len(P)>len(X) else 9,((X-q)**2).sum(1).min())<(step*.35)**2: continue
            P.append(q);Pa.append(n);new+=1
        alive[al[kill]]=False
        if not new or len(P)>6000: break
    return np.array(P),np.array(Pa)
def radii(P,Pa,tip,r0,e=2.35):
    n=len(P);w=np.zeros(n);kid=np.zeros(n,int);np.add.at(kid,Pa[Pa>=0],1);w[kid==0]=tip**e
    for i in range(n-1,0,-1): w[Pa[i]]+=w[i]*(1.0) if True else 0
    rd=w**(1/e);k=np.log(r0/tip)/np.log(rd[0]/tip);return tip*(rd/tip)**k,kid
def tubes(P,Pa,rd,minr,sides,flare,simp,uvl=2.,lob=0,r=None):
    # chains of nodes -> tapered tubes. the thickest child carries its parent on
    n=len(P);ch=[[] for _ in range(n)]
    for i in range(1,n): ch[Pa[i]].append(i)
    st=[(0,-1)];V=[];N=[];UV=[];I=[];rad=[]
    while st:
        s,p=st.pop();c=[p] if p>=0 else [];i=s;c.append(i)
        while ch[i]:
            k=sorted(ch[i],key=lambda j:-rd[j])
            for j in k[1:]:
                if rd[j]>minr: st.append((j,i))
            if rd[k[0]]<=minr: break
            i=k[0];c.append(i)
        if len(c)<2: continue
        q=P[c].copy();ra=rd[c].copy()
        if p>=0: ra[0]=min(ra[0]*.8,ra[1]*1.35)
        for _ in range(2): q[1:-1]=q[1:-1]*.5+(q[:-2]+q[2:])*.25
        keep=[0];
        for k in range(1,len(q)-1): # drop points on nearly straight runs
            a=q[keep[-1]];b=q[k];d=q[min(k+1,len(q)-1)];L=np.linalg.norm(b-a);dev=np.linalg.norm(np.cross(b-a,d-a))/max(np.linalg.norm(d-a),1e-6)
            if dev>simp*max(ra[k],.02) or L>1.2*simp or (p<0 and q[k][1]<.7 and simp<1.5): keep.append(k)
        keep.append(len(q)-1);q=q[keep];ra=ra[keep]
        S=next(s for lim,s in sides if ra[min(1,len(ra)-1)]>=lim);T=nrm(np.gradient(q,axis=0));u=nrm(np.cross(T[0],A([.3,.1,1.])));L=0;b0=len(V);nt=max(1,round(ra[0]*6.283/1.1)) if ra[0]>.09 else 1
        for k in range(len(q)):
            u=nrm(u-T[k]*(u@T[k]));v=np.cross(T[k],u);L+=np.linalg.norm(q[k]-q[k-1]) if k else 0
            for s in range(S+1):
                a=s/S*6.28318;d=u*np.cos(a)+v*np.sin(a);R=ra[k]
                if p<0: y=q[k][1];f=np.exp(-max(y,0)/flare[0]);R*=1+f*flare[1]*(1+.55*np.cos(a*lob+1.)*(f>.05))+.07*np.cos(a*3+L*2.2)*(S>5)
                V.append(q[k]+d*R);N.append(nrm(d+T[k]*0+(A([0,.35,0])*np.exp(-max(q[k][1],0)/flare[0]) if p<0 else 0)));UV.append((s/S*nt*(.35 if ra[0]<.05 else 1),L/uvl));rad.append(ra[0])
        for k in range(len(q)-1):
            for s in range(S): a=b0+k*(S+1)+s;b=a+S+1;I+=[a,a+1,b,a+1,b+1,b]
    return np.array(V,np.float32),np.array(N,np.float32),np.array(UV,np.float32),np.array(I,np.int64)
def patch(r0,R,r): # the bare soil and litter round the foot, a little heap that fades out at its rim. uv.x > 8 marks it for the shader: 10 at the trunk .. 9 at the rim
    V=[];N=[];UV=[];I=[];S=14
    for k,(q,y) in enumerate(((r0*.8,.075),(R*.55,.045),(R,-.03))):
        for s in range(S+1): a=s/S*6.28318;w=1+(k>0)*.13*np.sin(a*3+1)*(1+.4*np.sin(a*2));V.append((np.cos(a)*q*w,y,np.sin(a)*q*w));N.append((np.cos(a)*.12,.99,np.sin(a)*.12));UV.append((10-k*.5,a))
    for k in range(2):
        for s in range(S): a=k*(S+1)+s;b=a+S+1;I+=[a,a+1,b,a+1,b+1,b]
    return np.array(V,np.float32),np.array(N,np.float32),np.array(UV,np.float32),np.array(I,np.int64)
def ball(r,n,shell=.0): v=nrm(r.normal(size=(n,3)));return v*(r.random(n)**(1/3)*(1-shell)+shell*r.random(n)**.12)[:,None]
def lumps(r,n,c,e,m,size): # the crown as a heap of rounded masses with gaps between them: points inside m balls that sit in one ellipsoid
    k=ball(r,m*9,.6);o=[k[0]]
    for q in k[1:]:
        if len(o)<m and min(np.linalg.norm(q-p) for p in o)>size*1.18: o.append(q)
    o=A(o);i=r.integers(0,len(o),n);q=o[i]*(1-size*.45)+ball(r,n,.35)*size*r.uniform(.8,1.15,(len(o),1))[i];return q*A(e)+A(c)
def stem(r,h,lean,step): t=np.linspace(0,1,max(3,int(h/step)));ph=r.random(2)*6;return np.stack([np.sin(t*2+ph[0])*lean*t,t*h,np.sin(t*1.7+ph[1])*lean*t],1)-A([0,.06,0])
def fork(r,st,n,L,up,step): # main limbs that leave the trunk low down
    P=[p for p in st];Pa=[-1]+list(range(len(st)-1));b=len(st)-1;a0=r.random()*6
    for i in range(n):
        a=a0+i*6.283/n+r.normal(0,.2);d=nrm(A([np.cos(a),up*r.uniform(.8,1.25),np.sin(a)]));q=st[b-(i&1)];p=b-(i&1);l=L*r.uniform(.75,1.2)
        for k in range(int(l/step)): d=nrm(d+A([0,.05,0])+r.normal(0,.07,3));q=q+d*step;P.append(q);Pa.append(p);p=len(P)-1
    return np.array(P),np.array(Pa)
def tree(kind,r): # returns nodes, parents, attractors' crown centre
    if kind in('neem','neem2'):
        two=kind=='neem2';H=6.6;att=lumps(r,620,(0,4.3 if not two else 4.5,0),(3.15,2.2,3.15) if not two else (2.8,2.1,3.0),17 if not two else 14,.34);att=att[att[:,1]>1.75];st,pa=fork(r,stem(r,1.35 if not two else 1.8,.10 if not two else .22,.18),4 if not two else 3,1.5,1.25,.18);tip,r0=.0075,.165
        P,Pa=cont(r,att,st,pa,.17,1.6,.26,.02)
    elif kind=='gulmohar': # a flat wide umbrella on spreading limbs
        q=lumps(r,560,(0,0,0),(1,1,1),17,.36);q[:,1]=q[:,1]*.62+.45*(1-(q[:,0]**2+q[:,2]**2));att=q*A([3.7,1.5,3.7])+A([0,4.2,0]);att=att[att[:,1]>2.9];st,pa=fork(r,stem(r,1.7,.16,.18),5,2.1,.85,.18);tip,r0=.009,.175;P,Pa=cont(r,att,st,pa,.18,1.9,.30,-.05)
    elif kind=='keekar': # several thin crooked stems, wider than high
        att=lumps(r,480,(0,2.35,0),(2.4,1.5,2.4),13,.33);att=att[att[:,1]>.7];st,pa=fork(r,stem(r,.42,.05,.14),6,1.2,1.0,.14);tip,r0=.0055,.085;P,Pa=cont(r,att,st,pa,.14,1.3,.22,.04,wild=.2)
    elif kind=='ashoka':
        t=r.random(420)**.9;w=.62*np.sin(np.pi*np.clip(t*.80+.18,0,1))**.75;a=r.random(420)*6.283;q=w*np.sqrt(r.random(420)*.75+.25);att=np.stack([np.cos(a)*q,.95+t*7.0,np.sin(a)*q],1);s=stem(r,7.7,.05,.2);tip,r0=.005,.095;P,Pa=cont(r,att,s,A([-1]+list(range(len(s)-1))),.12,.9,.18,.25)
    else: # shrub
        q=ball(r,260,.35);att=q*A([.85,.62,.85])+A([0,.72,0]);att=att[att[:,1]>.18];st,pa=fork(r,stem(r,.12,.02,.05),8,.5,1.1,.07);tip,r0=.004,.022;P,Pa=cont(r,att,st,pa,.07,.7,.12,0)
    rd,kid=radii(P,Pa,tip,r0);return P,Pa,rd,kid
def cont(r,att,st,pa,step,ki,kd,grav,wild=.12):
    # grow() with a given start
    P=list(st);Pa=list(pa);alive=np.ones(len(att),bool)
    for it in range(300):
        X=np.array(P);al=np.flatnonzero(alive)
        if not len(al): break
        d2=((att[al][:,None]-X[None])**2).sum(2);j=d2.argmin(1);m=np.sqrt(d2[np.arange(len(j)),j]);V={}
        for q,n in zip(al[m<ki],j[m<ki]): V.setdefault(int(n),[]).append(nrm(att[q]-X[n]))
        new=0
        for n,l in V.items():
            par=X[n]-X[Pa[n]] if Pa[n]>=0 else A([0,1,0]);v=nrm(nrm(np.mean(l,0))+nrm(par)*.5+r.normal(0,wild,3)-A([0,grav,0]));q=X[n]+v*step
            if ((np.array(P)-q)**2).sum(1).min()<(step*.45)**2: continue
            P.append(q);Pa.append(n);new+=1
        alive[al[m<kd]]=False
        if not new: break
    return np.array(P),np.array(Pa)
SP=dict( # n: cards, sz: card size in metres, near: share of the cards that is left far off
 neem=dict(seed=11,tex='neem',n=560,sz=.90,fn=s_neem,ts=340,g=(3,3),droop=.35,bk='neem',bark='neem',soil=.95),
 neem2=dict(seed=23,tex='neem',n=500,sz=.90,fn=None,ts=340,g=(3,3),droop=.45,bk='neem',bark='neem',soil=.9),
 gulmohar=dict(seed=5,tex='gulmohar',n=540,sz=1.08,fn=s_gul,ts=340,g=(3,3),droop=-.05,flat=.75,bk='gulmohar',bark='gulmohar',soil=1.0,flower=.05),
 ashoka=dict(seed=7,tex='ashoka',n=640,sz=.68,fn=s_ash,ts=256,g=(4,2),droop=1.25,bk='ashoka',bark='ashoka',soil=.55),
 keekar=dict(seed=9,tex='keekar',n=380,sz=1.05,fn=s_keek,ts=256,g=(4,2),droop=.18,bk='keekar',bark='keekar',soil=.7),
 shrub=dict(seed=3,tex='shrub2',n=230,sz=.52,fn=s_shrub,ts=256,g=(4,2),droop=-.15,bk='ashoka',bark='ashoka',soil=.45))
def bake(kind,FW=256,FH=256):
    t0=time.time();o=SP[kind];r=np.random.default_rng(o['seed']);P,Pa,rd,kid=tree(kind,r);gx,gy=o['g'];ts=o['ts'];tp=OUT+o['tex']
    if o['fn']:
        T,a=atlas(o['fn'],ts,gx,gy,o['seed']);W,Hh=(1024,1024) if gx==3 else (1024,512);T2=np.zeros((Hh,W,3),np.float32);a2=np.zeros((Hh,W),np.float32);T2[:T.shape[0],:T.shape[1]]=T;a2[:T.shape[0],:T.shape[1]]=a
        cv2.imwrite(tp+'_t.webp',np.hstack([np.clip(np.clip(T2[...,::-1],0,1)**(1/2.2)*255+.5,0,255),np.repeat(np.clip(a2*255+.5,0,255)[...,None],3,2)]).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84]);print(kind,'atlas',[round(float((a[Y*ts:Y*ts+ts,X*ts:X*ts+ts]>.5).mean()),2) for Y in range(gy) for X in range(gx)],round(time.time()-t0,1),flush=True)
        cv2.imwrite(tp+'_b0.webp',np.clip(bark(o['bark'],o['seed'])[...,::-1]**(1/2.2)*255+.5,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,74])
    im=cv2.imread(tp+'_t.webp');W_=im.shape[1]//2;im=np.dstack([im[:,:W_],im[:,W_:,0]]);H_,W_=im.shape[:2];TT=np.flipud(im).copy();TT[...,3]=np.where(TT[...,3]>110,255,0)
    # ---- leaf cards: a spray on every thin twig, spread evenly, in an order of which the first quarter still covers the whole crown
    thin=np.flatnonzero((rd<np.percentile(rd,86))&(P[:,1]>(.3 if kind=='shrub' else .55 if kind in('keekar',) else 1.1)));Tn=np.array([P[i]-P[Pa[i]] for i in thin]);Tn=nrm(Tn);m=o['n'];k=r.integers(0,len(thin),m*5);C=P[thin][k]+r.normal(0,.05,(m*5,3));D=Tn[k];o_=[int(np.argmax(C[:,1]))];dm=((C-C[o_[0]])**2).sum(1)
    for _ in range(m-1): j=int(np.argmax(dm*(.55+.45*r.random(len(dm)))));o_.append(j);dm=np.minimum(dm,((C-C[j])**2).sum(1))
    C=C[o_];D=D[o_];cen=C.mean(0);cen=A([0,cen[1],0]);out=nrm(C-cen);y=nrm(D*.8+out*.55+r.normal(0,.28,(m,3))+A([0,-o['droop'],0]));
    if o.get('flat'): y[:,1]*=1-o['flat'];y=nrm(y)
    nn=r.normal(0,1,(m,3))+out*.5+(A([0,2.2,0]) if o.get('flat') else A([0,.25,0]));nn=nrm(nn-y*(nn*y).sum(1,keepdims=True));x=np.cross(y,nn);sz=o['sz']*r.uniform(.74,1.18,m);base=C-y*(sz*.12)[:,None];sl=r.integers(0,gx*gy,m)
    if kind=='gulmohar': up=(C[:,1]>np.percentile(C[:,1],45));fl=A([4,8]);sl=np.where(np.isin(sl,fl),(sl+1)%9,sl);sl=np.where(np.isin(sl,fl),0,sl);sl=np.where(up&(r.random(m)<o['flower']/.45*1.0),r.choice(fl,m),sl)
    X0=sl%gx*ts;Y0=sl//gx*ts;fx=r.random(m)<.5;u0=(X0+1)/W_;u1=(X0+ts-1)/W_;u0,u1=np.where(fx,u1,u0),np.where(fx,u0,u1);v0=1-(Y0+ts-1)/H_;v1=1-(Y0+1)/H_
    hx=x*(sz/2)[:,None];hy=y*sz[:,None];cc=base+hy*.5;off=np.stack([-hx-hy*.5,hx-hy*.5,hx+hy*.5,-hx+hy*.5],1);UV=np.stack([np.stack([u0,v0],1),np.stack([u1,v0],1),np.stack([u1,v1],1),np.stack([u0,v1],1)],1).reshape(-1,2).astype(np.float32);LP=(cc[:,None]+off).reshape(-1,3).astype(np.float32);Q=(np.arange(m)[:,None]*4+A([0,1,2,0,2,3])).reshape(-1);off=off.reshape(-1,3).astype(np.float32);cc4=np.repeat(cc,4,0).astype(np.float32)
    H=float(np.percentile(LP[:,1],99.6));rad=float(np.percentile(np.hypot(LP[:,0],LP[:,2]),98))
    # ---- light inside the crown: how much leaf lies towards the sky, and normals that follow its masses
    g=max(H,rad*2)/44;lo=LP.min(0)-4*g;lo[1]=min(lo[1],-g);dim=((LP.max(0)-lo)/g+5).astype(int);Gd=np.zeros(dim,np.float32)
    for w in r.random((24,4)): w=np.sort(w);b=np.stack([w[0],w[1]-w[0],w[2]-w[1],1-w[2]]);q=(LP.reshape(-1,4,3)*b[None,:,None]).sum(1);np.add.at(Gd,tuple(((q-lo)/g).astype(int).T),(sz/o['sz'])**2/24)
    Gd/=np.percentile(Gd[Gd>0],80);Gd=gaussian_filter(np.minimum(Gd,2.2),.8);ix=np.stack(np.meshgrid(*[np.arange(n) for n in dim],indexing='ij')).astype(np.float32);AO=np.zeros_like(Gd);W=0
    for i in range(20):
        yy=1-(i+.5)/20*1.4;an=i*2.39996;q=np.sqrt(max(0,1-yy*yy));dv=(np.cos(an)*q,yy,np.sin(an)*q);S=np.zeros_like(Gd)
        for s in (1.2,2.4,3.8,5.5,7.5,10): S+=map_coordinates(Gd,ix+A(dv)[:,None,None,None]*s,order=1,mode='constant')*(1.2+s*.18)
        w=1+.8*yy;AO+=w*np.exp(-.17*S);W+=w
    AO/=W;G2=gaussian_filter(Gd,2.2);gr=-np.stack(np.gradient(G2));gr/=np.linalg.norm(gr,axis=0)+2e-3;Cy=(LP[:,1].min()+H)/2;C3=np.stack([(ix[i]*g+lo[i])-[0,Cy,0][i] for i in range(3)]);C3[1]*=1.3*rad/max((H-LP[:,1].min())/2,.1) if kind!='ashoka' else .12;C3/=np.linalg.norm(C3,axis=0)+1e-5;NG=gr*.9+C3*.8;NG[1]+=.12
    smp=lambda Q_,p:map_coordinates(Q_,((p-lo)/g-.5).T,order=1,mode='nearest');amb=np.percentile(smp(AO,LP),97);aof=lambda p:np.clip(.30+.70*np.clip(smp(AO,p)/amb,0,1.03)**1.3,0,1);nof=lambda p:nrm(np.stack([smp(NG[i],p) for i in range(3)],1))
    fN=np.cross(off[1::4]-off[0::4],off[2::4]-off[0::4]);fN=nrm(fN);fN*=np.sign((fN*nof(cc)).sum(1,keepdims=True)+1e-6);LN=nrm(nof(LP)*.75+np.repeat(nof(cc)*.35+fN*.30+r.normal(0,.10,(m,3)),4,0)).astype(np.float32);LA=aof(LP*.6+cc4*.4).astype(np.float32)
    # ---- wood in two levels, the second for beyond the first few trees
    sid=[(.075,8),(.035,5),(.02,4),(0,3)];sid2=[(.075,5),(.03,3),(0,3)];mr=o.get('minr',.0135 if kind not in('shrub','ashoka') else .0085 if kind=='ashoka' else .005);fl=(.16,1.0) if kind not in('shrub','keekar') else (.08,.5);W0=tubes(P,Pa,rd,mr,sid,fl,1.1,lob=5);W1=tubes(P,Pa,rd,mr*2.3,sid2,(.16,.5),2.2,lob=1);S=patch(rd[0]*1.3,o['soil'],r);join=lambda a,b:(np.r_[a[0],b[0]],np.r_[a[1],b[1]],np.r_[a[2],b[2]],np.r_[a[3],b[3]+len(a[0])]);wood=W0;W0=join(W0,S);W1=join(W1,S)
    # ---- eight pictures of itself
    hh=float(LP[:,1].max())*1.015+.01*H;ww=max(rad*2.16,hh*FW/FH);s=min(FW/ww,FH/hh);hh=FH/s;ww=FW/s;ss=4;w,h=FW*ss,FH*ss;CC=np.zeros((FH*2,FW*4,3),np.float32);AA=np.zeros((FH*2,FW*4),np.float32);NN=np.zeros_like(CC);bk=cv2.cvtColor(cv2.imread(OUT+o['bk']+'_b0.webp'),cv2.COLOR_BGR2BGRA);wp,wn,wu,wi=wood;wu=wu.copy()
    for v in range(8):
        a=v/8*2*np.pi;az=f32(np.sin(a),0,np.cos(a));ax=f32(np.cos(a),0,-np.sin(a));M=np.stack([ax,f32(0,-1,0),az],1);buf=[]
        for ns in ('n','a'):
            zb=np.full(w*h,-1e9,np.float32);co=np.zeros(w*h*3,np.float32);no=np.zeros(w*h*3,np.float32)
            for p,n,u,i,t,ao in ((LP,LN,UV,Q,TT,LA),(wp,wn,wu,wi,bk,np.clip(aof(wp),.3,1).astype(np.float32))):
                V=(p[i]-f32(0,hh/2-.01*H,0)).astype(np.float32)@M;V[:,:2]=V[:,:2]*s*ss+f32(w/2,h/2);q=n[i] if ns=='n' else np.repeat(ao[i][:,None],3,1);R.raster(np.ascontiguousarray(V,np.float32),np.ascontiguousarray(q,np.float32),np.ascontiguousarray(u[i],np.float32),np.arange(len(i),dtype=np.uint32),len(i)//3,t,t.shape[1],t.shape[0],w,h,zb,co,no)
            buf.append((zb,co,no))
        cov=(buf[0][0]>-1e8).astype(np.float32).reshape(h,w);col=((buf[0][1].reshape(h,w,3)/255)**2.2)*buf[1][2].reshape(h,w,3);n=buf[0][2].reshape(h,w,3);dn=lambda q:cv2.resize(q,(FW,FH),interpolation=cv2.INTER_AREA);al=dn(cov);c=dn(col)/np.maximum(al,1e-4)[...,None];n=nrm(dn(n));X,Y=(v%4)*FW,(v//4)*FH;CC[Y:Y+FH,X:X+FW]=bleed(c,al);AA[Y:Y+FH,X:X+FW]=al;NN[Y:Y+FH,X:X+FW]=np.dstack([n@ax,n[...,1],n@az])
    wr=lambda n,i,q:cv2.imwrite(OUT+kind+n+'.webp',np.clip(i*255+.5,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q]);wr('_i',np.clip(CC,0,1)**(1/2.2),82);wr('_a',np.repeat(np.clip(AA,0,1)[...,None],3,2),80);nn=np.where((AA>.05)[...,None],NN,f32(0,0,1))*.5+.5;wr('_n',cv2.resize(nn[...,::-1],(FW*2,FH),interpolation=cv2.INTER_AREA),78)
    # ---- file: cards (centre, offset, uv, normal+light), then wood level 0 and 1 (place, uv, normal+light, index)
    ps=max(H,rad,float(np.abs(wp).max()))*1.15;us=16.;i16=lambda q,k:np.round(np.clip(q/k,-1,1)*32767).astype('<i2').tobytes();n8=lambda n,a:np.round(np.clip(np.dstack([n[:,None],a[:,None,None]]),-1,1)*127).astype(np.int8).tobytes();blob=[i16(cc4,ps),i16(off,ps),np.round(np.clip(np.c_[UV[:,0],1-UV[:,1]],0,1)*65535).astype('<u2').tobytes(),n8(LN,LA)];nw=[];
    for wv,wnr,wuv,wix in (W0,W1): blob+=[i16(wv,ps),i16(np.c_[wuv[:,0],np.minimum(wuv[:,1],15.9)],us),n8(wnr,np.clip(aof(wv),.34,1)),wix.astype('<u2').tobytes()+(b'\0\0' if len(wix)&1 else b'')];nw+=[len(wv),len(wix)]
    blob=[b+b'\0'*(-len(b)%4) for b in blob];open(OUT+kind+'.bin','wb').write(b''.join(blob));meta=json.load(open(OUT+'trees.json'));meta[kind]=dict(v=2,h=round(H,3),r=round(rad,3),iw=round(ww,4),ih=round(hh,4),ps=ps,us=us,nc=m,wood=nw,tex=o['tex'],bk=o['bk'],nb=1,sz=o['sz']);json.dump(meta,open(OUT+'trees.json','w'),separators=(',',':'))
    vis=AA>.6;print(kind,'h',round(H,2),'r',round(rad,2),'nodes',len(P),'cards',m,'wood tris',nw[1]//3,nw[3]//3,'bin',sum(map(len,blob)),'cover',round(float(AA.mean()),2),'colour',CC[vis][:,::-1].mean(0).round(3),round(time.time()-t0,1),'s',flush=True)
    return CC,AA,NN
if __name__=='__main__':
    for k in sys.argv[1:] or SP: bake(k)
