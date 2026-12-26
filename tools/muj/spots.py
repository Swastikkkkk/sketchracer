# The places people start from, one by one. Run inside models.py after wild.py. Layout, sizes and colours were noted down while looking round each of them in street panoramas of April 2026 (Highway King: February 2025); every shape is
# modelled here from scratch, boards carry plain lettering only. x runs to the right as seen from the street, z towards it, 0 is the front line (campus.py says where that is)
import re as _re,textwrap as _tw
def palm(b,x,y,z,h,l,r): # ringed trunk, a crown of arching feathered fronds
    lean=r.uniform(-.25,.25,2);m=7 if not l else 3
    for i in range(m): a,c=i/m,(i+1)/m;b.bar((x+lean[0]*a*a,y+h*a-.2,z+lean[1]*a*a),(x+lean[0]*c*c,y+h*c-.2+.05,z+lean[1]*c*c),.17-.05*a,CONC,(.27,.21,.15),8 if not l else 5)
    tx,ty,tz=x+lean[0],y+h-.15,z+lean[1];F=17 if not l else 9
    for f in range(F):
        an=f*2.39996+r.uniform(-.2,.2);up=1.15-1.35*(f/F)+r.uniform(-.1,.1);L=r.uniform(2.1,2.7)*(.8+.05*h);n=8 if not l else 4;P=[];e=up;p=np.array([tx,ty,tz]);u=np.array([np.cos(an),0,np.sin(an)]);s_=np.array([-np.sin(an),0,np.cos(an)])
        for i in range(n+1): P.append(p.copy());p=p+(u*np.cos(e)+np.array([0,1,0])*np.sin(e))*L/n;e-=.26*8/n*(.7+.6*i/n)
        for i in range(n):
            w0,w1=[.52*np.sin(np.pi*min(1,(.10+.9*q/n)))**.6*(L/2.6) if q<n else .03 for q in(i,i+1)];dr=np.array([0,-.32,0]);k=1 if l else 3
            for sg in(-1,1):
                for j in range(k): # leaflets with gaps
                    t0,t1=j/k,(j+(1 if l else .62))/k;A=P[i]*(1-t0)+P[i+1]*t0;C=P[i]*(1-t1)+P[i+1]*t1;wa=w0*(1-t0)+w1*t0;tip=(P[i+1]-P[i])*(.9 if not l else .2);D=A+(s_*sg+dr)*wa+tip;E_=C+(s_*sg+dr)*wa*.96+tip*.9;col=(.060+.02*(f%3),.115+.02*(f%3),.022) if f<F*.8 else (.17,.135,.05)
                    b.quad(A,C,E_,D,13,col);b.quad(D,E_,C,A,13,col)
BEI=(.76,.64,.47);TER=(.50,.125,.065);TERD=(.36,.09,.05);SAND=(.46,.36,.25);LST=[(.60,.53,.42),(.55,.48,.38),(.63,.57,.47)];SHR=(.27,.045,.022);TIN2=(.27,.33,.38);TEAL=(.10,.30,.33);PUR=(.17,.055,.24);PK=(.50,.16,.27);TYE=(.40,.43,.42);WPL=(.66,.64,.59);LOG=(.23,.145,.075);PIPE=(.33,.34,.34);BGR=(.40,.39,.37)
BOUG=(.62,.05,.20);BOUW=(.70,.62,.50)
def spot(name,x,z,ry,fn,far=760,near=170):
    x,z=round(float(x),1),round(float(z),1) # as Site keeps them: boards stand only a finger off their walls
    def F(lods):
        S=Site(name,x,z,None,far,near);c,s=np.cos(np.radians(ry)),np.sin(np.radians(ry));wd=lambda a,b:(x+a*c+b*s,z-a*s+b*c);gy=lambda a,b:dem(*wd(a,b))-S.y
        def sign(t,a,b,y,w,h,r=0): p=wd(a,b);q=np.radians(ry+r);board(p[0],S.y+y,p[1],np.sin(q),np.cos(q),w,h,t)
        def solid(a,b,w,d,h,r=0): q=np.radians(r);w=max(w,.35);d=max(d,.35);S.solids.append([[round(float(v),2) for v in wd(a+u*w/2*np.cos(q)+v*d/2*np.sin(q),b-u*w/2*np.sin(q)+v*d/2*np.cos(q))] for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]);S.tops.append(h)
        def line(a,b,h,t=.3): m=((a[0]+b[0])/2,(a[1]+b[1])/2);solid(*m,np.hypot(b[0]-a[0],b[1]-a[1]),t,h,float(np.degrees(np.arctan2(-(b[1]-a[1]),b[0]-a[0]))))
        no=lambda *a,**k:None
        for lod in(0,1):
            b=B(lod);H=dict(sign=no if lod else sign,solid=no if lod else solid,line=no if lod else line,gy=gy)
            with b.at(0,0,0,ry): fn(b,np.random.default_rng(11),H)
            lods.append(b)
        return S
    return F
def shape(b,P,z,t,mat,col,back=True): # a flat outline, x right and y up, as a block from z to z+t
    P=np.array(P,float);q=np.roll(P,-1,0);P=P if np.sum(P[:,0]*q[:,1]-q[:,0]*P[:,1])>0 else P[::-1];q=np.roll(P,-1,0);n=len(P);T=ec.triangulate_float64(P,np.array([n],np.uint32)).reshape(-1,3);A=P[T];u=A[:,1]-A[:,0];v=A[:,2]-A[:,0];k=u[:,0]*v[:,1]-u[:,1]*v[:,0]<0;A[k]=A[k][:,::-1];f=lambda Q,zz:np.concatenate([Q,np.full(Q.shape[:-1]+(1,),zz)],-1)
    b.tri(f(A,z+t),mat,col);back and b.tri(f(A[:,::-1],z),mat,col);b.tri(np.concatenate([np.stack([f(P,z),f(q,z),f(q,z+t)],1),np.stack([f(P,z),f(q,z+t),f(P,z+t)],1)]),mat,tuple(np.array(col)*.9))
def seg(b,a,c,h,t,col,y=0,mat=PLASTER): # a straight wall between two points of the ground
    m=((a[0]+c[0])/2,(a[1]+c[1])/2);L=np.hypot(c[0]-a[0],c[1]-a[1])
    with b.at(m[0],y,m[1],float(np.degrees(np.arctan2(-(c[1]-a[1]),c[0]-a[0])))): b.box(L,h+.4,t,0,-.4,0,mat,col)
def blockwall(b,a,c,h,rng,col=BGR,t=.2,cap=None): # bare concrete blocks laid in courses, joints dark
    L=np.hypot(c[0]-a[0],c[1]-a[1]);m=((a[0]+c[0])/2,(a[1]+c[1])/2)
    with b.at(m[0],0,m[1],float(np.degrees(np.arctan2(-(c[1]-a[1]),c[0]-a[0])))):
        b.box(L,h+.4,t,0,-.4,0,CONC,tuple(np.array(col)*.62))
        if b.lod: b.box(L+.01,h,t+.02,0,0,0,CONC,col);return
        for j in range(int(h/.21)):
            x=-L/2-(.2 if j%2 else 0)
            while x<L/2-.05: u,v=max(x+.012,-L/2),min(x+.40,L/2);k=tuple(np.array(col)*rng.uniform(.82,1.14));b.box(v-u,.19,t+.03,(u+v)/2,j*.21+.01,0,CONC,k);x+=.412
        cap and b.box(L+.05,.08,t+.12,0,h,0,CONC,cap,bottom=True)
def stonewall(b,a,c,h,rng,t=.4,paint=.0): # rough stones in mortar; some of them painted
    L=np.hypot(c[0]-a[0],c[1]-a[1]);m=((a[0]+c[0])/2,(a[1]+c[1])/2)
    with b.at(m[0],0,m[1],float(np.degrees(np.arctan2(-(c[1]-a[1]),c[0]-a[0])))):
        b.box(L,h+.4,t,0,-.4,0,CONC,(.31,.27,.23))
        if b.lod: return
        y=.02
        while y<h-.12:
            hh=rng.uniform(.17,.34);x=-L/2+rng.uniform(0,.2)
            while x<L/2-.12:
                w=rng.uniform(.18,.52);n=int(rng.integers(5,8));q=np.sort(rng.uniform(0,6.28,n)+0)*.35+np.linspace(0,6.28,n,endpoint=False)*.65;P=np.c_[x+w/2+np.cos(q)*w*.52,y+hh/2+np.sin(q)*hh*.52];P[:,1]=P[:,1].clip(.0,h);P[:,0]=P[:,0].clip(-L/2,L/2);k=[(.42,.52,.18),(.62,.36,.08),(.46,.36,.42),(.55,.24,.12),(.40,.48,.50)][rng.integers(5)] if rng.random()<paint else tuple(np.array((.41,.33,.25))*rng.uniform(.7,1.3)*[1,rng.uniform(.92,1.05),rng.uniform(.85,1.1)])
                C=P.mean(0);Q=np.roll(P,-1,0);f=lambda A,zz:np.c_[A,np.full(len(A),zz)]
                for sg in(1,-1): T=np.stack([np.repeat([[*C,t/2+rng.uniform(.03,.06)]],n,0),f(P,t/2+.004),f(Q,t/2+.004)],1)*[1,1,sg];b.tri(T if sg>0 else T[:,::-1],CONC,k)
                x+=w+.03
            y+=hh+.02
        for i in range(int(L/.45)): b.box(rng.uniform(.3,.5),rng.uniform(.05,.14),t+.04,-L/2+.25+i*.45,h,0,CONC,tuple(np.array((.38,.33,.27))*rng.uniform(.8,1.2)))
def cane(b,a,c,h,rng,col=(.42,.31,.17)): # split bamboo fence on a rail
    L=np.hypot(c[0]-a[0],c[1]-a[1]);m=((a[0]+c[0])/2,(a[1]+c[1])/2)
    with b.at(m[0],0,m[1],float(np.degrees(np.arctan2(-(c[1]-a[1]),c[0]-a[0])))):
        n=int(L/.052) if not b.lod else 5;w=L/n;[b.box(w*.86,h+rng.uniform(-.05,.07),.03,-L/2+(i+.5)*w,.02,rng.uniform(-.012,.012),PLASTER,tuple(np.array(col)*rng.uniform(.65,1.35))) for i in range(n)];[b.bar((-L/2,y,s*.035),(L/2,y,s*.035),.045,PLASTER,tuple(np.array(col)*.8),4) for y in(.25,h-.2) for s in(-1,1)]
def sheets(b,x0,x1,z0,y0,z1,y1,col,rng,step=.82,jit=.03): # a roof of corrugated sheets, from the back (z0,y0) to the eave (z1,y1)
    n=max(1,int(round((x1-x0)/step)));w=(x1-x0)/n
    for i in range(n):
        k=np.array(col)*rng.uniform(.82,1.14);m=1 if b.lod else 8;U=x0+i*w+np.linspace(0,w+.03,m+1);e=np.array([.02*(j%2) for j in range(m+1)])+rng.uniform(-jit,jit);f=rng.uniform(-.06,.10);hi=np.c_[U,y0+e,np.full(m+1,z0)];lo=np.c_[U,y1+e,np.full(m+1,z1+f)];b.grid(np.stack([lo,hi]),STEEL,k);b.grid(np.stack([lo-[0,.02,0],hi-[0,.02,0]]),STEEL,tuple(k*.35),flip=True)
def rags(b,x0,x1,z0,y0,z1,y1,col,rng,sag=.12): # old tarpaulin over a roof, hanging down a little in front
    n,m=(3,2) if b.lod else (14,5);U,V=np.meshgrid(np.linspace(x0,x1,n),np.linspace(0,1,m),indexing='ij');P=np.stack([U,y0+(y1-y0)*V+rng.normal(0,.03,U.shape)-sag*np.sin(V*np.pi),z0+(z1-z0)*V],2);d=P[:,-1:]+np.stack([0*U[:,:1],-rng.uniform(.12,.38,(n,1)),0*U[:,:1]+.03],2);P=np.concatenate([P,d],1);b.grid(P,PLASTER,col,flip=True);b.grid(P,PLASTER,tuple(np.array(col)*.5))
def cloth(b,x0,x1,y0,y1,z,col,rng,amp=.05): # a cloth stretched between posts
    n,m=(3,2) if b.lod else (13,6);U,V=np.meshgrid(np.linspace(x0,x1,n),np.linspace(0,1,m),indexing='ij');P=np.stack([U,y0+(y1-y0)*V-.10*np.sin((U-x0)/(x1-x0)*np.pi)*V**3,z+amp*np.sin(U*2.1+V*2)+rng.normal(0,.012,U.shape)],2);b.grid(P,PLASTER,col,flip=True);b.grid(P,PLASTER,tuple(np.array(col)*.7))
def pylon(b,x,z,h,lean=0,arms=True): # square concrete electricity pole
    b.bar((x,-.3,z),(x+lean,h,z),.24,CONC,(.42,.40,.37),4)
    if arms: b.box(1.5,.1,.1,x+lean,h-.35,z,STEEL,(.2,.19,.18),bottom=True);[b.cyl(.05,.16,x+lean+u,h-.25,z,PLASTER,(.35,.12,.06),6) for u in(-.6,0,.6)]
def lantern(b,x,y,z,s=1): # black lantern on a scroll bracket, wall behind
    b.bar((x,y+.55*s,z-.42*s),(x,y+.62*s,z),.035,STEEL,BLK,4);b.bar((x,y+.15*s,z-.42*s),(x,y+.5*s,z-.1*s),.03,STEEL,BLK,4);b.lathe([(.05*s,y-.05*s),(.10*s,y),(.17*s,y+.34*s)],6,PLASTER,(.80,.62,.34),x,z,smooth=False);b.lathe([(.22*s,y+.33*s),(.13*s,y+.46*s),(.03*s,y+.56*s)],6,STEEL,BLK,x,z,smooth=False)
    b.lod or [b.bar((x+np.sin(a)*.115*s,y,z+np.cos(a)*.115*s),(x+np.sin(a)*.185*s,y+.34*s,z+np.cos(a)*.185*s),.02,STEEL,BLK,3) for a in np.arange(6)*np.pi/3]
def leafy(b,x,z,h,rng,y=0,r=1.0,col=(.05,.12,.02)): # a small free standing tree without lamps, wide
    tree(b,x,z,h,rng,False,y,r)
def gul(b,x,z,h,rng): # gulmohar: a flat, wide crown, feathery, in flower
    b.lathe([(.22,-.2),(.16,.4),(.13,h*.4)],8,PLASTER,(.22,.17,.12),x,z)
    for i in range(9 if not b.lod else 4): a=i*2.4;d=h*.52*np.sqrt((i+.5)/9);c=(x+np.sin(a)*d,h*(.86-.18*d/h)+rng.uniform(-.15,.15),z+np.cos(a)*d);b.bar((x,h*.38,z),c,.09,PLASTER,(.22,.17,.12),5);bloom(b,c[0],c[1]-.35,c[2],h*.24,h*.16,(.68,.10,.02),rng,130,(.07,.16,.03))
def sacks(b,x,z,rng,n=6):
    for i in range(0 if b.lod else n): b.box(rng.uniform(.2,.5),rng.uniform(.06,.16),rng.uniform(.2,.4),x+rng.uniform(-.9,.9),0,z+rng.uniform(-.4,.4),PLASTER,[(.6,.58,.5),(.3,.28,.24),(.36,.33,.28),(.5,.4,.3)][rng.integers(4)])
# ---------------------------------------------------------------- Stoa: a tall sand-coloured gate in the lane, a red scalloped wall beside it, palms over it; the white arcade stands in the garden behind
def stoa(b,rng,H):
    l=b.lod;D_=1.25;W_=6.6;IR=(.10,.085,.055);sg=H['sign']
    for z,r in((0,0),(-D_,180)): 
        with b.at(0,0,z,r): panel(b,W_,5.55,3.5,2.35,1.72,D_/2,PLASTER,BEI,0,0,0,back=None,kind='round',n=22)
    [b.quad(*(p if s>0 else p[::-1]),PLASTER,tuple(np.array(BEI)*.9)) for s in(-1,1) for p in(((s*W_/2,-.3,0),(s*W_/2,-.3,-D_),(s*W_/2,5.55,-D_),(s*W_/2,5.55,0)),)]
    a=np.linspace(np.pi,0,17);T=np.c_[np.cos(a)*1.75,2.35+np.sin(a)*1.72];O=np.c_[np.cos(a)*2.05,2.35+np.sin(a)*2.02] # moulding round the arch
    b.grid(np.stack([np.c_[T,np.full(17,.07)],np.c_[O,np.full(17,.07)]]),PLASTER,(.80,.69,.52));b.grid(np.stack([np.c_[O,np.full(17,.07)],np.c_[O,np.full(17,0)]]),PLASTER,(.6,.5,.36));b.grid(np.stack([np.c_[T,np.full(17,0)],np.c_[T,np.full(17,.07)]]),PLASTER,(.5,.41,.30));[b.box(.3,2.35,.09,s*1.9,0,.03,PLASTER,(.80,.69,.52)) for s in(-1,1)]
    P=[(-W_/2-.05,5.55),(W_/2+.05,5.55),(W_/2+.05,5.95),(1.9,6.18),(1.0,6.42),(0,6.5),(-1.0,6.42),(-1.9,6.18),(-W_/2-.05,5.95)];shape(b,P,-D_,D_,PLASTER,BEI);Q=np.array(P[2:]);[b.bar((*p,.04),(*q,.04),.14,PLASTER,(.80,.69,.52),4) for p,q in zip(Q[:-1],Q[1:])];b.box(W_+.2,.10,D_+.16,0,5.5,-D_/2,PLASTER,(.80,.69,.52),bottom=True);[b.box(.5,.55,D_+.12,s*(W_/2-.2),0,-D_/2,PLASTER,(.55,.45,.32)) for s in(-1,1)]
    sg('stoa',0,.10,4.92,2.9,1.05);[lantern(b,s*2.55,2.75,.45,1.15) for s in(-1,1)]
    zz=-D_+.35 # the iron leaves, one ajar, and the fan of rods above them
    b.bar((-1.75,2.4,zz),(1.75,2.4,zz),.07,STEEL,IR);[b.bar((0,2.42,zz),(np.cos(t)*1.68,2.40+np.sin(t)*1.66,zz),.03,STEEL,IR,3) for t in np.linspace(.16,np.pi-.16,5 if l else 15)];[b.bar((np.cos(p)*r_,2.4+np.sin(p)*r_,zz),(np.cos(q)*r_,2.4+np.sin(q)*r_,zz),.03,STEEL,IR,3) for r_ in((.62,) if l else (.45,.62,1.55)) for p,q in zip(np.linspace(0,np.pi,13)[:-1],np.linspace(0,np.pi,13)[1:])]
    for s,ang in((-1,0),(1,-68)):
        with b.at(s*1.72,0,zz,ang):
            u0,u1=(0,1.7) if s<0 else (-1.7,0);bars(b,u0,u1,0,.08,2.33,.115);[b.bar((u0,y,0),(u1,y,0),.045,STEEL,IR,4) for y in(.12,.75,1.6,2.3)];b.box(1.6,.62,.02,(u0+u1)/2,.12,0,STEEL,(.09,.07,.045),bottom=True)
            if not l: [b.bar(((u0+u1)/2+np.cos(t)*.32+d,1.17+np.sin(t)*.32,0),((u0+u1)/2+np.cos(t+.63)*.32+d,1.17+np.sin(t+.63)*.32,0),.03,STEEL,(.30,.22,.09),3) for d in(-.36,.36) for t in np.arange(10)*.63]
    slab(b,8.4,3.1,.09,.2,1.5,LST,.6) # pale stone before the gate, pots on both sides
    if not l: b.box(1.5,.14,.9,-3.4,.02,1.0,PLASTER,WOOD)
    for x,z,s in((-3.9,1.0,1.5),(-3.3,1.2,1.25),(-2.75,1.5,1.1),(3.1,.9,1.45),(2.7,1.5,1.15)): pot(b,x,z,rng,.10,s,(.42,.16,.08));bloom(b,x,.55*s,z,.55*s,1.25*s,None,rng,90,(.06,.10,.035))
    H['solid'](-2.6,-D_/2,1.6,D_+.3,6);H['solid'](2.6,-D_/2,1.6,D_+.3,6)
    # the red wall: rounded merlons shoulder to shoulder, a square hole in each, plaster coming off below
    x0,x1=W_/2,23.4;n=int(round((x1-x0)/1.95));w=(x1-x0)/n;b.box(x1-x0,1.25,.62,(x0+x1)/2,-.35,-.35,PLASTER,TERD);b.box(x1-x0,1.35,.46,(x0+x1)/2,.9,-.35,PLASTER,TER)
    for i in range(n):
        c=x0+(i+.5)*w;r=w/2-.07;t=np.linspace(0,np.pi,5 if l else 13);h=2.62+.03*(i%3);shape(b,[(c-r,2.2),(c+r,2.2)]+[(c+np.cos(k)*r,h+np.sin(k)*r*.86) for k in t],-.56,.42,PLASTER,tuple(np.array(TER)*rng.uniform(.93,1.08)))
        if not l: b.box(.24,.2,.02,c-.1,2.62,-.13,PLASTER,(.035,.02,.015),bottom=True);[b.box(rng.uniform(.25,.8),rng.uniform(.12,.4),.012,c+rng.uniform(-.7,.7),rng.uniform(.0,.7),-.035,PLASTER,[(.40,.34,.27),(.46,.40,.32),(.42,.17,.10)][k],bottom=True) for k in range(3)]
    b.box(x1-x0+4,.16,.35,(x0+x1)/2-1,-.02,1.15,CONC,(.42,.39,.35));b.box(x1-x0+4,.04,.6,(x0+x1)/2-1,-.02,.68,PLASTER,(.11,.10,.09));H['solid']((x0+x1)/2,-.35,x1-x0,.6,3.4)
    H['solid'](-3.6,-15,.3,29,2.4);b.box(.3,2.6,28,-3.6,-.2,-15.2,PLASTER,(.27,.10,.07));b.box(27,2.6,.3,10,-.2,-29.3,PLASTER,TER);b.box(.3,2.6,28.6,23.5,-.2,-15,PLASTER,TER);H['solid'](10,-29.3,27,.3,2.4);H['solid'](23.5,-15,.3,28.6,2.4)
    # garden: court, arcade with seven columns, bar behind it, pergola with basket lamps
    slab(b,26.2,16.5,.10,9.9,-9.8,LST,.9);AW=(.70,.68,.62);cx=9.6;F=-16.2;b.box(21,.35,9,cx,0,F-3.6,PLASTER,(.60,.55,.47));PX=[cx-9.3+i*3.1 for i in range(7)]
    for px in PX:
        b.box(.95,.7,.95,px,.35,F,PLASTER,AW);b.box(.55,2.1,.55,px,1.05,F,PLASTER,AW)
        for k,(e,y) in enumerate(((.75,3.10),(1.15,3.32),(1.65,3.54),(2.3,3.76))): b.box(e,.23,.55+.03*k,px,y,F,PLASTER,AW,bottom=True)
        lantern(b,px,2.35,F+.72,1.0)
    b.box(20.2,1.0,.8,cx,3.98,F,PLASTER,AW,bottom=True);b.box(20.7,.16,1.1,cx,4.98,F,PLASTER,AW,bottom=True);b.box(20.4,.12,.95,cx,4.86,F,PLASTER,(.60,.57,.50),bottom=True);b.box(20.2,.25,8.3,cx,4.35,F-4.2,PLASTER,(.36,.30,.24),bottom=True);sg('stoa ',cx-6.2,F+.43,4.46,2.6,.85)
    for i in range(7): panel(b,20.2/7,4.0,1.5,1.5,.75,.35,PLASTER,(.55,.42,.29),cx-10.1+(i+.5)*20.2/7,.35,F-7.6,back=None if 0 else PLASTER,bcol=(.62,.33,.10),kind='round',n=8)
    [b.box(.25,4,8,cx+s*10,.35,F-3.9,PLASTER,AW) for s in(-1,1)];H['solid'](cx,F-3.8,20.6,8.2,5)
    if not l: [bottles(b,cx-9.6+i*20.2/7,cx-8.4+i*20.2/7,1.5+k*.42,F-7.75,rng,.13) for i in range(7) for k in(0,1)];b.box(8,1.1,.7,cx+4,.35,F-6.4,PLASTER,(.20,.10,.05));[seats(b,cx-8+i*3.1,F-2.6,[(.06,.045,.035)],.35,.42,4,(.62,.60,.55)) for i in range(6)];[(b.bar((x,4.3,z),(x,3.35,z),.02,STEEL,BLK,3),b.lathe([(.05,3.35),(.24,3.2),(.28,3.0),(.17,2.85)],9,PLASTER,(.80,.36,.07),x,z)) for x in np.arange(cx-8.8,cx+9,1.75) for z in(F-1.5,F-4.2)]
    b.box(19,.5,1.7,cx,.1,F+2.0,PLASTER,(.62,.60,.54));b.box(18.7,.03,1.4,cx,.6,F+2.0,PLASTER,(.10,.07,.04));[b.lathe([(.05,.6),(.05,.95),(.36,1.05),(.48,1.4),(.36,1.75),(.02,1.9)],10,PLASTER,(.035,.085,.02),px,F+2.0) for px in PX[1:-1]]
    for px,pz,h in((cx-10.4,F+3,5.6),(cx-3.4,F+4.8,4.6),(cx+3.2,F+4.8,4.9),(20.2,F+3.4,6),(6.3,-3.4,5.4),(9.6,-2.9,6.2),(13.2,-3.6,5.2),(17,-2.8,6.4),(21,-3.2,5.6),(-1.8,-5.4,4.4)): palm(b,px,.05,pz,h,l,rng)
    [bloom(b,px,.1,-2.2-.3*(i%2),1.0,2.7+.5*(i%3),[None,(.60,.46,.03),BOUG][i%3],rng,130) for i,px in enumerate(np.arange(4.6,23,1.7))];leafy(b,2.2,-11,7.5,rng);leafy(b,21,-13,8,rng)
    if not l:
        [seats(b,x,z,[(.06,.045,.035)],.10,.42,4,(.60,.58,.53)) for x,z in((2.5,-7),(6.5,-8.2),(10.8,-7.4),(15,-8.4),(19,-7.3))];[b.bar((-3,3.0,-4.8),(-3,3.0,-4.8+.01),.01,STEEL,BLK)];[rope(b,(x,3.6,-3),(x+3,4.2,F),.5,.6) for x in(1,6,11,16)]
# ---------------------------------------------------------------- Highland, behind the water tower with its black boards; the sports cafe with the stick arch stands left of its drive
def highland(b,rng,H):
    l=b.lod;gy=H['gy'];sg=H['sign'];BR=[(.30,.125,.065),(.34,.15,.08),(.26,.10,.055)];BLU=(.27,.30,.34)
    def brick(x0,x1,h):
        b.box(x1-x0,h+.3,.24,(x0+x1)/2,-.3,-.12,PLASTER,(.27,.13,.08))
        if not l:
            for j in range(int(h/.115)):
                x=x0-(.17 if j%2 else 0)
                while x<x1-.03: u,v=max(x+.008,x0),min(x+.33,x1);v-u>.04 and b.box(v-u,.10,.02,(u+v)/2,j*.115+.01,.005,PLASTER,tuple(np.array(BR[int(rng.integers(3))])*rng.uniform(.8,1.2)));x+=.34
    b.box(8.9,2.2,.25,-15.0,-.3,-.1,PLASTER,(.45,.44,.42));l or [b.box(.09,.22,.06,x,.9,.05,PLASTER,(.10,.10,.10)) for x in(-18,-15,-12.2)] # grey plastered wall with its stains
    l or [b.box(rng.uniform(.5,1.6),rng.uniform(.1,.35),.012,rng.uniform(-19,-11),rng.uniform(0,.5),.03,PLASTER,(.38,.35,.31),bottom=True) for _ in range(9)]
    brick(-10.5,-8.2,2.35);b.box(1.6,2.5,.3,-7.4,-.3,-.1,PLASTER,BLU);b.box(3.1,1.0,.2,-5.6,-.3,0,PLASTER,(.55,.54,.50));b.box(.7,2.5,.3,-3.65,-.3,-.1,PLASTER,BLU);brick(-3.3,-.75,2.4);[b.box(.05,2.2,.05,x,0,.07,STEEL,(.35,.38,.42)) for x in(-8.1,-6.7,-4,-3.35)]
    b.box(3.05,4.15,.14,-5.6,.35,.18,PLASTER,(.018,.02,.026),bottom=True);sg('ARROW',-5.25,.27,3.95,1.9,.55);sg('Sports Café & Club',-5.25,.27,3.52,1.95,.30);shape(b,[(-6.95,3.45),(-6.6,3.62),(-6.6,4.1),(-6.72,4.0),(-6.95,3.75)],.25,.02,PLASTER,(.62,.40,.04));sg('ARROW ',-2.0,.05,1.75,1.7,.45)
    if not l: # three posters: a console, a billiard table, an air hockey table, in plain shapes
        for i,(c0,c1) in enumerate((((.035,.05,.055),(.05,.28,.24)),((.30,.05,.03),(.10,.13,.12)),((.12,.04,.30),(.05,.12,.42)))):
            x=-6.62+i*1.02;b.box(.98,2.35,.02,x,.62,.26,PLASTER,c0,bottom=True)
            for k in range(26): b.box(rng.uniform(.05,.35),rng.uniform(.04,.22),.008,x+rng.uniform(-.33,.33),rng.uniform(1.05,2.5),.275+k*.0004,PLASTER,[c1,(.5,.1,.06),(.55,.5,.42),(.1,.35,.4),(.5,.35,.05)][rng.integers(5)],bottom=True)
            b.box(.8,.24,.01,x,.78,.29,PLASTER,(.05,.32,.20),bottom=True)
    H['solid'](-9.9,-.1,18.5,.4,2.4)
    b.box(5,3.0,8,-17.3,0,-5.6,PLASTER,(.34,.36,.38));b.box(5.3,.15,8.3,-17.3,3.0,-5.6,PLASTER,(.26,.28,.30),bottom=True);tank(b,-16.4,3.1,-7.5,.9,(.03,.12,.35));sheets(b,-14.7,-8.3,-9,3.7,-.9,2.85,(.18,.20,.20),rng);cloth(b,-14.6,-8.4,1.9,2.9,-1.0,(.02,.10,.06),rng);[b.cyl(.05,3.0,x,0,-1.0,STEEL,(.22,.25,.3),6) for x in(-14.6,-11.5,-8.4)];H['solid'](-13.5,-5.2,13,8.4,3) # the shed with the pool tables
    b.box(8,.18,5,-3.6,2.3,-6,PLASTER,(.2,.2,.2),bottom=True);[b.bar((x,2.5,-3.5),(x,3.4,-3.5),.04,STEEL,BLK,3) for x in np.arange(-7.6,.5,.4 if not l else 2)];b.bar((-7.6,3.4,-3.5),(.4,3.4,-3.5),.05,STEEL,BLK);[bloom(b,x,2.3,-3.8,.4,.7,None,rng,40) for x in(-6.5,-4.2,-1.8)]
    # sunburst arch of sticks
    c=np.array([1.25,1.95]);R0,R1=1.5,2.0;b.lod or None;n=20 if l else 64
    for i in range(n): t=np.radians(-62)+i/(n-1)*np.radians(304);r2=R1+rng.uniform(-.12,.30);b.bar((c[0]+np.cos(t)*R0*.98,max(.0,c[1]+np.sin(t)*R0),.05),(c[0]+np.cos(t)*r2,max(.0,c[1]+np.sin(t)*r2),.05+rng.uniform(-.04,.04)),.075,PLASTER,tuple(np.array((.50,.34,.15))*rng.uniform(.75,1.25)),4)
    t=np.radians(np.linspace(-60,240,25));[b.bar((c[0]+np.cos(p)*r_,max(0,c[1]+np.sin(p)*r_),.05),(c[0]+np.cos(q)*r_,max(0,c[1]+np.sin(q)*r_),.05),.07,PLASTER,(.34,.22,.10),4) for r_ in(R0,1.78) for p,q in zip(t[:-1],t[1:])]
    b.box(.5,2.0,.3,-.55,-.1,-.4,PLASTER,(.55,.53,.49));H['solid'](-.5,-.1,.6,.5,2);H['solid'](2.95,.1,.4,.4,2)
    slab(b,4.4,7.5,.05,1.3,-4.0,[(.33,.32,.30),(.38,.37,.35)],.6);l or slab(b,11,2.6,.05,-3.2,1.8,[(.36,.33,.29),(.31,.27,.24)],.5)
    with b.at(2.75,0,-.35,62): bars(b,-1.5,0,0,.1,2.1,.13);l or [b.bar((-1.5+k*.3,.1,0),(-1.2+k*.3,.9+.4*(k%2),0),.03,STEEL,BLK,3) for k in range(5)]
    [pot(b,x,z,rng,.05,1.3,(.45,.13,.07)) for x,z in((-.2,-2),(-.2,-3.4),(.1,-5),(2.9,-3.5),(2.9,-5.2))]
    for i in range(12 if l else 42): x=3.15+i*(4.0/(12 if l else 42));k=(x-3.15)/4;b.cyl(.052 if not l else .16,2.35+rng.uniform(-.25,.5),x,-.1,.25-.5*k*k+rng.uniform(-.02,.02),PLASTER,tuple(np.array(LOG)*rng.uniform(.7,1.4)),6) # posts of peeled wood
    b.box(1.0,1.7,.05,4.35,.75,.42,PLASTER,(.02,.02,.022),bottom=True);H['solid'](5.1,.05,4.1,.5,2.4)
    [sg(t_,4.35,.46,2.27-i*.215,.62 if t_!='TALK' else .5,.17) for i,t_ in enumerate(('SMILE','EAT','LAUGH','TALK','PRAY','SHOUT'))]
    b.cyl(.2,1.0,7.6,0,.6,PLASTER,(.16,.12,.08),8);pylon(b,5.6,-1.9,7.2,-.9)
    # water tower with sun panels: this is what one sees of Highland from the road
    tx,tz=9.2,2.4;ST=(.42,.42,.40)
    for sx in(-.85,.85):
        for sz in(-.8,.8): b.box(.10,3.2,.10,tx+sx,-.1,tz+sz,STEEL,ST)
    for y in(1.1,2.4): [b.bar((tx-.85,y,tz+s*.8),(tx+.85,y+.0,tz+s*.8),.06,STEEL,ST) for s in(-1,1)];[b.bar((tx+s*.85,y,tz-.8),(tx+s*.85,y,tz+.8),.06,STEEL,ST) for s in(-1,1)]
    [b.bar((tx-.85,1.1,tz+s*.8),(tx+.85,2.9,tz+s*.8),.05,STEEL,ST) for s in(-1,1)];[b.bar((tx+.85,1.1,tz+s*.8),(tx-.85,2.9,tz+s*.8),.05,STEEL,ST) for s in(-1,1)];b.box(2.1,.1,2.0,tx,3.05,tz,STEEL,(.34,.33,.31),bottom=True);tank(b,tx,2.85,tz,1.45,(.022,.024,.024))
    [b.bar((tx+sx*.85,3.1,tz+sz*.8),(tx+sx*.85,5.0+.5*sx,tz+sz*.8),.07,STEEL,ST) for sx in(-1,1) for sz in(-1,1)]
    for i in range(3): # three rows of cells on a tilted frame
        for j in range(2): u=-2.2+i*1.48;v=-1.75+j*1.76;y=lambda a:5.0+(a)*.33;two(b,(tx+u,y(u),tz+v+1.7),(tx+u+1.42,y(u+1.42),tz+v+1.7),(tx+u+1.42,y(u+1.42),tz+v),(tx+u,y(u),tz+v),GLASS,(.02,.035,.085),(.50,.48,.44))
    [b.bar((tx-2.2,4.22,tz+v),(tx+2.2,5.68,tz+v),.06,STEEL,(.6,.6,.58)) for v in(-1.2,1.2)]
    KB=(.022,.024,.024)
    with b.at(tx-.95,0,tz+1.0,-52): b.box(1.9,1.35,.07,0,1.62,0,PLASTER,KB,bottom=True);b.box(1.2,1.0,.07,0,3.05,0,PLASTER,KB,bottom=True)
    q=np.radians(-52);ox,oz=tx-.95+np.sin(q)*.06,tz+1.0+np.cos(q)*.06;sg('HIGHLAND',ox,oz,3.58,1.1,.42,-52);sg('HIGHLAND ',ox,oz,2.72,1.65,.34,-52);sg('CLUB KITCHEN',ox,oz,2.36,1.7,.32,-52);sg('CAFE',ox,oz,2.02,1.0,.3,-52)
    H['solid'](tx,tz,2,1.9,4.5);b.lathe([(.55,0),(.6,.6),(.5,.6),(.48,.2)],12,CONC,(.40,.38,.35),tx+.6,tz+1.9);b.disc(.5,tx+.6,.5,tz+1.9,WATER,(.03,.06,.05),10)
    RG_=(.27,.085,.05) # red iron gates standing open on both sides of the sand drive
    for gx,ang in((7.4,-70),(11.0,58),(16.3,75)):
        with b.at(gx,0,.7 if gx<16 else -.2,ang): [b.bar((x,.15,0),(x,1.35,0),.035,STEEL,RG_,3) for x in np.arange(0,2.5,.16 if not l else .8)];[b.bar((0,y,0),(2.45,y,0),.06,STEEL,RG_) for y in(.15,.75,1.35)];b.box(.12,1.6,.12,0,0,0,STEEL,RG_)
    blockwall(b,(16.6,-.2),(28.4,1.2),1.35,rng);H['line']((16.6,-.2),(28.4,1.2),1.4);seg(b,(3.5,-7),(9.5,-9.5),1.7,.2,(.56,.54,.50));H['line']((3.5,-7),(9.5,-9.5),1.7)
    # inside: lawn, cone of lamps, white chairs, tents, the white house with its long porch
    fx=lambda x,z:gy(x,z)
    HX=9.0;F=-27;y0=.35;b.box(25,y0+.3,11.5,HX,-.3,F-2.6,PLASTER,(.42,.38,.33));l or slab(b,25,3.0,y0+.02,HX,F+1.6,[(.40,.20,.12),(.56,.50,.42),(.20,.24,.26)],.42);b.box(24,3.3,7.2,HX,y0,F-4.2,PLASTER,WPL);b.box(25.4,.28,11.4,HX,y0+3.15,F-2.2,PLASTER,(.62,.60,.55),bottom=True);b.box(25.4,.5,.16,HX,y0+3.43,F+3.5,PLASTER,WPL)
    for i in range(8): x=HX-11.9+i*3.4;b.box(.34,3.0,.34,x,y0,F+3.0,PLASTER,WPL);b.box(.5,.16,.5,x,y0+2.95,F+3.0,PLASTER,WPL,bottom=True)
    for i in range(7):
        x=HX-10.2+i*3.4;d=i in(2,5);glazing(b,x-1.15,x+1.15,y0+(.02 if d else .75),y0+2.55,F-.56,2,(.72,.71,.68),mid=y0+2.05);l or poster(b,x+(.62 if d else -.6),.8,y0+.95,y0+1.9,F-.45,'text',rng,(.05,.26,.12));pot(b,x+1.7,F+2.2,rng,y0+.02,1.1,[(.5,.17,.09),WH][i%2])
    sg('HIGHLAND',HX,F+3.62,y0+3.68,4.2,.46);H['solid'](HX,F-2.8,25,11.5,3.8);l or [rope(b,(HX-12+i*6,y0+2.9,F+3.2),(HX-6+i*6,y0+2.9,F+3.2),.3,.4) for i in range(4)]
    cy=-14.5;b.box(24,.05,17.5,HX+2.2,.0,-15.2,PLASTER,(.10,.17,.045)) # lawn
    for i in range(10 if l else 26): t=i/(10 if l else 26)*6.283;rope(b,(4+np.cos(t)*2.1,.2,cy+np.sin(t)*2.1),(4,5.6,cy),.02,.28,[(.85,.12,.45),(.45,.12,.75)][i%2],.05)
    b.cyl(.05,5.7,4,0,cy,STEEL,(.5,.5,.5),6);b.bar((4,5.6,cy),(4,5.9,cy),.1,PLASTER,(.8,.8,.8));l or [b.bar((4+np.cos(t)*2.15,.2,cy+np.sin(t)*2.15),(4+np.cos(t+.35)*2.15,.2,cy+np.sin(t+.35)*2.15),.05,PLASTER,WH,3) for t in np.arange(18)*.35]
    for x,z in((9,-11),(12.6,-13.5),(9.4,-17),(13.8,-18.5),(18,-12),(19.4,-17)): seats(b,x,z,[WH],.05,None,4,WH)
    for x,z in((18.6,-21.2),(-1.5,-19)): # tents with a scalloped valance
        [b.cyl(.04,2.5,x+sx*1.7,0,z+sz*1.7,STEEL,(.5,.5,.5),5) for sx in(-1,1) for sz in(-1,1)];A=(x,3.7,z);Q=[(x-1.8,2.5,z-1.8),(x+1.8,2.5,z-1.8),(x+1.8,2.5,z+1.8),(x-1.8,2.5,z+1.8)]
        for i in range(4): p,q=Q[i],Q[(i+1)%4];b.tri([[p,A,q],[p,q,A]],PLASTER,(.62,.56,.44));b.quad((*q[:1],q[1]-.28,q[2]),(p[0],p[1]-.28,p[2]),p,q,PLASTER,(.40,.10,.06));b.quad((p[0],p[1]-.28,p[2]),(*q[:1],q[1]-.28,q[2]),q,p,PLASTER,(.40,.10,.06))
    corr(b,21.6,24.2,0,2.3,-9.0,(.66,.67,.65));b.box(2.6,2.3,2,22.9,0,-10.05,STEEL,(.6,.6,.58));awning(b,21.4,24.4,1.95,-8.1,2.35,-9.0,[(.04,.30,.13),WH]);H['solid'](22.9,-10,2.8,2.2,2.3)
    [leafy(b,x,z,h,rng,0,1.1) for x,z,h in((-5,-14,6.4),(-9,-20,7),(23.5,-22,6.6),(1,-22,5.8),(27,-14,6.2))];[palm(b,x,0,z,h,l,rng) for x,z,h in((-6.4,-8,3.6),(-2.6,-9.5,4.0),(5.9,-6.2,3.2),(7.4,-11.6,3.4))]
    if not l:
        [rope(b,(-5,4.2,-14),(4,4.6,-14.5),.7,.5),rope(b,(4,4.6,-14.5),(18.6,3.6,-21),.8,.5),rope(b,(4,4.6,-14.5),(22.9,2.6,-10),.9,.5)];sacks(b,-13.5,2.6,rng,9)
# ---------------------------------------------------------------- the liquor shop under its teal board, and Mystery Machine 0.2 with black shutters beside it
def row(b,rng,H):
    l=b.lod;sg=H['sign'];K_=(.022,.022,.024);x0,xm,x1=-8.8,2.1,8.8;y0=.5;PL=(.40,.36,.31)
    b.box(x1-x0+.4,y0+.4,7.4,(x0+x1)/2,-.4,-1.4,CONC,PL);b.box(x1-x0-5,.26,.5,(x0+x1)/2+1,0,2.5,CONC,(.36,.32,.28));b.box(1.8,.62,1.6,x0-.7,0,.4,CONC,(.44,.40,.35));H['solid']((x0+x1)/2,-2,x1-x0+.3,6.6,4)
    # left: two wide black shutters, the name painted large on each, name boards hung from the eave
    b.box(xm-x0,2.95,4.6,(x0+xm)/2,y0,-2.4,PLASTER,(.12,.115,.11));m=(x0+xm)/2
    for i,(a,c) in enumerate(((x0+.5,m-.12),(m+.12,xm-.7))): shut(b,(a+c)/2,y0+.05,c-a,2.35,.0,K_);b.box(.22,2.6,.2,c+.12,y0,.02,PLASTER,(.07,.07,.07));sg(('MYSTERY','MACHINE')[i],(a+c)/2+(.5 if i==0 else -.5),.10,y0+1.72,2.5,.62);sg('CAFE & LOUNGE' if i else 'MM',(a+c)/2+(.7 if i==0 else -.5),.10,y0+1.28,1.5 if i else .7,.22)
    b.box(.55,2.4,.06,xm-.32,y0,.06,PLASTER,(.62,.60,.55));l or poster(b,xm-.32,.5,y0+.2,y0+2.2,.09,'text',rng,(.60,.58,.53))
    sheets(b,x0-.35,xm+.3,-4.9,4.0,2.55,3.62,TIN2,rng);b.box(xm-x0+.6,.05,.08,(x0+xm)/2,3.52,2.5,STEEL,(.10,.10,.10))
    for i in range(2): w=(xm-x0+.4)/2;c=x0-.2+w*(i+.5);b.box(w-.06,.62,.07,c,2.98,2.52,PLASTER,(.03,.028,.028),bottom=True);sg('MYSTERY MACHINE 0.2',c,2.57,3.29,w-.35,.5)
    for x in(x0,m,xm): b.box(.08,3.5-0,.08,x,0,2.45,STEEL,K_)
    b.box(.9,1.5,.08,x0-.1,y0+.1,.9,PLASTER,(.30,.16,.10));b.box(.6,.5,.1,x0-.1,y0+.6,.9,PLASTER,(.05,.16,.34))
    # right: open counter of the shop
    with b.at(0,y0,0): interior(b,xm+.35,x1-.2,2.6,2.6,(.44,.42,.38),rng,0)
    b.box(x1-xm,.5,4.6,(xm+x1)/2,y0+2.6,-2.4,PLASTER,(.36,.33,.30));b.box(x1-xm-.4,1.0,.45,(xm+x1)/2+.2,y0,-.1,PLASTER,(.30,.05,.03));b.box(x1-xm-.3,.06,.6,(xm+x1)/2+.2,y0+1.0,-.05,PLASTER,(.35,.32,.28));b.box(x1-xm-.4,.42,.07,(xm+x1)/2+.2,y0+2.12,.06,PLASTER,(.52,.045,.03),bottom=True);sg('देशी व अंग्रेजी शराब की दुकान',(xm+x1)/2+.2,.11,y0+2.33,x1-xm-.8,.34)
    if not l:
        [b.bar((x,y0+1.05,.12),(x,y0+2.1,.12),.022,STEEL,(.08,.08,.08),3) for x in np.arange(xm+.6,x1-1.9,.14)];[bottles(b,xm+.7,x1-.5,y0+y,-1.9,rng,.115) for y in(.9,1.25,1.6,1.95)];[b.box(x1-xm-.9,.03,.26,(xm+x1)/2,y0+y-.03,-1.9,PLASTER,WOOD,bottom=True) for y in(.9,1.25,1.6,1.95)]
        [b.lathe([(.01,y0+2.14-.13*k),(.05,y0+2.09-.13*k),(.01,y0+2.03-.13*k)],6,PLASTER,(.80,.28,.02),x,.25) for x in np.arange(xm+.8,x1-1,.42) for k in range(1+int(x*3)%4)];packets(b,xm+.5,y0+1.2,y0+2.1,.2,rng);[crate(b,x1-.9,y0+.26*k,.5,c,a) for k,c,a in((0,RD,3),(1,YL,-4),(2,RD,2))]
        [b.box(.75,2.2,.05,x,y0,.2,PLASTER,(.52,.05,.03)) for x in(xm+.35,)];poster(b,xm+.35,.7,y0+.2,y0+2.1,.24,'text',rng,(.50,.06,.035));poster(b,x1-1.3,1.6,y0+.05,y0+.95,.18,'food',rng,(.35,.12,.05))
    sheets(b,xm+.1,x1+.7,-4.9,4.15,3.0,3.35,(.30,.15,.09),rng);[b.box(.09,3.3,.09,x,0,2.8,STEEL,(.24,.05,.035)) for x in(xm+.3,x1+.4)]
    b.box(x1-xm+1.3,1.0,.10,(xm+x1)/2+.35,3.55,1.9,PLASTER,TEAL,bottom=True);b.box(.10,1.0,5.2,x1+.95,3.55,-.7,PLASTER,TEAL,bottom=True);b.box(.10,1.0,3.4,xm-.25,3.55,.2,PLASTER,TEAL,bottom=True);b.box(x1-xm+1.4,.05,.14,(xm+x1)/2+.35,4.55,1.9,STEEL,(.3,.3,.3));sg('ALL SEASONS',(xm+x1)/2+.35,1.97,4.05,3.4,.62);sg('ALL SEASONS',xm-.32,.2,4.05,2.6,.5,-90);sg('ALL SEASONS',x1+1.02,-.6,4.05,3,.55,90)
    # the double sided board out at the front corner: orange towards the village, red towards the campus
    b.box(.09,1.35,1.15,3.6,2.35,3.1,PLASTER,(.55,.10,.03),bottom=True);b.bar((3.6,3.65,2.4),(3.6,3.7,3.7),.05,STEEL,(.15,.15,.15));sg('शराब',3.54,3.1,3.33,1.05,.55,-90);sg('ठेका',3.54,3.1,2.72,1.05,.55,-90);sg('WINE',3.66,3.1,3.33,1.05,.55,90);sg('SHOP',3.66,3.1,2.72,1.05,.55,90)
    # side: pale block wall, green cloth, the grey hut with the blue tank, broken bricks
    blockwall(b,(x1+.02,-4.7),(x1+.02,.05),3.05,rng,(.56,.50,.42));l or ac(b,x1+.6,2.3,-2.2)
    [cloth(b,a,c,.15,1.95,1.6,(.025,.17,.07),rng) for a,c in((x1+.5,x1+1.7),(x1+1.8,x1+4.2))];[b.cyl(.035,2.05,x,0,1.6,STEEL,(.2,.2,.2),5) for x in(x1+.45,x1+1.75,x1+4.25)];H['solid'](x1+2.3,1.6,4,.2,2);H['solid'](x1+5.2,.2,1.9,2.6,2.8)
    b.box(1.8,2.55,2.4,x1+5.2,-.1,.2,PLASTER,(.36,.31,.26));b.box(2.0,.12,2.6,x1+5.2,2.45,.2,PLASTER,(.40,.36,.31),bottom=True);tank(b,x1+5.2,2.4,.0,.95,(.02,.09,.36));l or b.box(.5,.4,.02,x1+5.2,1.6,1.41,PLASTER,(.05,.05,.05),bottom=True)
    for x,z,a,c in((3.0,4.2,150,(.03,.03,.03)),(6.9,4.4,112,(.05,.05,.06)),(8.1,4.6,100,(.30,.03,.02)),(-.4,4.0,165,(.04,.05,.09))): bike(b,x,z,a,c,H['gy'](x,z))
    pylon(b,x0-1.6,3.2,7.4,-.1);H['solid'](x0-1.6,3.2,.4,.4,3);l or [b.box(.45,.75,.12,x0-1.6,y,3.35,PLASTER,c,bottom=True) for y,c in((2.6,(.5,.12,.05)),(3.4,(.52,.42,.10)))];sacks(b,6,3.6,rng,8);sacks(b,11.4,3.2,rng,10);tank(b,-4,3.7,-3.6,.9)
def towers(lods): # the big hostel going up behind the side lane: bare floors, brown cane scaffold, a red crane
    P=np.array([(222.5,1058),(249.5,1081),(231,1101),(217.5,1093)]);c=P.mean(0);S=Site('Construction',c[0],c[1],None,2200,420);R=P-c;S.solid(shapely.Polygon([tuple(p) for p in P]).buffer(1.2),24)
    for lod in(0,1):
        b=B(lod);rng=np.random.default_rng(3);nf=7;fh=3.2;CO=(.36,.31,.26);CN=(.42,.29,.16);G=shapely.Polygon(R);ins=np.array(G.buffer(-.5).exterior.coords)
        for f in range(nf+1): b.prism(R,f*fh-.0,f*fh+.32,CONC,CO);f<nf and b.prism(np.array(G.buffer(-4.2).exterior.coords),f*fh+.3,(f+1)*fh,CONC,(.10,.09,.08),top=False)
        for f in range(nf): b.prism(R,f*fh-.02,f*fh,CONC,(.14,.12,.10),wall=False)
        for i in range(4):
            a,e=R[i],R[(i+1)%4];L=np.hypot(*(e-a));u=(e-a)/L;n=np.array([u[1],-u[0]]);n=n if n@(a+e)>0 else -n;m=int(L/4.4)
            for j in range(m+1): p=a+u*(.4+j*(L-.8)/m)-n*.4;b.box(.45,nf*fh+(1.4 if j%2 else .6),.45,p[0],0,p[1],CONC,CO)
            if i in(0,3) or not lod: # half-built block walls in some bays
                for f in range(nf):
                    for j in range(m):
                        if rng.random()<.45: p=a+u*(.4+(j+.5)*(L-.8)/m)-n*.5;h=rng.uniform(.8,2.8);w=(L-.8)/m-.5;t=float(np.degrees(np.arctan2(-u[1],u[0])));b.at(p[0],0,p[1],t).__enter__();b.box(w,h,.2,0,f*fh+.3,0,CONC,(.33,.17,.10) if rng.random()<.5 else (.38,.35,.31));b.M=np.eye(4)
            if not lod: # scaffold
                for d in(.7,1.5):
                    for q in np.arange(0,L,1.75): p=a+u*q+n*d;b.bar((p[0],0,p[1]),(p[0]+rng.uniform(-.1,.1),nf*fh+rng.uniform(.4,2.2),p[1]),.10,PLASTER,tuple(np.array(CN)*rng.uniform(.7,1.2)),3)
                    for y in np.arange(1.6,nf*fh+.5,1.6): p,q=a+n*d,e+n*d;b.bar((p[0],y,p[1]),(q[0],y+rng.uniform(-.15,.15),q[1]),.09,PLASTER,tuple(np.array(CN)*rng.uniform(.7,1.2)),3)
                for y in np.arange(1.6,nf*fh,3.2): [b.bar((*(a+u*q+n*1.5)[[0]],y,(a+u*q+n*1.5)[1]),((a+u*(q+3.5)+n*1.5)[0],y+3.2,(a+u*(q+3.5)+n*1.5)[1]),.07,PLASTER,CN,3) for q in np.arange(0,L-4,7)]
        q=R[1]*.55;OR=(.52,.10,.04) # crane
        for sx in(-.6,.6):
            for sz in(-.6,.6): b.box(.14,31,.14,q[0]+sx,0,q[1]+sz,STEEL,OR)
        for y in np.arange(0,31,1.2 if not lod else 6): [b.bar((q[0]-.6,y,q[1]+s*.6),(q[0]+.6,y+1.2,q[1]+s*.6),.07,STEEL,OR,3) for s in(-1,1)];[b.bar((q[0]+s*.6,y,q[1]-.6),(q[0]+s*.6,y+1.2,q[1]+.6),.07,STEEL,OR,3) for s in(-1,1)]
        d=np.array([.35,-.94]);[b.bar((q[0]-d[0]*8,31+o,q[1]-d[1]*8),(q[0]+d[0]*24,31+o,q[1]+d[1]*24),.16,STEEL,OR) for o in(0,1.2)];[b.bar((q[0]+d[0]*k,31,q[1]+d[1]*k),(q[0]+d[0]*(k+1.2),32.2,q[1]+d[1]*(k+1.2)),.07,STEEL,OR,3) for k in np.arange(-8,23,1.2 if not lod else 5)];b.box(1.8,1.6,1.8,q[0]-d[0]*7,29.6,q[1]-d[1]*7,CONC,(.4,.4,.38),bottom=True);b.bar((q[0],35,q[1]),(q[0]+d[0]*20,32.2,q[1]+d[1]*20),.06,STEEL,(.2,.2,.2),3);b.box(.5,4,.5,q[0],31,q[1],STEEL,OR);lods.append(b)
    return S
# ---------------------------------------------------------------- D-Town: the white wall with its black and yellow boards, the red shutters, the cane fence and the wall of painted stones
def dtown(b,rng,H):
    l=b.lod;sg=H['sign'];K_=(.02,.02,.022);Y=(.72,.46,.02);CP=(.34,.08,.05)
    # shutters under a dark sheet
    y0=.42;b.box(15.4,y0+.4,8,0,-.4,-1.6,CONC,(.42,.38,.33));b.box(14.6,3.15,5.4,0,y0,-2.75,PLASTER,(.56,.47,.36))
    for i in range(4): x=-5.4+i*3.6;shut(b,x,y0+.05,3.0,2.7,.0,SHR if i<2 else (.22,.03,.02))
    sheets(b,-7.6,7.7,-5.4,3.95,2.7,3.5,(.13,.12,.11),rng);[b.box(.08,3.45,.08,x,0,2.6,STEEL,K_) for x in(-7.4,0,7.4)]
    b.box(7.4,.62,.07,3.7,2.92,.55,PLASTER,(.05,.022,.016),bottom=True);sg('RESTAURANT',2.0,.60,3.23,2.6,.42);l or [b.lathe([(.001,3.24),(.2,3.24)],10,PLASTER,(.5,.2,.05),0,0) for _ in ()];l or [shape(b,[(x+np.cos(t)*.24,3.23+np.sin(t)*.24) for t in np.arange(12)*.5236],.60,.02,PLASTER,c) for x,c in((4.2,(.55,.30,.08)),(5.1,(.48,.08,.04)),(6.0,(.56,.40,.14)),(6.8,(.20,.28,.06)))]
    [poster(b,x,.6,y0+.2,y0+2.7,.12,'food',rng,(.16,.025,.018)) for x in(.1,3.6,7.1)];cloth(b,6.6,7.5,1.9,3.1,2.7,(.50,.03,.03),rng);H['solid'](0,-2.6,14.8,5.8,4)
    # the white wall: tiled coping, black boards beside the door
    def white(x0,x1,h,z,d=.25): b.box(x1-x0,h+.3,d,(x0+x1)/2,-.3,z,PLASTER,WPL);b.box(x1-x0+.1,.10,d+.34,(x0+x1)/2,h,z,PLASTER,CP,bottom=True);b.box(x1-x0,.16,.05,(x0+x1)/2,h-.42,z+d/2+.01,PLASTER,CP,bottom=True);l or [b.cyl(.07,.36,x,h+.05,z-.18,PLASTER,CP,6) for x in ()]
    white(-20.6,-14.1,2.75,.4);white(-12.7,-7.7,2.75,.4);b.box(5.4,4.1,6,-10.4,-.2,-3.2,PLASTER,(.62,.60,.56));b.box(5.7,.18,6.3,-10.4,3.9,-3.2,PLASTER,CP,bottom=True);tank(b,-9.2,4.0,-4);b.box(1.5,.5,.3,-13.4,2.3,.4,PLASTER,WPL,bottom=True);b.box(1.4,2.35,.06,-13.4,0,.3,PLASTER,(.03,.03,.03))
    b.box(5.4,2.15,.08,-17.3,.22,.58,PLASTER,K_,bottom=True)
    n=14 if l else 40;[b.bar((-18.6+np.cos(p)*.93,1.33+np.sin(p)*.93,.64),(-18.6+np.cos(p+6.2832/n)*.93,1.33+np.sin(p+6.2832/n)*.93,.64),.07,PLASTER,Y,4) for p in np.arange(n)*6.2832/n if not .0<p<.5];letterD(b,-19.05,.72,.63,1.2,.06,Y);sg('-town',-16.25,.64,1.5,2.1,.95);sg('restaurant & lounge',-16.6,.64,.66,3.4,.40)
    for x in(-14.35,-12.4): b.box(.62,2.1,.06,x,.25,.60,PLASTER,K_,bottom=True);sg('D-town',x,.65,1.75,.55,.24);l or poster(b,x,.5,.35,1.4,.62,'food',rng,(.03,.03,.03))
    H['solid'](-14.1,.3,13.2,.5,2.8);[pot(b,x,1.0,rng,0,1.2,K_) for x in(-13.95,-12.0)];l or [rope(b,(-20.4+i*4.2,2.9,.6),(-16.2+i*4.2,2.9,.6),.22,.3) for i in range(3)]
    blockwall(b,(-27.4,1.2),(-21,.6),1.9,rng);H['line']((-27.4,1.2),(-20.8,.6),1.9);net(b,-26.5,-22,-3.5,1.0,3.0,2.4,3.1,2.5,(.02,.16,.08),rng)
    # poles by the road, the trunk wound with little lamps
    b.bar((-5.4,-.2,9.6),(-4.4,7.2,9.4),.10,STEEL,(.20,.075,.045),8);b.lathe([(.30,-.2),(.24,.6),(.20,2.4),(.17,4.2),(.12,5.6)],10,PLASTER,(.21,.155,.105),-2.9,9.3)
    for h,a,d in((5.0,.9,2.6),(5.4,-1.2,1.8),(5.6,2.6,1.4)): b.bar((-2.9,h-.6,9.3),(-2.9+np.sin(a)*d,h+.9,9.3+np.cos(a)*d*.6),.11,PLASTER,(.20,.15,.10),5)
    if not l: q=np.linspace(0,1,130);a=q*70;beads(b,np.stack([-2.9+np.sin(a)*(.275-.085*q),.3+q*3.6,9.3+np.cos(a)*(.275-.085*q)],1),.03);[b.box(.55,.03,.02,-4.9,1.5+i*.5,9.75,PLASTER,(.55,.08,.2),bottom=True) for i in range(3)];cloth(b,-4.9,-4.3,2.0,3.3,9.75,(.50,.06,.18),rng)
    H['solid'](-2.9,9.3,.7,.7,4);H['solid'](-5.2,9.5,.4,.4,4);[rockm(b,x,0,z,r,rng,(.44,.38,.31)) for x,z,r in((-3.8,9.0,.34),(-2.2,8.7,.28),(-2.4,9.9,.22))]
    # cane fence, wall of stones along the plot and down the road, gulmohar and bougainvillea over it
    cane(b,(.6,3.0),(.6,6.4),1.05,rng);cane(b,(.6,6.4),(3.6,6.4),1.05,rng);cane(b,(4.6,6.2),(9.0,6.2),1.05,rng);[H['line'](p,q,1.1) for p,q in(((.6,3.0),(.6,6.4)),((.6,6.4),(3.6,6.4)),((4.6,6.2),(9.0,6.2)))]
    W=[(8.4,-3),(9.3,8.6),(34,8.6)];[(stonewall(b,p,q,1.75,rng,.42,.22 if i==0 else .05),H['line'](p,q,1.8,.5)) for i,(p,q) in enumerate(zip(W[:-1],W[1:]))]
    gul(b,12.2,1.5,5.4,rng);gul(b,17,3.5,4.8,rng);[bloom(b,x,1.25,8.1,1.25,2.0+.5*(i%3),BOUG if i%4 else (.66,.30,.36),rng,230) for i,x in enumerate(np.arange(14.5,33.6,1.5))];[leafy(b,x,z,h,rng) for x,z,h in((21,1,6.5),(28,-1,7),(15,-6,6.2))]
    if not l: [seats(b,x,z,[(.03,.03,.03),WH],0,None,4,(.30,.18,.09)) for x,z in((2.2,4.6),(6.6,4.4))];sacks(b,10.6,9.6,rng,10);sacks(b,2,7.6,rng,6)
# ---------------------------------------------------------------- Mystery Machine: grey brick wall with a green gate and a crest, oleanders over it, the net-covered counter and the big tree before it
def mystery(b,rng,H):
    l=b.lod;sg=H['sign'];GRW=(.46,.44,.42);K_=(.014,.024,.018);G_=(.62,.42,.10)
    def lime(x0,x1,h=2.05): # whitewashed bricks, bare in places
        b.box(x1-x0,h+.3,.24,(x0+x1)/2,-.3,0,PLASTER,GRW)
        if l: return
        for j in range(int(h/.11)): b.box(x1-x0,.012,.02,(x0+x1)/2,j*.11,.115,PLASTER,(.34,.32,.30),bottom=True)
        for _ in range(int((x1-x0)*2.4)): x=rng.uniform(x0+.2,x1-.2);j=rng.integers(5,int(h/.11));w=rng.uniform(.18,.26);x+w<x1 and b.box(w,.09,.02,x,j*.11+.01,.12,PLASTER,(.45,.16,.075),bottom=True)
    lime(-12.8,-4.6);lime(-1.4,11.2);H['solid'](-8.7,0,8.2,.4,2.1);H['solid'](4.9,0,12.6,.4,2.1);H['solid'](-3,-.1,3.2,.2,2)
    [b.box(.55,2.35,.5,x,-.2,0,PLASTER,(.52,.49,.46)) for x in(-4.65,-1.35)];[b.box(1.45,.52,.05,-3.75,.12+k*.62,.0,STEEL,(.015,.11,.06),bottom=True) for k in range(3)];[b.box(.06,2.0,.08,x,.05,0,STEEL,(.02,.05,.03)) for x in(-4.45,-3.05,-2.98,-1.6)]
    b.box(1.35,1.95,.06,-2.28,.1,.04,PLASTER,(.085,.125,.17),bottom=True);SHD=lambda k:[(-2.28+x*k,1.06+y*k) for x,y in((-.42,.5),(-.2,.56),(0,.66),(.2,.56),(.42,.5),(.40,-.12),(.24,-.45),(0,-.68),(-.24,-.45),(-.40,-.12))]
    shape(b,SHD(1),.07,.015,PLASTER,(.60,.22,.10));shape(b,SHD(.86),.075,.02,PLASTER,(.09,.13,.18));sg('MM',-2.28,.11,1.12,.5,.3);l or [b.box(.09,.09,.02,-2.5+.15*k,1.42,.09,PLASTER,(.60,.22,.10),bottom=True) for k in range(4)]
    [bloom(b,x,1.2+.2*(i%3),-1.7-.6*(i%2),1.25,3.0+.5*(i%3),(.62,.52,.08) if i%2 else None,rng,170,(.075,.14,.03)) for i,x in enumerate(np.arange(-.4,11,1.15))];b.bar((-.8,2.95,-.5),(8.6,3.25,-.5),.09,PLASTER,(.42,.30,.17),5);[b.cyl(.04,3.1,x,0,-.5,PLASTER,(.35,.25,.15),5) for x in(-.7,3,8.3)]
    # the board on two posts at the corner of the campus wall
    b.box(.07,2.9,.07,6.6,0,4.7,STEEL,(.16,.12,.10));b.box(.07,2.9,.07,8.2,0,4.3,STEEL,(.16,.12,.10))
    with b.at(7.4,0,4.55,-14): b.box(1.7,1.5,.06,0,1.55,0,PLASTER,K_,bottom=True)
    q=np.radians(-14);sg('The Mystery Machine Cafe',7.4+np.sin(q)*.05,4.55+np.cos(q)*.05,2.05,1.5,.4,-14)
    # counter under tin and black tarpaulin, green shade cloth on two sides
    x0,x1,z0,z1=-9.6,-1.9,3.6,8.2;sheets(b,x0-.2,x1+.4,z0,2.75,z1+.3,2.95,(.22,.20,.18),rng);rags(b,x0+2.4,x1+1.0,z0,2.95,z1+.5,3.06,(.03,.03,.032),rng);[b.cyl(.045,2.8,x,0,z,PLASTER,(.24,.15,.09),5) for x in(x0,x0+3.6,x1-.2) for z in(z0,z1)]
    [cloth(b,a,c,.1,2.72,z1,(.03,.33,.24),rng) for a,c in((x0,x0+3.5),(x0+3.65,x0+6.6))]
    with b.at(x0,0,(z0+z1)/2,-90): cloth(b,-(z1-z0)/2,(z1-z0)/2,.1,2.6,0,(.03,.33,.24),rng)
    b.box(1.5,1.25,.8,x1-.6,0,z1-.7,PLASTER,(.20,.065,.04));poster(b,x1-.55,1.2,.3,1.0,z1-.27,'cars',rng,(.05,.05,.09));b.box(1.15,2.2,.8,x1+.75,0,z1-1.0,PLASTER,(.62,.61,.58));b.box(1.17,.95,.82,x1+.75,0,z1-.99,PLASTER,PUR)
    if not l: [b.box(rng.uniform(.08,.2),rng.uniform(.1,.35),.01,x1+.75+rng.uniform(-.45,.45),rng.uniform(.05,.6),z1-.57,PLASTER,[(.62,.15,.4),(.65,.4,.05),(.05,.3,.4)][k%3],bottom=True) for k in range(9)];b.box(1.4,.06,.5,x1-.6,1.27,z1-.7,PLASTER,(.35,.3,.25));[b.cyl(.09,.24,x1-1.1+i*.27,1.33,z1-.7,PLASTER,[RD,YL,(.5,.4,.3)][i%3],7) for i in range(4)];cooler(b,x0+4.3,z0+1,RD);[seats(b,x,z,[RD,(.03,.12,.45)],0,None,4,WH) for x,z in((x0+1.6,z0+2.2),(x0+4.8,z0+2.9))]
    H['solid']((x0+x1)/2,(z0+z1)/2,x1-x0,z1-z0,2.8);H['solid'](x1+.75,z1-1,1.2,.9,2.2)
    # dark green board with gold letters facing the crossing
    with b.at(.6,0,8.7,38): b.box(2.1,1.7,.07,0,1.35,0,PLASTER,K_,bottom=True);[b.box(.06,3.0,.06,x,0,-.05,STEEL,(.55,.55,.52)) for x in(-1.08,1.08)]
    q=np.radians(38);[sg(t_,.6+np.sin(q)*.06,8.7+np.cos(q)*.06,y,w,.40,38) for t_,y,w in(('The Mystery Machine',2.62,1.9),('CAFE ',2.12,1.0))];H['solid'](.6,8.7,2.1,.2,3,38);pylon(b,-1.0,9.2,8,0)
    b.lathe([(.55,-.2),(.38,.5),(.34,2.2),(.30,3.0)],10,PLASTER,(.24,.18,.12),3.0,6.6);H['solid'](3,6.6,.8,.8,3) # the big neem
    for i in range(11 if not l else 5): a=i*2.399;d=1.0+3.3*np.sqrt((i+.3)/11);c=(3+np.sin(a)*d,5.2+1.7*(i%3)-.25*d,6.6+np.cos(a)*d*.9);b.bar((3,2.7,6.6),c,.2,PLASTER,(.22,.16,.11),5);bloom(b,c[0],c[1]-.8,c[2],2.0,2.6,None,rng,330,(.085,.15,.022))
    [b.cyl(.05,.5,3+np.sin(a)*1.3,0,6.6+np.cos(a)*1.3,PLASTER,(.3,.25,.2),4) for a in ()];l or b.box(2.4,.16,.7,5.2,.02,7.3,CONC,(.42,.39,.35))
    # behind the wall: thatched huts of cane and jute, tables, lamps
    for x,z in((-7.5,-7.5),(1.5,-8.5),(7.5,-14),(-4,-16.5)):
        [b.cyl(.06,2.5,x+sx*2.1,0,z+sz*1.7,PLASTER,BAMB,5) for sx in(-1,1) for sz in(-1,1)];A=[(x-1.2,4.1,z),(x+1.2,4.1,z)];[two(b,(x-2.7,2.35,z+s*2.3),(x+2.7,2.35,z+s*2.3),A[1],A[0],PLASTER,(.36,.27,.15),(.18,.13,.07)) for s in(-1,1)];[b.tri([[(x+s*2.7,2.35,z-2.3),(x+s*2.7,2.35,z+2.3),(x+s*1.2,4.1,z)],[(x+s*2.7,2.35,z+2.3),(x+s*2.7,2.35,z-2.3),(x+s*1.2,4.1,z)]],PLASTER,(.32,.24,.13)) for s in(-1,1)];cane(b,(x-2.1,z-1.7),(x+2.1,z-1.7),1.9,rng);seats(b,x,z,[(.30,.18,.09)],0,.45,4,WOOD)
    b.box(6,2.8,3.4,-9.2,0,-19,PLASTER,(.10,.115,.10));b.box(6.4,.12,3.9,-9.2,2.8,-19,STEEL,(.25,.24,.22),bottom=True);H['solid'](-9.2,-19,6,3.4,2.8);[leafy(b,x,z,h,rng,0,1.1) for x,z,h in((-11,-6,7),(11.5,-6,6.5),(4,-20,7.5),(-1,-13,5.5))];l or [rope(b,p,q,.4,.45) for p,q in(((-7.5,4.1,-7.5),(1.5,4.1,-8.5)),((1.5,4.1,-8.5),(7.5,4.1,-14)),((-4,4.1,-16.5),(1.5,4.1,-8.5)))]
# ---------------------------------------------------------------- Janak's corner: the striped cart, the purple counter, the long tin roof with the hostel's board
def janak(b,rng,H):
    l=b.lod;sg=H['sign'];OR=(.66,.27,.035)
    with b.at(-5.4,.32,1.6,14): # cart
        n=6 if not l else 3;[b.box(1.7/n,2.05,1.15,-.85+(i+.5)*1.7/n,.12,0,PLASTER,OR if i%2==0 else (.68,.66,.60),bottom=True) for i in range(n)];b.box(1.95,.08,1.4,0,2.17,0,PLASTER,(.62,.60,.55),bottom=True);b.box(1.78,.05,.3,0,.95,.62,PLASTER,(.6,.58,.54),bottom=True);l or poster(b,.42,.62,.35,1.35,.60,'food',rng,(.07,.06,.05));l or [b.lathe([(.0,-.02)],4)] if 0 else None
        for sx in(-.55,.55):
            for sz in(-.5,.5): a=np.arange(13)/12*2*np.pi;O=np.stack([sx+.2*np.cos(a),-.12+.2*np.sin(a),0*a+sz],1);T=np.stack([np.tile([[sx,-.12,sz]],(12,1)),O[:-1],O[1:]],1);b.tri(T,PLASTER,BLK);b.tri(T[:,::-1],PLASTER,BLK)
    H['solid'](-5.4,1.6,1.9,1.4,2.2,14)
    [b.box(.62,.42,.42,-7.0,k*.43,1.0,CONC,(.50,.45,.38)) for k in range(4)];l or [b.box(.09,.09,.02,-7.0+u,k*.43+.12+v,1.22,PLASTER,(.10,.08,.07),bottom=True) for k in range(4) for u in(-.18,0,.18) for v in(0,.16)] # pierced blocks stacked up
    # counter: purple fascia on three sides, cream door, pink bench
    b.box(6.2,2.35,.08,-.6,0,-2.7,PLASTER,(.10,.07,.12));b.box(.08,2.3,2.8,-3.7,0,-1.3,PLASTER,PUR);b.box(.08,2.3,2.8,2.5,0,-1.3,PLASTER,PUR);b.box(6.3,.66,.09,-.6,2.02,.12,PLASTER,PUR,bottom=True);sg("Let's get",-1.4,.18,2.50,1.2,.24);sg('SOCIAL',-1.4,.18,2.24,1.35,.34);l or [b.box(rng.uniform(.12,.45),rng.uniform(.05,.2),.012,x,rng.uniform(2.08,2.5),.175,PLASTER,c,bottom=True) for x,c in((-3.2,(.62,.42,.04)),(-2.7,PK),(.4,(.66,.30,.05)),(.9,(.62,.42,.04)),(1.4,PK),(1.9,(.05,.35,.42)),(2.2,(.6,.55,.5)))]
    b.box(1.5,1.95,.07,-2.0,.05,-.1,PLASTER,(.56,.52,.46));l or b.box(.05,1.8,.09,-2.0,.1,-.1,PLASTER,(.3,.27,.24));b.box(2.0,.95,.7,.5,0,-.3,PLASTER,(.24,.18,.12));poster(b,.5,1.9,.15,.9,.08,'food',rng,(.10,.18,.06));b.box(2.2,.06,.85,.5,.95,-.28,PLASTER,PK)
    b.box(.95,2.0,.08,2.05,.0,.14,PLASTER,PUR);l or [b.box(.16,.8,.012,1.75+i*.2,.1,.185,PLASTER,c,bottom=True) for i,c in enumerate(((.62,.15,.3),(.66,.4,.05),(.05,.35,.42),(.6,.55,.5)))]
    for x,w in((-2.2,1.7),(.6,1.9)): b.box(w,.06,.34,x,.42,1.1,PLASTER,PK,bottom=True);l or [b.box(.06,.42,.3,x+u*(w/2-.12),0,1.1,PLASTER,PK) for u in(-1,1)]
    sheets(b,-4.2,2.9,-3.0,2.72,.75,2.85,(.27,.24,.21),rng,.9,.06);rags(b,-3.9,-.8,-3.0,2.84,.85,2.93,(.40,.36,.29),rng);rags(b,-.2,2.6,-3.0,2.84,.8,2.93,(.28,.26,.24),rng)
    if not l:
        for i in range(26): p=(rng.uniform(-4,2.7),2.95+rng.uniform(0,.10),rng.uniform(-2.8,.7));a=rng.uniform(0,3.1);b.bar(p,(p[0]+np.cos(a)*1.5,p[1]+rng.uniform(-.02,.12),p[2]+np.sin(a)*.6),.035,PLASTER,(.24,.17,.11),3) # sticks that hold the roof down
        [bottles(b,-3.4,2.2,h+.03,-2.45,rng,.14) for h in(1.0,1.4,1.75)];[b.box(5.9,.03,.3,-.6,h,-2.45,PLASTER,WOOD,bottom=True) for h in(1.0,1.4,1.75)];[packets(b,-.2+i*.25,1.25,1.95,.05,rng) for i in range(6)];[b.cyl(.09,.24,-.2+i*.28,1.01,-.3,PLASTER,[RD,YL,(.5,.42,.32),GN][i%4],7) for i in range(6)];b.cyl(.2,.3,1.2,1.01,-.5,STEEL,(.5,.5,.5),10)
    b.box(3.6,.62,.07,-5.1,2.4,-.6,PLASTER,(.05,.07,.30),bottom=True);[b.cyl(.04,2.9,x,0,-.68,PLASTER,WOOD,5) for x in(-6.8,-3.9)];sg('JANAK CHOTI THADI',-5.3,-.55,2.71,3.1,.5);[b.cyl(.045,h,x,0,z,PLASTER,(.24,.16,.10),5) for x,z,h in((2.9,.6,4.6),(2.2,1.0,3.4))];rags(b,2.6,3.7,-2.2,2.6,.6,2.3,(.03,.075,.20),rng,.2);cloth(b,2.7,3.6,.2,2.35,.55,(.03,.075,.20),rng,.12)
    H['solid'](-.6,-1.2,6.4,3.2,2.8)
    # black tarpaulin bay and the long stall: poles, tin roof, board, shelves, racks, crates
    rags(b,4.6,6.8,-2.6,2.5,1.1,2.75,(.025,.025,.03),rng);cloth(b,4.6,6.9,1.35,2.5,-.4,(.035,.03,.035),rng,.14);b.box(2.3,1.3,.06,5.7,0,-.5,PLASTER,(.42,.24,.16));l or poster(b,5.7,2.1,.15,1.25,-.44,'text',rng,(.50,.30,.22));l or [crate(b,5.2,.0,.6,RD,8),crate(b,5.9,0,.4,(.05,.09,.35),-5)]
    A,C=7.0,21.4;sheets(b,A-.3,15.9,-2.9,2.95,2.0,2.72,(.33,.30,.27),rng,.9,.05);[b.cyl(.05,2.75,x,0,1.8,PLASTER,(.22,.07,.045),6) for x in(A,10.4,13.2,15.7)];[b.cyl(.045,2.9,x,0,-2.6,PLASTER,WOOD,5) for x in(A,10.4,13.2,15.7)]
    b.box(5.8,.86,.07,A+3.0,2.0,1.86,PLASTER,(.10,.075,.05),bottom=True);sg('CHILLOUT HOSTEL GIRLS & BOYS',A+3.05,1.90,2.60,5.4,.40);sg('SINGLE ROOM, SHARING ROOM',A+2.2,1.90,2.22,3.2,.24);b.box(1.5,.3,.03,A+5.0,2.07,1.9,PLASTER,(.42,.33,.12),bottom=True)
    b.box(8.7,2.4,.07,11.4,0,-2.7,PLASTER,(.20,.15,.11));b.box(3.4,.8,.8,A+2.2,0,.2,PLASTER,(.26,.21,.17));b.box(3.7,.06,1.0,A+2.2,.8,.2,PLASTER,(.35,.30,.25));b.box(1.7,2.15,.08,14.6,.1,.6,PLASTER,(.36,.33,.28));b.box(1.6,2.1,.08,12.9,.1,.7,PLASTER,(.13,.03,.025))
    if not l:
        [packets(b,A+.7+i*.27,1.25,2.0,1.6,rng) for i in range(11)];[b.box(4.6,.03,.3,A+2.8,h,-2.45,PLASTER,WOOD,bottom=True) for h in(1.0,1.4,1.8)];[bottles(b,A+.6,A+5,h+.03,-2.45,rng,.15) for h in(1.0,1.4,1.8)];[b.cyl(.09,.24,A+.9+i*.28,.86,.3,PLASTER,[RD,YL,(.5,.42,.32),(.6,.2,.04)][i%4],7) for i in range(9)]
        for j in range(4): b.box(1.3,.03,.4,A+4.9,.5+j*.42,1.0,STEEL,(.3,.3,.3),bottom=True);[b.box(.2,.26,.2,A+4.45+i*.23,.53+j*.42,1.0,PLASTER,[RD,YL,(.05,.2,.5),GN,(.6,.5,.4)][(i+j)%5]) for i in range(4)]
        [b.bar((A+4.25+u*1.3,0,.8+v*.4),(A+4.25+u*1.3,2,.8+v*.4),.03,STEEL,(.2,.2,.2),3) for u in(0,1) for v in(0,1)];[crate(b,A+x,y,2.3,c,a) for x,y,c,a in((.8,0,(.04,.09,.32),4),(1.3,0,(.04,.09,.32),-6),(.95,.25,(.04,.09,.32),8),(3.6,0,RD,3),(4.2,0,(.05,.2,.4),-4))];b.box(2.6,.07,.34,A+3.4,.4,2.9,PLASTER,(.40,.36,.30),bottom=True);[b.box(.3,.4,.3,A+3.4+u,0,2.9,CONC,(.4,.36,.3)) for u in(-1,1)];[stool(b,A+5.6+i*.6,2.7+.2*(i%2),[(.05,.15,.5),RD,WH][i%3]) for i in range(3)];gas(b,A+4.1,-.5)
    H['solid'](11.3,-.6,8.9,4.6,2.8)
    b.box(3.3,2.35,2.4,18.4,.12,-.3,STEEL,(.02,.075,.30));b.box(3.5,.1,2.9,18.4,2.47,-.1,STEEL,(.02,.06,.24),bottom=True);rags(b,16.7,20.1,-1.4,2.62,1.3,2.68,(.55,.36,.04),rng);b.box(1.2,1.1,.05,17.7,1.1,.93,PLASTER,(.10,.12,.14));l or [poster(b,17.0,.5,.4,1.9,.93,'food',rng,(.55,.42,.08)),poster(b,19.2,1.3,1.35,2.2,.93,'text',rng,(.60,.56,.45))];H['solid'](18.4,-.2,3.4,2.6,2.5);l or (b.box(1.6,.07,.34,18.6,.42,1.9,PLASTER,WOOD,bottom=True),[b.box(.07,.42,.3,18.6+u,0,1.9,PLASTER,WOOD) for u in(-.65,.65)])
    bike(b,1.6,2.9,118,(.03,.03,.035),H['gy'](1.6,2.9));leafy(b,-2.5,-5,5.5,rng);leafy(b,12.5,-5,5,rng);sacks(b,4,1.8,rng,7)
# ---------------------------------------------------------------- CrossRoads Cafe: a garden behind a low wall, buried in bougainvillea
def crossr(b,rng,H):
    l=b.lod;sg=H['sign'];WA=(.50,.42,.32);WD=(.34,.27,.20);CRM_=(.58,.48,.36);RU=(.36,.29,.24)
    def low(x0,x1):
        b.box(x1-x0,1.0,.3,(x0+x1)/2,-.3,0,PLASTER,WD);b.box(x1-x0,.45,.24,(x0+x1)/2,.62,0,PLASTER,WA);b.box(x1-x0,.10,.36,(x0+x1)/2,1.03,0,PLASTER,WA,bottom=True);n=int((x1-x0)/(.2 if not l else 1))
        l or [b.box(rng.uniform(.3,1.1),rng.uniform(.08,.3),.012,rng.uniform(x0+.6,x1-.6),rng.uniform(.02,.8),.155,PLASTER,[(.29,.23,.17),(.40,.33,.25),(.31,.25,.19)][k%3],bottom=True) for k in range(int((x1-x0)*1.6))]
        for i in range(n): b.box(.07 if not l else .3,.62,.07,x0+(i+.5)*(x1-x0)/n,1.13,0,PLASTER,CRM_)
        b.box(x1-x0,.09,.12,(x0+x1)/2,1.72,0,PLASTER,CRM_,bottom=True);H['solid']((x0+x1)/2,0,x1-x0,.4,1.9)
    low(-9.6,3.55);low(9.6,12.6);[b.box(.62,2.15,.55,x,-.2,0,PLASTER,WA) for x in(3.85,9.25)];[b.box(.74,.12,.66,x,1.95,0,PLASTER,WD,bottom=True) for x in(3.85,9.25)]
    b.box(4.3,.44,.04,-1.9,.52,.155,PLASTER,(.50,.46,.40),bottom=True);[b.box(4.4,.035,.05,-1.9,y,.16,PLASTER,(.08,.12,.30),bottom=True) for y in(.50,.95)];sg('CROSSROADS Café',-1.9,.185,.735,4.1,.40);b.box(.56,.52,.05,3.85,1.4,.29,PLASTER,(.62,.42,.03),bottom=True);sg('BEWARE OF DOG',3.85,.33,1.66,.52,.34)
    for s,x in((1,4.2),(-1,8.9)): # curved top, sheet strips, rust
        with b.at(x,0,.0,-s*4):
            f=lambda u:1.85+.52*np.sin(np.pi/2*u/2.32);N=5 if l else 13;[b.box(.075,f(abs(u))-.1,.03,s*u,.08,0,STEEL,tuple(np.array(RU)*rng.uniform(.8,1.25))) for u in np.linspace(.04,2.3,N)];[b.bar((s*.02,y,.02),(s*2.32,y,.02),.06,STEEL,(.26,.15,.09)) for y in(.15,.95,1.0)];U=np.linspace(0,2.32,9);[b.bar((s*p,f(p),.0),(s*q,f(q),.0),.06,STEEL,(.28,.17,.10)) for p,q in zip(U[:-1],U[1:])]
    H['solid'](6.55,0,5,.2,2.1);b.box(5.4,.16,3.4,6.55,-.05,1.8,CONC,(.42,.36,.29))
    # flowers over the railing and trees above the gate
    for i,x in enumerate(np.arange(-9.4,4.2,.95)): h=2.6+1.3*np.sin((x+9.6)/13.2*np.pi)+rng.uniform(-.3,.4);bloom(b,x,1.15,-.55-.35*(i%2),1.15,h,[BOUG,None,BOUW,BOUG,None][i%5],rng,320,(.04,.095,.018));i%2 and bloom(b,x,2.6,-1.6,1.5,h*.9,None,rng,220,(.045,.10,.02))
    for x,z,h in((-7,-3.5,6.4),(-1.8,-4.2,7.2),(3.2,-3.0,7.6),(10.2,-3.2,7.0),(7.6,-7.5,8),(-5,-9,7)): leafy(b,x,z,h,rng,0,1.35)
    [bloom(b,x,3.6,-.6,1.3,1.5,None,rng,150,(.05,.12,.02)) for x in(3.4,5.0,9.6)]
    # the cafe itself, white and low, at the end of the paved path
    slab(b,4.4,10.5,.05,6.6,-6,[(.44,.38,.31),(.38,.33,.27)],.7);b.box(15,3.4,6,2.4,-.2,-16.5,PLASTER,WPL);b.box(15.6,.22,8.4,2.4,3.2,-15.6,PLASTER,(.55,.50,.44),bottom=True);[b.box(.28,3.2,.28,x,0,-11.7,PLASTER,WPL) for x in(-4.6,-.1,4.4,9.2)];[glazing(b,x-1.1,x+1.1,.5,2.5,-13.46,2,(.18,.10,.05),mid=2.05) for x in(-3,1.2,8)];b.box(1.1,2.2,.05,4.9,.1,-13.45,PLASTER,(.20,.10,.05));H['solid'](2.4,-16.2,15.2,6.6,3.4);sg('CROSSROADS CAFE',2.4,-11.36,3.31,4.6,.36)
    if not l: [seats(b,x,z,[(.20,.11,.06),(.45,.12,.05)],.0,.42,4,WOOD) for x,z in((-4.5,-6.2),(-.6,-7.6),(2.2,-10),(10,-10),(-3.6,-10.2))];[rope(b,(x,3.1,-11.6),(x+2,3.4,-1.6),.5,.45) for x in(-4,0,4,8)];[pot(b,x,z,rng,.05,1.2) for x in(4.2,9.0) for z in(-2.5,-4.5,-6.5)]
    # neighbour on the left: two bare plastered floors, a deep balcony over the carport
    X=-15.2;GC=(.43,.39,.34);b.box(9.4,6.6,9,X,-.2,-6.2,PLASTER,GC);b.box(9.8,.35,3.4,X,3.1,-.6,PLASTER,(.47,.43,.38),bottom=True);b.box(9.8,.7,.16,X,3.45,1.02,PLASTER,(.45,.41,.36));[b.bar((X-4.8,4.3+k*.18,1.0),(X+4.8,4.3+k*.18,1.0),.045,STEEL,(.10,.14,.18),4) for k in(0,1,2)];[b.box(.42,3.2,.42,x,-.1,.7,PLASTER,(.52,.47,.41)) for x in(X-4.5,X,X+4.5)];b.box(10.2,.3,4.2,X,6.4,-.2,PLASTER,(.47,.43,.38),bottom=True);b.box(4.4,2.7,.1,X+2.2,.1,-1.72,PLASTER,(.055,.05,.045));b.box(1.2,2.2,.1,X-2.8,.1,-1.72,PLASTER,(.18,.10,.06));[window(b,x,4.3,1.5,1.3,False,(.55,.52,.47)) for x in ()]
    for x in(X-2.8,X+2.4): glazing(b,x-.8,x+.8,4.2,5.6,-1.66,2,(.52,.49,.44))
    tank(b,X+2,6.5,-6);H['solid'](X,-5.6,9.8,9.8,6.6);H['solid'](X+4.5,.7,.5,.5,3);H['solid'](X-4.5,.7,.5,.5,3)
# ---------------------------------------------------------------- Highway King on the expressway: the dark stone hotel, its garden strip, the outlet and the domed house beside it
def hking(lods):
    a,c=[np.array(p) for p in((683.7,1370.2),(737.7,1347.9))];m=(a+c)/2;u=(c-a)/np.hypot(*(c-a));f=np.array([-u[1],u[0]]);ry=float(np.degrees(np.arctan2(f[0],f[1])))
    def fn(b,rng,H):
        l=b.lod;sg=H['sign'];ST=(.205,.19,.175);ST2=(.165,.155,.145);SL=(.075,.08,.09);FR=(.50,.48,.44);W_,D_=58.4,16;hb=13.4
        b.box(W_,hb+.5,D_,0,-.5,-D_/2,PLASTER,ST);H['solid'](0,-D_/2,W_+.6,D_+.6,17);nb=16;bw=W_/nb
        if not l: # courses of dark stone
            for j in range(int(hb/.42)):
                for i in range(int(W_/1.5)):
                    if rng.random()<.55: b.box(rng.uniform(.6,1.4),.38,.02,-W_/2+.8+i*1.5,j*.42+.02,.0,PLASTER,tuple(np.array(ST)*rng.uniform(.72,1.22)),bottom=True)
        for fl in range(4):
            y=.9+fl*3.3
            for i in range(nb):
                x=-W_/2+(i+.5)*bw
                if fl==0 and 6<=i<=9: continue
                if fl and i%4==1: b.box(bw*.94,.14,1.2,x,y-.75,.6,PLASTER,ST2,bottom=True);l or [b.bar((x-bw*.45+k*.24,y-.6,1.15),(x-bw*.45+k*.24,y+.3,1.15),.025,STEEL,BLK,3) for k in range(14)];b.bar((x-bw*.45,y+.3,1.15),(x+bw*.45,y+.3,1.15),.05,STEEL,BLK);glazing(b,x-1.1,x+1.1,y-.6,y+1.75,.04,2,FR,(.05,.065,.075))
                else: glazing(b,x-.95,x+.95,y,y+1.6,.04,2,FR,(.05,.065,.075));b.box(2.2,.12,.22,x,y-.12,.08,PLASTER,(.34,.30,.26),bottom=True);b.box(2.2,.16,.2,x,y+1.62,.08,PLASTER,(.34,.30,.26),bottom=True)
            b.box(W_+.1,.16,.12,0,y-.95+(.0 if fl else -.3),.05,PLASTER,(.32,.285,.245),bottom=True)
        # steep slate roof with gables
        r0,r1=.7,3.0;b.box(W_+1.2,.35,D_+1.2,0,hb-.1,-D_/2,PLASTER,(.33,.30,.27),bottom=True);P=lambda e,y:[(-W_/2-.5+e,y,.5-e),(W_/2+.5-e,y,.5-e),(W_/2+.5-e,y,-D_-.5+e),(-W_/2-.5+e,y,-D_-.5+e)];A,C=P(0,hb+.25),P(1.6,hb+3.1);[b.quad(A[i],A[(i+1)%4],C[(i+1)%4],C[i],PLASTER,SL) for i in range(4)];b.quad(*C,PLASTER,(.12,.12,.12))
        l or [b.bar((-W_/2-.3+k*.35,hb+.27+.0,.5),(-W_/2-.3+k*.35+(0 if 1 else 0),hb+3.1,-1.1),.03,PLASTER,(.05,.055,.062),3) for k in range(1,int(W_/.35))]
        for x,w,h in((-22,9.5,4.6),(-9,5,3.2),(8,5,3.2),(24,6,3.4)): shape(b,[(x-w/2,hb),(x+w/2,hb),(x+w/2,hb+.7),(x,hb+h),(x-w/2,hb+.7)],-3.4,4.0,PLASTER,ST2);[two(b,(x,hb+h+.1,.9),(x+s*(w/2+.4),hb+.62,.9),(x+s*(w/2+.4),hb+.62,-4.5),(x,hb+h+.1,-4.5),PLASTER,SL) for s in(-1,1)]
        shape(b,[(-22+np.cos(t)*1.15,hb+2.0+np.sin(t)*1.15) for t in np.arange(24)*np.pi/12],.62,.10,PLASTER,(.72,.44,.02));shape(b,[(-22+np.cos(t)*.95,hb+2.0+np.sin(t)*.95) for t in np.arange(24)*np.pi/12],.72,.04,PLASTER,(.42,.05,.02));sg('KING',-22,.80,hb+2.0,1.6,.8)
        b.box(16,.4,7,0,3.9,3.2,PLASTER,(.16,.145,.13),bottom=True);[b.box(.8,3.9,.8,x,0,z,PLASTER,ST2) for x in(-7.4,-2.6,2.6,7.4) for z in(6.2,)];glazing(b,-7,7,.1,3.7,.05,8,(.30,.24,.14),(.10,.085,.06),mid=2.6);b.box(16.3,.9,.2,0,4.0,6.72,PLASTER,(.10,.09,.085),bottom=True);sg('HOTEL HIGHWAY KING',0,6.86,4.45,11,.72);[H['solid'](x,6.2,.9,.9,4) for x in(-7.4,-2.6,2.6,7.4)]
        # the lower slate block at the right front, with its restaurant windows
        for x,z,w,d,h in((21.4,14.2,13.6,18,7.2),(9.4,16.2,13.4,19,6.5)):
            if x<15: continue
            b.box(w,h,d,x,-.3,z-d/2+4,PLASTER,(.29,.29,.30));A=[(x-w/2-.5,h-.3,z+4.5),(x+w/2+.5,h-.3,z+4.5),(x+w/2+.5,h-.3,z-d+3.5),(x-w/2-.5,h-.3,z-d+3.5)];C=[(x-w/2+2,h+2.4,z+2),(x+w/2-2,h+2.4,z+2),(x+w/2-2,h+2.4,z-d+6),(x-w/2+2,h+2.4,z-d+6)];[b.quad(A[i],A[(i+1)%4],C[(i+1)%4],C[i],PLASTER,SL) for i in range(4)];b.quad(*C,PLASTER,SL);[glazing(b,x-w/2+1.4+i*3.6,x-w/2+4.2+i*3.6,.6,3.2,z+4.05,3,FR,(.10,.085,.06)) for i in range(3)];[glazing(b,x-w/2+1.8+i*3.6,x-w/2+3.8+i*3.6,4.2,6.0,z+4.05,2,FR) for i in range(3)];H['solid'](x,z-d/2+4,w+.4,d+.4,8)
        # garden strip: yellow and black kerb, clipped hedges, palms, letters, lamp masts
        gz=31;L0,L1=-34,46
        for i in range(int((L1-L0)/(1 if not l else 8))): st=1 if not l else 8;b.box(st,.3,.25,L0+(i+.5)*st,-.05,gz+2,CONC,(.62,.45,.03) if i%2 else (.03,.03,.03))
        [b.box(.25,.3,4,x,-.05,gz,CONC,(.62,.45,.03)) for x in(L0,L1)];b.box(L1-L0,.3,.25,(L0+L1)/2,-.05,gz-2,CONC,(.40,.38,.34));b.box(L1-L0-.3,.16,3.7,(L0+L1)/2,-.02,gz,PLASTER,(.075,.15,.035));H['solid']((L0+L1)/2,gz,L1-L0,4.3,.6)
        for i,x in enumerate(np.arange(L0+2,L1-1,4.6)): palm(b,x,.1,gz+.2*(-1)**i,3.5+.7*(i%3),l,rng)
        for i,x in enumerate(np.arange(L0+1,L1-.6,1.55 if not l else 5)): bloom(b,x,.1,gz+1.1*(1 if i%2 else -1),.62,.85,[None,None,(.6,.08,.05),None,(.62,.45,.03)][i%5],rng,60,(.04,.11,.02))
        if not l:
            for i,x in enumerate(np.arange(L0+4.3,L1-2,9.2)): b.cyl(.05,1.6,x,.1,gz,PLASTER,(.2,.14,.1),5);[b.lathe([(.01,.0),(.38*k,.10),(.40*k,.22),(.01,.34)],8,PLASTER,(.045,.10,.02),0,0) for k in ()];[bloom(b,x+dx,.7+k*.55,gz+dz,.42-.05*k,.42,None,rng,40,(.035,.09,.018)) for k,(dx,dz) in enumerate(((.35,0),(-.3,.15),(.1,-.1)))]
        b.box(15,.35,.5,-6,.1,gz+1.55,CONC,(.32,.30,.28));sg('HIGHWAY KING',-6,gz+1.86,1.05,13,1.15);b.box(13.6,.05,.1,-6,.44,gz+1.8,STEEL,(.2,.2,.2))
        for x,z in((-30,gz-7),(-12,gz+.6),(8,gz-8),(26,gz+.6),(43,gz-4),(-24,gz+14),(18,gz+16)):
            b.cyl(.12,9.5,x,0,z,STEEL,(.55,.55,.53),8,r1=.07);b.bar((x-1.2,9.4,z),(x+1.2,9.4,z),.08,STEEL,(.4,.4,.4));b.bar((x,9.4,z-1.2),(x,9.4,z+1.2),.08,STEEL,(.4,.4,.4));[b.box(.55,.16,.42,x+dx,9.4,z+dz,STEEL,(.24,.24,.24),bottom=True) for dx,dz in((-1.2,0),(1.2,0),(0,-1.2),(0,1.2))];H['solid'](x,z,.5,.5,5)
        # arcade of small shops between hotel and outlet
        for i in range(5): x=-35.6;z=-6+i*7.4;b.box(6,3.6,7.2,x-2,0,z,PLASTER,(.26,.24,.22));b.quad((x+1.8,3.4,z+3.7),(x+1.8,3.4,z-3.7),(x-2,5.6,z-3.7),(x-2,5.6,z+3.7),PLASTER,SL);b.quad((x+1.8,3.38,z-3.7),(x+1.8,3.38,z+3.7),(x-2,5.58,z+3.7),(x-2,5.58,z-3.7),PLASTER,(.2,.2,.2));b.tri([[(x+1.8,3.4,z+3.7),(x-2,5.6,z+3.7),(x-5,3.4,z+3.7)]],PLASTER,ST2)
        return
    F0=spot('Hotel Highway King',m[0],m[1],ry,fn,2600,420);return F0(lods)
def outlet(b,rng,H): # charcoal box with picture panels along the top
    l=b.lod;CH=(.085,.09,.095);sg=H['sign'];b.box(19,9.4,26,0,-.3,-13,PLASTER,CH);H['solid'](0,-13,19.2,26.2,9);b.box(19.3,.7,.5,0,4.1,.15,PLASTER,(.33,.32,.33),bottom=True);l or [b.box(.06,.7,.04,x,4.1,.42,PLASTER,(.42,.10,.15) if x>1 else (.55,.54,.53),bottom=True) for x in np.arange(-9.5,9.5,.3)]
    for i,x in enumerate((-4.9,4.3)): b.box(8.4,3.2,.12,x,5.4,.08,PLASTER,(.42,.34,.24),bottom=True);l or [b.box(rng.uniform(.8,2.4),rng.uniform(.5,1.8),.02,x+rng.uniform(-2.8,2.8),5.5+rng.uniform(0,1.2),.15+k*.003,PLASTER,tuple(np.array((.34,.27,.18))*rng.uniform(.5,1.4)),bottom=True) for k in range(16)]
    glazing(b,-8.8,3.4,.2,3.9,.05,6,(.05,.05,.05),(.10,.10,.09));glazing(b,-.5,8.6,4.95,5.35,.05,4,BLK);b.box(4.6,3.2,.1,6.6,.4,.06,PLASTER,(.30,.31,.24),bottom=True);sg('PETER ENGLAND',1.0,.60,4.55,9.2,.95);sg('Outlet',2.6,.60,3.72,3.2,.62)
    with b.at(9.5,0,-13,90): [b.box(11.5,3.0,.1,x,5.4,.06,PLASTER,(.40,.33,.24),bottom=True) for x in(-6.3,6.3)];b.box(26,.7,.3,0,4.1,.1,PLASTER,(.33,.32,.33),bottom=True);[glazing(b,x-2,x+2,.2,3.4,.05,3,BLK,(.09,.09,.08)) for x in(-10,-5,0,5,10)]
def palace(b,rng,H): # cream guest house with white domes on its corners
    l=b.lod;CR_=(.60,.50,.36);WB=(.68,.63,.54);W_,D_=36,20;hs=[11.2,12.6,11.2];H['solid'](0,-D_/2,W_+.4,D_+.4,13);b.box(W_,11,D_,0,-.4,-D_/2,PLASTER,CR_)
    for x,w,h in((-15.4,6.4,12.4),(0,9,13.6),(15.4,6.4,12.4)):
        b.box(w,h+.4,4,x,-.4,-1.1,PLASTER,WB);b.box(w+.7,.3,4.7,x,h,-1.1,PLASTER,WB,bottom=True);b.lathe([(w*.27,h+.3),(w*.27,h+.9),(w*.33,h+1.0),(w*.35,h+1.7),(w*.27,h+2.7),(w*.10,h+3.4),(.08,h+3.8),(.05,h+4.4)],18,PLASTER,(.70,.66,.58),x,-1.1);[b.lathe([(.35,h+.3),(.42,h+.7),(.25,h+1.15),(.04,h+1.6)],8,PLASTER,(.70,.66,.58),x+sx*(w/2-.4),z) for sx in(-1,1) for z in(.4,-2.6)]
        for fl in range(3): glazing(b,x-w*.26,x+w*.26,1.0+fl*3.6,2.9+fl*3.6,.94,2,(.36,.22,.13));b.box(w*.62,.14,.4,x,3.0+fl*3.6,1.0,PLASTER,CR_,bottom=True);b.box(w*.62,.5,.3,x,.45+fl*3.6,1.0,PLASTER,CR_,bottom=True)
    for fl in range(3):
        for x in(-10,-6.6,6.6,10): glazing(b,x-.85,x+.85,1.0+fl*3.5,2.7+fl*3.5,.04,2,(.36,.22,.13));b.box(2.3,.13,.45,x,2.85+fl*3.5,.2,PLASTER,WB,bottom=True)
    n=int(W_/1.2);[shape(b,[(-W_/2+(i+.1)*1.2,10.5),(-W_/2+(i+.9)*1.2,10.5),(-W_/2+(i+.9)*1.2,11.1),(-W_/2+(i+.5)*1.2,11.6),(-W_/2+(i+.1)*1.2,11.1)],-.2,.25,PLASTER,WB) for i in range(0 if l else n)];[b.box(W_+.2,.18,.3,0,y,.05,PLASTER,WB,bottom=True) for y in(3.6,7.1,10.5)]
def hboard(b,rng,H): # the big red board by the expressway
    b.box(9.4,5.6,.35,0,4.2,0,PLASTER,(.52,.02,.02),bottom=True);[b.box(.25,4.4,.25,x,0,-.3,STEEL,(.3,.3,.3)) for x in(-3.6,0,3.6)];sg=H['sign'];n=26;shape(b,[(-2.5+np.cos(t)*2.35,7.0+np.sin(t)*2.35) for t in np.arange(n)*2*np.pi/n],.19,.04,PLASTER,(.78,.60,.02));[sg(t,-2.5,.25,y,w,h) for t,y,w,h in(('HOTEL',8.25,2.2,.6),('HIGHWAY',7.25,3.6,.95),('KING ',6.05,2.7,.95))];b.box(4.4,.95,.06,2.35,8.5,.2,PLASTER,(.78,.60,.02),bottom=True);sg('WELCOME',2.35,.25,8.98,3.9,.8);sg('चूक ना जाना',2.3,.22,7.4,4.2,1.0);sg('किंग का खाना',2.3,.22,5.9,4.2,1.0);[H['solid'](x,-.3,.4,.4,4) for x in(-3.6,0,3.6)]
PLACED={'stoa':stoa,'bar':highland,'row':row,'dtown':dtown,'mm':mystery,'janak':janak,'cross':crossr}
def spots_all():
    a,c=np.array((663.6,1413.)),np.array((674.3,1410.3));ry=float(np.degrees(np.arctan2(*(lambda d:(-d[1],d[0]))((c-a)/np.hypot(*(c-a))))))
    return {'tower':towers,'hking':hking,'outlet':spot('Outlet',667.5,1411.8,ry,outlet,1500,300),'palace':spot('Palace',777.2,1349.4,-6.5,palace,1800,350),'hboard':spot('Board',763,1405,-55,hboard,900,250)}
