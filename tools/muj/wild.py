# Wild Garden and the stalls along Manipal University Road beside it. Run inside models.py. The order of the shops, their colours and sizes were noted down while looking at the street and at visitors' photographs;
# every shape here is modelled from scratch, boards carry plain lettering only
from grounds import WG_POLY,WG_PATHS,WG_PLAZA,WG_O,WG_RY
MINT=(.60,.66,.54);WSTEEL=(.72,.74,.70);PALE=(.66,.65,.62);SHG=(.012,.085,.050);NET=(.012,.30,.20);REDP=(.60,.035,.025);BAMB=(.34,.22,.10);STN=[(.45,.35,.24),(.40,.31,.22),(.36,.31,.26),(.48,.40,.29),(.33,.27,.21)]
def wire(b,x,z,ry=0,y=0): # white wire chair, looks to +z
    if b.lod: return
    with b.at(x,y,z,ry):
        b.cyl(.21,.03,0,.44,0,STEEL,WSTEEL,9);a=np.linspace(-1.1,1.1,6);T=[(np.sin(t)*.21,.88-.05*abs(t),-np.cos(t)*.21-.05) for t in a]
        [b.bar((np.sin(t)*.19,.45,-np.cos(t)*.19),q,.016,STEEL,WSTEEL,3) for t,q in zip(a,T)];[b.bar(p,q,.026,STEEL,WSTEEL,3) for p,q in zip(T[:-1],T[1:])];[b.bar((sx*.21,-.06,sz*.19),(sx*.13,.45,sz*.13),.022,STEEL,WSTEEL,3) for sx in(-1,1) for sz in(-1,1)]
def wset(b,x,z,rng,y=0,n=4):
    b.cyl(.42,.05,x,y+.70,z,STEEL,WSTEEL,14);b.lod or b.cyl(.41,.12,x,y+.60,z,STEEL,(.55,.57,.54),14,cap=False);b.cyl(.03,.7,x,y,z,STEEL,WSTEEL,5,cap=False);b.cyl(.2,.03,x,y,z,STEEL,WSTEEL,8)
    if b.lod: return
    if rng.random()<.6: b.cyl(.035,.11,x+.1,y+.75,z,PLASTER,(.03,.08,.35),7,r1=.045)
    for i in range(n): a=i*2*np.pi/n+rng.uniform(-.3,.3);d=rng.uniform(.68,.9);wire(b,x+np.sin(a)*d,z+np.cos(a)*d,np.degrees(a)+180+rng.uniform(-20,20),y)
def awning(b,x0,x1,y0,z0,y1,z1,cols,st=.32): # striped canvas from the wall down to its edge
    n=max(1,int((x1-x0)/st)) if not b.lod else 2;X=np.linspace(x0,x1,n+1)
    for i in range(n):
        c=cols[i%len(cols)];p,q,r,s=(X[i],y1,z1),(X[i+1],y1,z1),(X[i+1],y0,z0),(X[i],y0,z0);two(b,p,q,r,s,PLASTER,c,tuple(np.array(c)*.6));two(b,(X[i],y1-.22,z1+.01),(X[i+1],y1-.22,z1+.01),q,p,PLASTER,c)
def corr(b,x0,x1,y0,y1,z,col,ax=0): # corrugated sheet wall, front at z
    n=1 if b.lod else int((x1-x0)/.09);X=np.linspace(x0,x1,n+1);Z=z+(np.arange(n+1)%2)*.035;P=np.stack([np.c_[X,np.full(n+1,y0),Z],np.c_[X,np.full(n+1,y1),Z]]);b.grid(P,STEEL,col)
def net(b,x0,x1,z0,z1,y00,y01,y10,y11,col,rng,sag=.35): # shade net tied to four corners, slack in the middle
    n=9 if not b.lod else 3;u,v=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,n),indexing='ij');Y=(y00*(1-u)+y10*u)*(1-v)+(y01*(1-u)+y11*u)*v-sag*np.sin(u*np.pi)*np.sin(v*np.pi)*1.4+rng.normal(0,.025,u.shape)*(n>3);P=np.stack([x0+(x1-x0)*u,Y,z0+(z1-z0)*v],2);b.grid(P,PLASTER,tuple(np.array(col)*1.0),flip=True);b.grid(P,PLASTER,tuple(np.array(col)*1.5))
def poster(b,x,w,y0,y1,z,kind,rng,ground=(.66,.65,.62)): # printed flex sheet with rows of little cars or motorcycles, dishes, or plain bands of print
    b.box(w,y1-y0,.03,x,y0,z,PLASTER,ground,bottom=True)
    if b.lod: return
    if kind in('cars','bikes'):
        n=5;h=(y1-y0)/n
        for i in range(n):
            yy=y0+h*(i+.30);c=[(.05,.05,.05),(.35,.36,.37),(.45,.03,.02),(.06,.10,.06),(.10,.12,.2)][(i+int(x*3))%5];ww=w*.74
            if kind=='cars': b.box(ww,h*.22,.015,x,yy,z+.02,PLASTER,c,bottom=True);b.box(ww*.56,h*.20,.015,x-.02,yy+h*.22,z+.02,PLASTER,tuple(np.array(c)*.7),bottom=True)
            else: b.box(ww*.5,h*.2,.015,x,yy+h*.15,z+.02,PLASTER,[(.55,.05,.03),(.05,.12,.4),(.05,.05,.05)][i%3],bottom=True)
            for sx in(-1,1): a=np.linspace(0,2*np.pi,9);r=h*.13;C=np.c_[x+sx*ww*.29+np.cos(a)*r,yy+np.sin(a)*r,np.full(9,z+.032)];b.tri(np.stack([np.repeat(C[:1]*0+[[x+sx*ww*.29,yy,z+.032]],8,0),C[:-1],C[1:]],1),PLASTER,(.03,.03,.03))
    elif kind=='food':
        for i in range(int((y1-y0)/.5)):
            for j in range(max(1,int(w/.5))): a=np.linspace(0,2*np.pi,9);c=(x-w/2+.25+j*.5,y0+.25+i*.5);r=.17;C=np.c_[c[0]+np.cos(a)*r,c[1]+np.sin(a)*r,np.full(9,z+.022)];b.tri(np.stack([np.repeat([[c[0],c[1],z+.022]],8,0),C[:-1],C[1:]],1),PLASTER,[(.55,.32,.08),(.5,.14,.04),(.42,.36,.2),(.2,.3,.06)][rng.integers(4)])
    else:
        yy=y0+.12
        while yy<y1-.2: hh=rng.uniform(.05,.13);b.box(w*rng.uniform(.45,.86),hh,.012,x,yy,z+.02,PLASTER,[(.05,.05,.06),(.5,.04,.03),(.04,.12,.4),(.6,.42,.03)][rng.integers(4)],bottom=True);yy+=hh+rng.uniform(.07,.14)
def stool(b,x,z,col,y=0): # moulded stool
    if b.lod: return
    b.box(.30,.04,.30,x,y+.40,z,PLASTER,col,bottom=True);[b.bar((x+sx*.17,y-.04,z+sz*.17),(x+sx*.12,y+.41,z+sz*.12),.05,PLASTER,col,3) for sx in(-1,1) for sz in(-1,1)]
def planter(b,x,z,y,rng,t=True): b.box(1.0,.5,.95,x,y-.1,z,CONC,(.36,.31,.25));b.box(.8,.02,.75,x,y+.4,z,PLASTER,(.17,.10,.055));t and tree(b,x,z,rng.uniform(2.6,3.8),rng,False,y+.35,1.0)
def fruit(b,x0,x1,y,z,rng):
    if b.lod: return
    x=x0
    while x<x1:
        c=[(.75,.28,.02),(.62,.05,.03),(.62,.50,.05),(.20,.36,.05)][rng.integers(4)]
        for k in range(7): a=k*2.4;r=.02+.05*np.sqrt(k);b.lathe([(.005,0+y+.12*(k<2)),(.05,y+.05+.12*(k<2)),(.005,y+.10+.12*(k<2))],6,PLASTER,c,x+np.cos(a)*r*1.3,z+np.sin(a)*r*1.3)
        x+=.3
def interior(b,x0,x1,H,d,col,rng,z=0): # an open bay: back wall, sides, ceiling, shelves with goods
    b.quad((x0,0,z-d),(x1,0,z-d),(x1,H,z-d),(x0,H,z-d),PLASTER,col);b.quad((x0,0,z),(x0,0,z-d),(x0,H,z-d),(x0,H,z),PLASTER,tuple(np.array(col)*.8));b.quad((x1,0,z-d),(x1,0,z),(x1,H,z),(x1,H,z-d),PLASTER,tuple(np.array(col)*.8));b.quad((x0,H,z),(x0,H,z-d),(x1,H,z-d),(x1,H,z),PLASTER,(.2,.2,.19));b.quad((x0,.02,z),(x1,.02,z),(x1,.02,z-d),(x0,.02,z-d),PLASTER,(.24,.21,.18))
    if b.lod: return
    for y in(1.15,1.55,1.95): b.box(x1-x0-.3,.03,.28,(x0+x1)/2,y,z-d+.18,PLASTER,WOOD,bottom=True);bottles(b,x0+.25,x1-.25,y+.03,z-d+.2,rng,.12)
def road_row(name,p0,p1,D,items,plat,far=700,near=170): # shops in a line along the street. items: [width, function(b, x0, x1, rng, S-wide helpers)]
    a,c=np.array(p0,float),np.array(p1,float);l=min((shapely.LineString(e[8]) for e in E if e[2]==4),key=lambda l:l.distance(shapely.Point(*((a+c)/2))));pr=lambda p:np.array(l.interpolate(l.project(shapely.Point(*p))).coords[0]);qa,qc=pr(a),pr(c);t=(qc-qa)/np.hypot(*(qc-qa));n=np.array([t[1],-t[0]]);n=n if n@(a-qa)>0 else -n;o=qa+n*D;W=sum(i[0] for i in items);f=-n;ry=float(np.degrees(np.arctan2(f[0],f[1])));xd=np.array([np.cos(np.radians(ry)),-np.sin(np.radians(ry))]);o=o if xd@t>0 else o+t*W;mid=o+xd*W/2
    def F(lods):
        S=Site(name,mid[0],mid[1],None,far,near);wd=lambda x,z:mid+xd*x+f*z;gy=lambda x,z:dem(*wd(x,z))-S.y
        def sign(txt,x,z,y,w,h): p=wd(x,z);board(p[0],S.y+y,p[1],f[0],f[1],w,h,txt)
        def solid(x,z,w,d,h): S.solid(shapely.Polygon([wd(x+u*w/2,z+v*d/2) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]),h)
        for lod in(0,1):
            b=B(lod);rng=np.random.default_rng(7)
            with b.at(0,0,0,ry):
                x=-W/2
                for w,fn in items:
                    g=gy(x+w/2,0);H=dict(sign=(lambda t,xx,z,y,ww,h,g=g:sign(t,xx,z,y+g,ww,h)) if lod==0 else lambda *a:None,solid=solid if lod==0 else lambda *a:None,gy=lambda xx,zz,g=g:gy(xx,zz)-g)
                    with b.at(0,g,0):
                        if plat and fn not in(entry,bamboo): slab(b,w,plat[0],plat[1],x+w/2,plat[0]/2,[(.36,.33,.29),(.33,.30,.26),(.39,.35,.30)],.6)
                        fn(b,x,x+w,rng,H)
                    x+=w
            lods.append(b)
        return S
    wd=lambda x,z:mid+xd*x+f*z;ROWZ.append(shapely.Polygon([wd(-W/2-1,-6),wd(W/2+1,-6),wd(W/2+1,5),wd(-W/2-1,5)]));return F
ROWZ=[]
def shed(b,a,c,rng,H,h=2.9,d=4.2): # closed green tin shop
    m=(a+c)/2;w=c-a;b.box(w-.06,h,d,m,0,-d/2-.02,STEEL,SHG);corr(b,a+.05,c-.05,.05,h-.1,.0,SHG);b.box(w,.12,d+.8,m,h,-d/2+.1,STEEL,(.16,.15,.14),bottom=True);b.lod or b.box(.08,.10,.05,m,1.1,.05,STEEL,(.5,.45,.2));H['solid'](m,-d/2,w,d,h)
def rental(title,kinds=('cars','bikes'),ground=(.66,.65,.62)):
    def f(b,a,c,rng,H,h=2.95,d=4.2):
        m=(a+c)/2;w=c-a;pw=.95;b.box(w,h,d-.4,m,0,-d/2-.2,PLASTER,(.10,.16,.12));poster(b,a+pw/2+.02,pw,.1,2.3,.02,kinds[0],rng,ground);poster(b,c-pw/2-.02,pw,.1,2.3,.02,kinds[1],rng,ground);b.box(w-.04,.62,.05,m,2.32,.02,PLASTER,ground,bottom=True);H['sign'](title,m,.075,2.63,w-.3,.46);glazing(b,a+pw+.05,c-pw-.05,.05,2.3,-.0,2,(.45,.46,.47),(.045,.055,.06));b.box(w+.1,.1,d+.9,m,h+.02,-d/2+.15,STEEL,(.30,.27,.23),bottom=True);H['solid'](m,-d/2,w,d,h);stool(b,c-.6,.9,REDP)
    return f
def salam(b,a,c,rng,H,h=2.9,d=4.4): # red tea room
    m=(a+c)/2;w=c-a;b.box(w,h,.12,m,0,-d,PLASTER,REDP);interior(b,a+1.15,c-1.05,2.2,d-.2,(.12,.16,.12),rng);[b.box(q,h,d,x,0,-d/2,PLASTER,REDP) for q,x in((1.15,a+.575),(1.05,c-.525))];b.box(w,.75,d,m,2.2,-d/2,PLASTER,REDP,bottom=True);b.box(3.4,1.05,.08,m-.4,h,-.05,PLASTER,REDP,bottom=True);H['sign']('SALAM CAFE',m-.4,.03,h+.52,3.2,.72);H['sign']('सलाम कैफे हाउस',m,.03,2.58,w-.4,.5);H['sign']('राजवाड़ी स्पेशल चाय',a+.575,.03,1.62,1.05,.30)
    if not b.lod: poster(b,a+.575,.8,.35,1.3,.02,'food',rng,(.50,.05,.03));poster(b,c-.52,.75,.35,1.9,.02,'food',rng,(.50,.05,.03));[b.box(.03,2.1,.03,x,.05,-.1,STEEL,(.25,.25,.25)) for x in np.arange(a+1.3,c-1.1,.16)]
    H['solid'](m,-d/2,w,d,h)
def tinroof(b,a,c,z0,z1,y0,y1,rng): # uneven sheets of tin and thatch on poles
    n=int((c-a)/.85)+1
    for i in range(n): x=a-.2+i*.85;y=.04*(i%2)+rng.uniform(-.03,.03);col=[(.30,.27,.24),(.24,.17,.11),(.36,.33,.30),(.28,.22,.15)][rng.integers(4)];two(b,(x,y1+y,z1),(x+.92,y1+y,z1),(x+.92,y0+y,z0),(x,y0+y,z0),STEEL,col,(.10,.085,.07))
def baba(b,a,c,rng,H,h=2.75,d=5.2): # the thadi: a long grey counter under a low tin roof, stools and benches before it
    m=(a+c)/2;w=c-a;b.box(w,2.3,.08,m,0,-d,PLASTER,(.05,.13,.08));b.box(.08,2.4,d,a+.04,0,-d/2,STEEL,SHG);b.box(.08,2.4,d,c-.04,0,-d/2,PLASTER,(.42,.30,.10));tinroof(b,a,c,-d-.2,2.6,2.5,2.95,rng)
    for x in np.linspace(a+.1,c-.1,5): b.cyl(.05,2.85,x,0,2.3,STEEL,BAMB,5)
    b.bar((a-.2,2.86,2.35),(c+.2,2.80,2.35),.09,PLASTER,BAMB);b.bar((a-.6,2.62,2.75),(c+.2,2.70,2.6),.07,PLASTER,BAMB);b.box(w*.52,1.0,.75,m+.9,0,-1.2,STEEL,(.22,.225,.22));b.box(w*.54,.05,.9,m+.9,1.0,-1.2,STEEL,(.30,.31,.31));b.box(1.7,.9,.04,a+1.5,2.05,-.6,PLASTER,(.42,.05,.03),bottom=True)
    H['solid'](m+.9,-1.2,w*.52,.8,1.1);H['solid'](m,-d,w,.4,2.3);H['sign']('BABA KI THADI',a+1.5,-.56,2.5,1.6,.5)
    if b.lod: return
    x=a+2.9
    while x<c-1.3: b.cyl(.085,.24,x,1.06,-1.0,PLASTER,[(.55,.06,.05),(.62,.40,.06),(.55,.50,.42),(.10,.30,.10)][rng.integers(4)],8);x+=.28
    [b.box(w*.5,.03,.28,m+.9,y,-d+.3,PLASTER,WOOD,bottom=True) for y in(1.1,1.5,1.9)];[bottles(b,m-1,m+2.8,y+.03,-d+.3,rng,.13) for y in(1.1,1.5,1.9)];[packets(b,a+3+i*.3,1.65,2.45,-1.0,rng) for i in range(int(w*.45/.3))]
    b.lathe([(.17,1.05),(.21,1.15),(.17,1.3),(.05,1.36)],10,STEEL,(.55,.55,.55),c-1.2,-1.2);gas(b,c-.6,-.9);cooler(b,c-.7,-d+.6);[stool(b,a+.7+i*.62,.5+(i%2)*.7,[REDP,(.55,.62,.03),(.45,.03,.05)][i%3]) for i in range(5)];[chair(b,m+1.2+i*.8,.9,180+rng.uniform(-30,30),RD) for i in range(3)];b.cyl(.28,.85,a+2.9,0,1.6,PLASTER,(.03,.08,.36),12);rope(b,(a,2.8,2.4),(c,2.8,2.4),.18,.4)
def menu(b,a,c,rng,H): # narrow black board between two shops
    b.box(c-a,2.75,.5,(a+c)/2,0,-.3,PLASTER,(.03,.03,.03));H['sign']('MELT IN THE MOUTH',(a+c)/2,-.02,2.45,c-a-.06,.22);poster(b,(a+c)/2,c-a-.2,.3,2.2,-.04,'text',rng,(.05,.05,.05));H['solid']((a+c)/2,-1,c-a,2,2.7)
def entry(b,a,c,rng,H): # paved way in, green net on both sides
    slab(b,c-a,8,.06,(a+c)/2,-1,[(.42,.35,.26),(.38,.32,.24)],.7);[b.bar((x,0,z),(x,2.3,z),.07,PLASTER,BAMB) for x in(a,c) for z in(-5,-2,1)]
    for x in(a,c): P=np.stack([np.stack([np.full(7,x)+rng.normal(0,.04,7),np.full(7,y),np.linspace(-5,1 if x==a else -2,7)],1) for y in(.05,1.0,1.95)]);b.grid(P,PLASTER,NET);b.grid(P,PLASTER,NET,flip=True)
def bamboo(b,a,c,rng,H): # split cane fence with the banner, a tall standee at its end
    n=int((c-a)/.055) if not b.lod else 8
    for i in range(n): x=a+(i+.5)*(c-a)/n;b.box((c-a)/n*.92,1.75+rng.uniform(-.12,.16),.05,x,-.05,rng.uniform(-.03,.03),PLASTER,tuple(np.array((.17,.115,.065))*rng.uniform(.6,1.45)))
    b.box(3.5,.72,.03,a+1.95,1.25,.08,PLASTER,(.66,.63,.58),bottom=True);H['sign']('बाबा की थड़ी  BABA KI THADI',a+1.95,.11,1.63,3.4,.5);b.box(1.15,2.7,.08,a-.35,0,.7,PLASTER,(.10,.32,.45));b.box(1.15,.62,.09,a-.35,0,.7,PLASTER,(.05,.04,.035));H['sign']('BABA KI THADI',a-.35,.76,.32,1.05,.34);b.lod or (b.box(.7,1.2,.02,a-.35,.8,.75,PLASTER,(.12,.30,.12),bottom=True),b.box(.9,.3,.02,a-.35,2.2,.75,PLASTER,(.62,.55,.12),bottom=True));H['solid']((a+c)/2,0,c-a,.3,1.8)
def thela(b,x,z,ry,rng,H,y=0): # Baba's hand cart: steel top, glass sides, red print, spoked wheels
    with b.at(x,y,z,ry):
        b.box(2.0,.8,1.05,0,.72,0,PLASTER,(.30,.035,.025),bottom=True);b.box(2.06,.05,1.1,0,1.52,0,STEEL,(.5,.5,.5));[b.bar((sx*.98,1.5,sz*.5),(sx*.98,2.25,sz*.5),.05,STEEL,(.5,.5,.5)) for sx in(-1,1) for sz in(-1,1)];b.box(2.3,.32,1.35,0,2.25,0,PLASTER,(.34,.035,.02),bottom=True);b.box(1.5,.45,.8,-.1,1.57,0,GLASS,(.10,.11,.11))
        if not b.lod:
            for zz in(-.56,.56):
                for xx in(-.62,.62): a=np.arange(15)/14*2*np.pi;f=lambda r:np.stack([xx+r*np.cos(a),.36+r*np.sin(a),0*a+zz],1);b.grid(np.stack([f(.36),f(.31)]),PLASTER,(.03,.03,.03));b.grid(np.stack([f(.36),f(.31)]),PLASTER,(.03,.03,.03),flip=True);[b.bar((xx-.32*np.cos(t),.36-.32*np.sin(t),zz),(xx+.32*np.cos(t),.36+.32*np.sin(t),zz),.02,STEEL,(.4,.4,.4),3) for t in np.arange(6)*np.pi/6]
def juice(b,x,z,ry,rng,H,y=0): # sugar cane press on its little frame: orange board, green and yellow rails, a heap of cane
    with b.at(x,y,z,ry):
        G=(.05,.16,.05);O=(.62,.30,.02);b.box(3.2,.12,1.7,0,.62,0,STEEL,G,bottom=True);[b.box(.07,1.75,.07,sx*1.55,.7,sz*.8,STEEL,G if sz>0 else O) for sx in(-1,0,1) for sz in(-1,1)];b.box(3.5,.36,1.95,0,2.42,0,PLASTER,O,bottom=True);b.box(3.4,.10,1.85,0,2.78,0,PLASTER,(.35,.12,.02));H['sign']('गन्ने का ताज़ा जूस',x,z+1.0,y+2.60,3.0,.32) if ry==0 else None;b.box(3.2,.06,.05,0,1.3,.82,STEEL,O);b.box(3.2,.06,.05,0,1.05,.82,STEEL,G);b.box(.8,.9,.7,.2,.72,-.1,STEEL,(.12,.14,.10))
        if not b.lod:
            for sx in(-1.1,1.1):
                for sz in(-.75,.75):
                    with b.at(sx,.32,sz,90): a=np.arange(13)/12*2*np.pi;C=np.stack([0*a+(.1 if sz>0 else .1),.32*np.sin(a),.32*np.cos(a)],1);b.grid(np.stack([C*[-1,1,1],C]),PLASTER,(.02,.02,.02),flip=True);b.tri(np.stack([np.repeat([[-.1,0,0]],12,0),C[1:]*[-1,.99,.99],C[:-1]*[-1,.99,.99]],1),PLASTER,(.45,.30,.03));b.tri(np.stack([np.repeat([[.1,0,0]],12,0),C[:-1],C[1:]],1),PLASTER,(.45,.30,.03))
            with b.at(.2,1.17,.28): [b.lathe([(.001,-.0),(.2,0),(.2,.10),(.001,.10)],12,STEEL,(.55,.45,.2),0,0)]
            for i in range(46): p=np.array([-1.5+rng.uniform(-.25,.1),.75+rng.uniform(0,.45),rng.uniform(-.55,.55)]);b.bar(p,p+[1.35+rng.uniform(-.2,.35),rng.uniform(.0,.12),rng.uniform(-.12,.12)],.035,PLASTER,[(.36,.34,.08),(.28,.30,.07),(.42,.30,.12)][i%3],4)
            b.cyl(.16,.5,1.25,.74,.35,PLASTER,(.05,.42,.30),10,r1=.2);b.cyl(.05,.12,.75,1.65,.3,PLASTER,(.6,.55,.3),7)
    H['solid'](x,z,3.4,1.9,2.4)
def mangal(b,a,c,rng,H,h=2.75,d=4.6): # Mangal Chai Ghar: red front, striped awning, tea counter and the green net beside it
    m=(a+c)/2;w=c-a;b.box(w,h,.1,m,0,-d,PLASTER,REDP);interior(b,a+.2,c-.5,2.35,d-.2,(.40,.10,.05),rng);b.box(.2,h,d,a+.1,0,-d/2,PLASTER,(.05,.14,.08));b.box(.5,h,d,c-.25,0,-d/2,PLASTER,REDP);b.box(w,.45,d,m,2.35,-d/2,PLASTER,REDP,bottom=True);b.box(w*.74,1.0,.08,m+.35,h+.05,-.1,PLASTER,REDP,bottom=True);b.lod or b.box(w*.74+.1,.07,.1,m+.35,h+1.05,-.1,PLASTER,(.6,.42,.05),bottom=True);H['sign']('मंगल चाय घर',m+.35,-.02,h+.52,w*.70,.86);awning(b,a+.1,c-.5,2.75,.0,2.28,1.7,[(.66,.30,.12),(.62,.55,.42)]);b.box(1.6,.95,.65,c-1.5,0,-.4,PLASTER,(.42,.30,.12));b.box(1.7,.05,.75,c-1.5,.95,-.4,STEEL,(.5,.5,.5));b.box(1.5,.42,.6,c-1.5,1.0,-.42,GLASS,(.10,.10,.08))
    H['solid'](m,-d/2-.3,w,d,h);net(b,a-4.4,a+.6,-1.6,4.6,2.7,3.05,2.75,2.45,NET,rng,.5);[b.bar((x,0,z),(x+dx,y,z),.075,PLASTER,BAMB) for x,z,y,dx in((a-4.3,4.5,3.15,.1),(a+.5,4.5,2.6,-.1),(a-4.3,-1.5,2.8,0))]
    slab(b,4.6,5.2,.10,a-2.1,1.8,[(.10,.22,.17),(.12,.25,.19)],.6)
    if b.lod: return
    b.cyl(.13,.5,c-.95,0,.7,PLASTER,(.03,.10,.42),10,r1=.16);poster(b,a+.55,.7,.5,2.1,.03,'text',rng,(.62,.50,.12));poster(b,c-.25,.42,.4,2.2,.02,'food',rng,(.55,.05,.03));[stool(b,a+.9+i*.55,1.6+(i%2)*.75,(.03,.10,.42)) for i in range(5)];[stool(b,a-3.2+i*.8,2.2+(i%2),(.45,.45,.43)) for i in range(4)];b.lathe([(.15,1.0),(.17,1.08),(.13,1.2),(.04,1.25)],10,STEEL,(.5,.5,.5),c-2.7,-.4);b.lathe([(.18,.95),(.24,1.1),(.24,1.14)],10,STEEL,(.35,.35,.35),c-3.1,-.5);gas(b,a+.6,-.8)
def poswal(b,a,c,rng,H,h=2.7,d=4.4): # juice corner
    m=(a+c)/2;w=c-a;b.box(w,h,.1,m,0,-d,PLASTER,REDP);interior(b,a+.75,c-.6,2.3,d-.2,(.34,.10,.06),rng);b.box(.75,h,d,a+.375,0,-d/2,PLASTER,(.58,.45,.10));b.box(.6,h,d,c-.3,0,-d/2,PLASTER,(.62,.58,.52));b.box(w,.4,d,m,2.3,-d/2,PLASTER,REDP,bottom=True);b.box(2.6,.95,.08,m,h+.05,-.1,PLASTER,(.03,.028,.03),bottom=True);H['sign']('R. L. POSWAL',m+.15,-.03,h+.70,2.1,.36);H['sign']('JUICE CORNER',m+.15,-.03,h+.32,2.2,.36);awning(b,a+.1,c-.1,2.62,.0,2.25,1.35,[(.60,.05,.03),(.08,.30,.06),(.60,.05,.03),(.62,.55,.10)]);b.box(w-1.5,.95,.7,m,0,-.1,PLASTER,(.52,.06,.04));b.box(w-1.4,.05,.8,m,.95,-.1,STEEL,(.5,.5,.5));H['solid'](m,-d/2,w,d,h)
    if not b.lod: fruit(b,a+1.0,c-.9,1.02,-.1,rng);fruit(b,a+1.0,c-.9,1.02,.12,rng);poster(b,a+.375,.68,.3,2.2,.02,'text',rng,(.60,.48,.08));poster(b,c-.3,.52,.3,2.2,.02,'food',rng,(.55,.05,.03));b.cyl(.2,.55,c-.5,0,.9,PLASTER,(.02,.07,.35),10,r1=.23);[b.lathe([(.06,1.0),(.09,1.05),(.08,1.3),(.09,1.32)],8,PLASTER,(.5,.12,.04),a+1.0+i*.25,-.45) for i in range(3)]
def shutt(title,col=SHG,bill=None):
    def f(b,a,c,rng,H,h=2.85,d=4.2):
        m=(a+c)/2;w=c-a;b.box(w,h,d,m,0,-d/2-.03,PLASTER,(.34,.31,.27));shut(b,m,.05,w-.5,2.3,.0,col);b.box(w,.12,d+.9,m,h,-d/2+.2,STEEL,(.24,.21,.18),bottom=True)
        if title: b.box(w-.2,.46,.05,m,2.38,.02,PLASTER,(.05,.055,.06),bottom=True);H['sign'](title,m,.07,2.61,w-.35,.4)
        if bill: poster(b,c-.3,.55,.2,2.3,.05,bill,rng)
        H['solid'](m,-d/2,w,d,h)
    return f
def openshed(b,a,c,rng,H,h=2.8,d=4.2):
    m=(a+c)/2;w=c-a;b.box(w,h,.08,m,0,-d,STEEL,SHG);interior(b,a+.05,c-.05,2.4,d-.1,(.05,.12,.08),rng);b.box(w,.12,d+.4,m,2.45,-d/2+.1,STEEL,(.2,.18,.15),bottom=True);b.box(w*.6,.95,.6,m,0,-.6,PLASTER,(.30,.24,.18));net(b,a-.6,c+.6,.2,4.2,2.5,2.6,2.5,2.35,(.30,.40,.02),rng,.3);[b.bar((x,0,4.1),(x,2.55,4.1),.07,PLASTER,BAMB) for x in(a-.5,c+.5)];H['solid'](m,-d/2,w,d,h);b.lod or [stool(b,a+.6+i*.7,1.6+(i%2)*.6,[REDP,(.55,.62,.03)][i%2]) for i in range(4)]
def gatebay(b,a,c,rng,H): # the way into the garden: a plain wall end, black iron leaves standing open
    b.box(1.6,1.9,.22,c-.8,0,-1.5,PLASTER,(.36,.29,.21));H['solid'](c-.8,-1.5,1.6,.3,1.9)
def carts(): # what stands on the sand before Baba's
    def F(lods):
        o=np.array([-93.2,-81.6]);l=min((shapely.LineString(e[8]) for e in E if e[2]==4),key=lambda l:l.distance(shapely.Point(*o)));q=np.array(l.interpolate(l.project(shapely.Point(*o))).coords[0]);f=(q-o)/np.hypot(*(q-o));o=q-f*11.2;ry=float(np.degrees(np.arctan2(f[0],f[1])));xd=np.array([np.cos(np.radians(ry)),-np.sin(np.radians(ry))]);S=Site('Sugar cane juice',o[0],o[1],None,500,150)
        for lod in(0,1):
            b=B(lod);rng=np.random.default_rng(3);wd=lambda x,z:o+xd*x+f*z
            H=dict(sign=(lambda t,x,z,y,w,h:board(*(lambda p:(p[0],S.y+y,p[1]))(wd(x,z)),f[0],f[1],w,h,t)) if lod==0 else lambda *a:None,solid=(lambda x,z,w,d,h:S.solid(shapely.Polygon([wd(x+u*w/2,z+v*d/2) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]),h)) if lod==0 else lambda *a:None)
            with b.at(0,0,0,ry):
                juice(b,0,0,0,rng,H,dem(*wd(0,0))-S.y);y=dem(*wd(5.4,.2))-S.y;thela(b,5.4,.2,0,rng,H,y);H['solid'](5.4,.2,2.2,1.2,2.4);H['sign']('बाबा की थड़ी',5.4,.75,y+1.15,1.9,.5);H['sign']('BABA KI THADI',5.4,.72,y+2.41,2.1,.26);b.bar((3.4,0,-1.2),(3.4,3.2,-1.2),.07,PLASTER,BAMB);b.box(1.7,.72,.05,3.4,3.0,-1.15,PLASTER,(.025,.022,.02),bottom=True);H['sign']('BABA THADI',3.4,-1.10,3.36,1.6,.55)
            lods.append(b)
        ROWZ.append(shapely.Point(*o).buffer(7));return S
    return F
def spray(b,p,n,l,w,cols,rng,up=1.0): # arching blades from one root, as pampas and lemon grass grow
    a=rng.uniform(0,6.28,n);L=l*rng.uniform(.6,1.15,n);t=rng.uniform(.15,.75,n)/up;d=np.stack([np.sin(a),0*a,np.cos(a)],1);s=np.stack([np.cos(a),0*a,-np.sin(a)],1)*w;o=np.array(p)+d*.06;m=o+d*(L*t*.45)[:,None]+np.array([0,1,0])*(L*.62)[:,None];e=o+d*(L*t*1.15)[:,None]+np.array([0,1,0])*(L*(1-.35*t))[:,None];c=np.array(cols)[rng.integers(len(cols),size=n)]*rng.uniform(.7,1.3,(n,1));T=np.concatenate([np.stack([o-s,o+s,m+s*.8],1),np.stack([o-s,m+s*.8,m-s*.8],1),np.stack([m-s*.8,m+s*.8,e],1)]);C=np.concatenate([c*.7,c*.85,c*1.1]);N=np.broadcast_to(np.array([0,.8,0])+np.repeat(np.concatenate([d,d,d])[:,None],3,1)*.6,T.shape);b.tri(T,PLASTER,C,N);b.tri(T[:,::-1],PLASTER,C,N)
def bloom(b,x,y,z,r,h,flower,rng,n=90,leaf=(.045,.11,.022)): # loose bush, flowers toward the outside
    n=n if not b.lod else 14;v=rng.normal(size=(n,3));v/=np.linalg.norm(v,axis=1)[:,None];v[:,1]=np.abs(v[:,1]);p=np.array([x,y+h*.35,z])+v*[r,h*.65,r]*rng.uniform(.4,1.05,(n,1));s=(.13 if not b.lod else .4)*rng.uniform(.7,1.4,(n,1));e=rng.normal(size=(n,3));e/=np.linalg.norm(e,axis=1)[:,None];g=np.cross(v,e);g/=np.linalg.norm(g,axis=1)[:,None]+1e-6;q=[p-e*s,p-g*s*.55,p+e*s,p+g*s*.55];T=np.concatenate([np.stack([q[0],q[1],q[2]],1),np.stack([q[0],q[2],q[3]],1)]);fl=(rng.random(n)<.42)[:,None] if flower else np.zeros((n,1),bool);c=np.where(fl,np.array(flower or leaf)*rng.uniform(.75,1.2,(n,1)),np.array(leaf)*rng.uniform(.6,1.7,(n,1)));C=np.concatenate([c,c]);N=np.repeat(np.concatenate([v,v])[:,None],3,1);b.tri(T,PLASTER,C,N);b.tri(T[:,::-1],PLASTER,C,N);b.lod or [b.bar((x,y-.1,z),tuple(np.array([x,y+h*.35,z])+v[i]*[r*.7,h*.5,r*.7]),.025,PLASTER,(.12,.08,.05),3) for i in range(6)]
def rockm(b,x,y,z,r,rng,col=(.36,.25,.16)):
    p=rng.normal(size=(12,3));p/=np.linalg.norm(p,axis=1)[:,None];p=p*[1,.62,.85]*rng.uniform(.75,1.1,(12,1))*r;from scipy.spatial import ConvexHull;h=ConvexHull(p);T=p[h.simplices];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);T[np.sum(n*T.mean(1),1)<0]=T[np.sum(n*T.mean(1),1)<0][:,::-1];b.tri(T+[x,y+r*.25,z],CONC,np.array(col)*rng.uniform(.8,1.2,(len(T),1)))
def hoop(b,x,y,z,ry): # tall black hoop lamp
    with b.at(x,y,z,ry): a=np.linspace(np.pi,0,9);C=[(0,-.2,0)]+[(.32+.32*np.cos(t),3.1+.32*np.sin(t),0) for t in a]+[(.64,2.85,0)];[b.bar(p,q,.05,STEEL,BLK,5) for p,q in zip(C[:-1],C[1:])];b.lathe([(.03,2.88),(.06,2.82),(.17,2.62),(.15,2.62)],10,STEEL,BLK,.64,0);b.cyl(.09,.06,.64,2.60,0,PLASTER,(.95,.80,.50),8)
def garden(lods):
    o=np.array(WG_O);ry=WG_RY;c,s=np.cos(np.radians(ry)),np.sin(np.radians(ry));ax,az=np.array([c,-s]),np.array([s,c]);S=Site('Wild Garden',o[0],o[1],None,750,170);wd=lambda a,b_:o+ax*a+az*b_;gy=lambda a,b_:dem(*wd(a,b_))-S.y;G=shapely.Polygon(WG_POLY);lc=lambda p:((p[0]-o[0])*ax[0]+(p[1]-o[1])*ax[1],(p[0]-o[0])*az[0]+(p[1]-o[1])*az[1])
    def sign(t,a,z,y,w,h,f=1): p=wd(a,z);board(p[0],S.y+y,p[1],az[0]*f,az[1]*f,w,h,t)
    def solid(a,z,w,d,h): S.solid(shapely.Polygon([wd(a+u*w/2,z+v*d/2) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]),h)
    paths=shapely.union_all([shapely.LineString(P).buffer(w,cap_style=1) for P,w in WG_PATHS]+[shapely.Polygon(WG_PLAZA)])
    BL=[(-8.5,-19.8,22.4,14),(11,-21.4,14.5,13.6),(26.2,-19.9,13.8,14)] # middle, size of the three white sheds
    for l in(0,1):
        b=B(l);rng=np.random.default_rng(11)
        with b.at(0,0,0,ry):
            for i,(a,z,w,d) in enumerate(BL):
                y=gy(a,z+d/2)-.05;h=4.1
                with b.at(0,y,0):
                    b.box(w,h,d,a,-.4,z,PLASTER,[(.60,.60,.56),(.64,.63,.60),(.52,.57,.60)][i]);R=np.array([(-w/2-.3,h-.45,d/2+.3),(w/2+.3,h-.45,d/2+.3),(w/2+.3,h+.55,0),(-w/2-.3,h+.55,0)])+[a,0,z];b.quad(*R,STEEL,(.58,.60,.61));b.quad(*(np.array([(w/2+.3,h-.45,-d/2-.3),(-w/2-.3,h-.45,-d/2-.3),(-w/2-.3,h+.55,0),(w/2+.3,h+.55,0)])+[a,0,z]),STEEL,(.56,.58,.59));[b.tri([[(a+q*w/2,h-.4,z+d/2),(a+q*w/2,h-.4,z-d/2),(a+q*w/2,h+.5,z)][::q]],PLASTER,PALE) for q in(-1,1)]
                    l or [b.box(.05,.05,d/2+.2,x,h+.05,z+d/4+.1,STEEL,(.5,.52,.53)) for x in()]
                if l==0: solid(a,z,w,d,h)
            FR=-12.8 # the front of the long shed
            def shop(a0,a1,zf,col,title,ts,glass=True,sg=None,tc=None):
                m=(a0+a1)/2;w=a1-a0;y=gy(m,zf)-.05
                with b.at(0,y,0):
                    b.box(w,3.5,.14,m,0,zf+.07,PLASTER,col);b.box(w-.1,1.05,.06,m,2.45,zf+.16,PLASTER,tc or col,bottom=True);glazing(b,a0+.35,a1-.35,.1,2.3,zf+.17,3,sg or (.45,.03,.02),(.05,.055,.055),mid=.95) if glass else None
                if l==0 and title: sign(title,m,zf+.20,y+2.98,min(w-.5,ts*len(title)*.62),ts)
                return y
            def porch(a0,a1,zf,dp,y,posts=WSTEEL,roof=(.58,.60,.60),hh=3.15): # tin roof on posts before a shop, bulbs along the edge
                b.quad((a0,hh-.15,zf+dp),(a1,hh-.15,zf+dp),(a1,hh+.35,zf),(a0,hh+.35,zf),STEEL,roof) if False else None
                with b.at(0,y,0):
                    two(b,(a0,hh-.1,zf+dp),(a1,hh-.1,zf+dp),(a1,hh+.45,zf),(a0,hh+.45,zf),STEEL,roof,(.42,.42,.40));n=max(2,int((a1-a0)/4.2));[b.box(.2,hh,.2,x,-.3,zf+dp-.2,PLASTER,posts) for x in np.linspace(a0+.15,a1-.15,n+1)];b.box(a1-a0,.16,.08,(a0+a1)/2,hh-.24,zf+dp-.15,STEEL,posts,bottom=True);slab(b,a1-a0,dp+.8,.14,(a0+a1)/2,zf+dp/2+.4,[(.36,.33,.29),(.33,.30,.27),(.40,.36,.31)],.6);rope(b,(a0,hh-.25,zf+dp-.05),(a1,hh-.25,zf+dp-.05),.12,.45);rope(b,(a0,hh-.05,zf+dp*.5),(a1,hh-.05,zf+dp*.5),.10,.6)
            y=shop(-19.7,-14.9,FR,(.55,.025,.02),'BURRELS',.86,sg=(.55,.03,.02));l or sign('House of Burritos and Falafels',-17.3,FR+.21,y+2.58,3.2,.24)
            y1=shop(-14.9,-9.2,FR,(.05,.055,.06),'EGG DEE',.72,False,tc=(.03,.03,.035));l or sign('SANJAY RESTAURANT',-12.05,FR+.22,y1+2.55,4.2,.34)
            with b.at(0,y1,0): interior(b,-14.6,-9.5,2.35,.6,(.52,.46,.20),rng,FR+.72);b.box(4.9,1.05,.6,-12.05,0,FR+.45,PLASTER,(.55,.36,.20));l or [b.lathe([(.01,2.22),(.13,2.34),(.15,2.45),(.10,2.62),(.01,2.70)],9,PLASTER,(.85,.62,.03),-14.4+i*.52,FR+.95) for i in range(10)]
            y=shop(-9.2,-5.4,FR,(.015,.10,.06),'THE FEAST',.62,sg=(.03,.12,.07));l or sign('CAFE CORNERSTONE',-7.3,FR+.21,y+2.57,2.6,.24);porch(-20.2,-5.6,FR,4.0,y)
            # Nothing Before Coffee: pale green wall, long black board, white steel pergola under green sheet with hanging pots
            a0,a1=-5.4,3.6;y=gy(-1,FR)-.05
            with b.at(0,y,0):
                b.box(a1-a0,3.75,.16,(a0+a1)/2,0,FR+.08,PLASTER,MINT);b.box(5.2,.72,.16,-1.4,2.55,FR+.22,PLASTER,(.012,.014,.017),bottom=True);glazing(b,-4.9,-3.75,.05,2.15,FR+.20,1,(.62,.63,.60),(.035,.045,.045));glazing(b,-2.7,.25,.85,2.15,FR+.20,2,(.62,.63,.60),(.035,.045,.045));glazing(b,1.7,3.1,.15,2.15,FR+.20,1,(.62,.63,.60),(.035,.045,.045));slab(b,a1-a0+.4,6.9,.12,(a0+a1)/2,FR+3.45,[(.42,.40,.36),(.39,.37,.33),(.45,.42,.38)],.6);dp=6.4;hh=3.5;FRM=(.62,.70,.60)
                for i,x in enumerate(np.linspace(a0,a1,4)): b.box(.24,hh,.24,x,-.3,FR+dp,PLASTER,WSTEEL);b.box(.12,.2,dp,x,hh-.2,FR+dp/2,STEEL,FRM,bottom=True)
                for z in np.linspace(FR+.2,FR+dp+.25,9): b.box(a1-a0+.6,.1,.08,(a0+a1)/2,hh,z,STEEL,FRM,bottom=True)
                two(b,(a0-.35,hh+.12,FR+dp+.4),(a1+.35,hh+.12,FR+dp+.4),(a1+.35,hh+.3,FR),(a0-.35,hh+.3,FR),GLASS if False else PLASTER,(.05,.30,.23),(.14,.66,.52))
                if not l:
                    [b.bar((x,hh-.05,z),(x,hh-.6,z),.012,PLASTER,(.03,.03,.03),3) or b.lathe([(.10,hh-.98),(.19,hh-.85),(.21,hh-.62),(.19,hh-.62)],10,PLASTER,(.74,.74,.70),x,z) or spray(b,(x,hh-.66,z),16,.45,.018,[(.05,.13,.03),(.16,.09,.05)],rng,.45) for x,z in((-4.9,FR+1.7),(2.0,FR+1.7),(-4.4,FR+4.9),(3.0,FR+4.6),(-1.4,FR+5.9))]
                    [rope(b,(a0,hh-.12,z),(a1,hh-.12,z),.14,.7) for z in(FR+1,FR+3.4,FR+5.8)];b.box(.75,1.35,.06,-5.05,.12,FR+1.2,PLASTER,(.015,.07,.045));poster(b,-5.05,.6,.45,1.4,FR+1.24,'text',rng,(.02,.09,.06));[wset(b,x,FR+z,rng,.12) for x,z in((-3.6,2.7),(-1.1,3.4),(1.5,2.5),(-3.3,5.2),(.2,5.6),(2.6,4.8))];pot(b,-5.3,FR+2.2,rng,.12,1.3,(.70,.70,.66));pot(b,3.3,FR+.8,rng,.12,1.3,(.70,.70,.66))
                    poster(b,-4.3,.5,1.35,1.95,FR+.24,'food',rng,(.55,.12,.05));poster(b,-1.95,.45,1.3,1.95,FR+.24,'text',rng);poster(b,-.55,.5,1.2,1.85,FR+.24,'food',rng,(.45,.05,.03))
            if l==0: sign('~ NOTHING BEFORE COFFEE ~',-1.4,FR+.32,y+2.91,5.0,.60);sign('brewing stories',-3.2,FR+.20,y+1.75,.95,.30)
            Z2=-14.55;y=shop(4.2,10.6,Z2,(.09,.08,.075),'BREW & FLAME',.62,sg=(.30,.16,.06));y=shop(10.6,17.6,Z2,(.56,.42,.22),'THE BELGIAN WAFFLE',.50,sg=(.20,.10,.04),tc=(.62,.46,.08));porch(4.2,17.8,Z2,3.8,y,WOOD,(.40,.36,.30))
            Z3=-12.85;y=shop(19.6,26.4,Z3,(.56,.62,.66),None,.5,False)
            with b.at(0,y,0):
                glazing(b,22.6,26,.1,2.3,Z3+.17,2,WOOD,(.05,.055,.055));a_=np.linspace(0,2*np.pi,25);C=np.c_[21+np.cos(a_)*.78,2.55+np.sin(a_)*.78,np.full(25,Z3+.24)];b.tri(np.stack([np.repeat([[21,2.55,Z3+.24]],24,0),C[:-1],C[1:]],1),PLASTER,(.66,.63,.56));b.cyl(.0,.0,0,0,0) if False else None;bloom(b,20.2,0,Z3+.9,.8,1.9,(.60,.05,.34),rng,130);bloom(b,21.6,0,Z3+.8,.6,1.2,(.60,.05,.34),rng,70)
            l or (sign('THE OTHER SIDE',21,Z3+.26,y+2.62,1.3,.24),sign('cafe',21,Z3+.26,y+2.32,.5,.2));y=shop(26.4,32.9,Z3,(.62,.44,.40),'BUNK & BREW',.60,sg=(.4,.25,.2));porch(22.4,33,Z3,3.8,y)
            # the white hut by the road side
            p=lc((-74.6,-59.5));ha=float(np.degrees(np.arctan2(-.887,.462)))-ry+180
            with b.at(p[0],gy(*p),p[1],ha):
                b.box(9.5,3.0,3.4,0,-.3,0,PLASTER,(.66,.64,.60));b.quad((-5,2.75,2.3),(5,2.75,2.3),(5,3.1,-2),(-5,3.1,-2),STEEL,(.60,.61,.60));b.quad((-5,2.72,-2),(5,2.72,-2),(5,2.70,2.3),(-5,2.70,2.3),STEEL,(.3,.3,.29));glazing(b,-4.2,-1.2,1.0,2.2,1.72,2,(.30,.16,.07));b.box(3.1,.08,.5,-2.7,.95,1.9,PLASTER,WOOD);glazing(b,1.2,4.2,.1,2.2,1.72,2,(.30,.16,.07));b.box(8.8,.5,.06,0,2.25,1.78,PLASTER,(.40,.22,.05),bottom=True)
            h_=np.radians(ha+ry);q=np.array((-74.6,-59.5))+np.array([np.sin(h_),np.cos(h_)])*1.86
            if l==0: board(q[0],S.y+gy(*p)+2.5,q[1],np.sin(h_),np.cos(h_),4.6,.42,'THAGGU KE SAMOSE');S.solid(shapely.Polygon([np.array((-74.6,-59.5))+np.array([np.cos(h_),-np.sin(h_)])*u*4.8+np.array([np.sin(h_),np.cos(h_)])*v*1.7 for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]),3)
            # thatched round seat, with a ring of benches
            p=lc((-48.6,-72.6));y=gy(*p)
            with b.at(p[0],y,p[1]):
                b.lathe([(4.2,-.3),(4.2,.12),(.01,.13)],20,CONC,(.42,.37,.30));[b.cyl(.08,2.5,np.sin(t)*3.3,.1,np.cos(t)*3.3,PLASTER,BAMB,6) for t in np.arange(8)*np.pi/4];n=24 if not l else 12
                for r0,y0,r1,y1 in((4.3,2.3,2.4,3.35),(2.7,3.15,.05,4.5)):
                    for k in range(n*2 if not l else n): t0,t1=[(k+e)*2*np.pi/(n*2 if not l else n) for e in(0,1.15)];c0=tuple(np.array((.26,.19,.10))*rng.uniform(.6,1.4));e=rng.uniform(-.1,.12);P=[(np.sin(t0)*(r0+e),y0-e*.4,np.cos(t0)*(r0+e)),(np.sin(t1)*(r0+e),y0-e*.4,np.cos(t1)*(r0+e)),(np.sin(t1)*r1,y1,np.cos(t1)*r1),(np.sin(t0)*r1,y1,np.cos(t0)*r1)];two(b,*P,PLASTER,c0,(.12,.09,.05))
                [wset(b,np.sin(t)*1.9,np.cos(t)*1.9,rng,.13,3) for t in(0,2.1,4.2)]
            # flagstones, no two alike
            P_=paths.intersection(G.buffer(4));mp=shapely.MultiPoint([(rng.uniform(P_.bounds[0],P_.bounds[2]),rng.uniform(P_.bounds[1],P_.bounds[3])) for _ in range(int((P_.bounds[2]-P_.bounds[0])*(P_.bounds[3]-P_.bounds[1])/(.62 if not l else 3.2)))])
            for q in shapely.get_parts(shapely.voronoi_polygons(mp)):
                q=q.intersection(P_)
                if q.is_empty or q.geom_type!='Polygon' or q.area<.08: continue
                q=q.buffer(-.045,join_style=2).simplify(.03)
                if q.is_empty or q.geom_type!='Polygon' or q.area<.05: continue
                R=np.array([lc(t) for t in q.exterior.coords[:-1]]);yy=gy(*R.mean(0));cc=tuple(np.array(STN[rng.integers(5)])*rng.uniform(.82,1.18));b.prism(R,yy-.03,yy+.045,PLASTER,cc,wall=not l)
            # beds: blades, bushes, flowers and stones wherever no one walks
            free=G.buffer(-.8).difference(shapely.union_all([P_.buffer(.45)]+[shapely.Point(-48.6,-72.6).buffer(4.6),shapely.Point(-74.6,-59.5).buffer(6),shapely.Polygon([wd(*t) for t in((-21,-14),(19,-14),(19,-5.2),(-21,-7.4))]),shapely.Polygon([wd(*t) for t in((18,-14),(34,-14),(34,-8),(18,-8))])]));x0,z0,x1,z1=free.bounds;K_=0
            for k in range(820 if not l else 200):
                q=(rng.uniform(x0,x1),rng.uniform(z0,z1));r=rng.random()
                if not free.contains(shapely.Point(q)): continue
                a,z=lc(q);yy=gy(a,z);edge=P_.distance(shapely.Point(q))
                if edge<1.3: 
                    if r<.35: rockm(b,a,yy,z,rng.uniform(.12,.32),rng)
                    elif r<.62: bloom(b,a,yy,z,.35,.45,[(.75,.22,.01),(.78,.45,.02),(.60,.05,.34),(.62,.60,.55)][rng.integers(4)],rng,34)
                    else: spray(b,(a,yy,z),26 if not l else 6,.55,.012 if not l else .04,[(.07,.15,.03),(.12,.17,.04)],rng)
                elif r<.52: spray(b,(a,yy,z),34 if not l else 8,rng.uniform(.8,1.7),.013 if not l else .06,[(.09,.16,.03),(.16,.17,.05),(.26,.21,.08)],rng)
                elif r<.80: bloom(b,a,yy,z,rng.uniform(.4,.85),rng.uniform(.8,1.7),None if r<.70 else (.60,.05,.34),rng,85)
                elif r<.90: rockm(b,a,yy,z,rng.uniform(.2,.6),rng)
                else: spray(b,(a,yy,z),30 if not l else 6,2.1,.02 if not l else .07,[(.10,.15,.04),(.22,.18,.07)],rng,1.6)
            for q,t in(((-60.6,-51.5),20),((-53.4,-57),200),((-60.4,-66),30),((-54.4,-76),180),((-66.5,-45.5),60),((-66,-74),0)): a,z=lc(q);hoop(b,a,gy(a,z),z,t)
            for q in((-64.8,-52),(-50.6,-52.5),(-64.5,-66.5),(-52.4,-65.5),(-68,-71)): a,z=lc(q);wset(b,a,z,rng,gy(a,z)+.03)
            [rope(b,(*(lambda a,z:(a,gy(a,z)+2.95,z))(*lc(p)),),(*(lambda a,z:(a,gy(a,z)+2.95,z))(*lc(q)),),.35,.5) for p,q in(((-60.6,-51.5),(-53.4,-57)),((-53.4,-57),(-60.4,-66)),((-60.4,-66),(-54.4,-76)),((-66.5,-45.5),(-60.6,-51.5)))]
            # low ochre wall that winds behind the plaza
            W_=[(-51.5,-47.5),(-48.5,-51),(-47.6,-55.5),(-48.6,-60),(-47.2,-64)];L=shapely.LineString(W_);n=14
            for i in range(n): u,v=[np.array(L.interpolate(t/n,normalized=True).coords[0]) for t in(i,i+1)];a,c_=lc(u),lc(v);m=((a[0]+c_[0])/2,(a[1]+c_[1])/2);g=np.hypot(c_[0]-a[0],c_[1]-a[1]);b.at;ctx=b.at(m[0],gy(*m),m[1],np.degrees(np.arctan2(-(c_[1]-a[1]),c_[0]-a[0])));ctx.__enter__();b.box(g+.12,.62,.32,0,-.1,0,PLASTER,(.62,.36,.06));b.box(g+.16,.06,.42,0,.52,0,PLASTER,(.50,.42,.32));ctx.__exit__(None,None,None)
            # the gate: black beam on two posts, the hanging board, iron leaves standing open, a creeper on top
            gp=np.array(WG_PATHS[0][0][0]);gd=np.array(WG_PATHS[0][0][1])-gp;gd=-gd/np.hypot(*gd);p=lc(gp);ga=float(np.degrees(np.arctan2(gd[0],gd[1])))-ry
            with b.at(p[0],gy(*p),p[1],ga):
                [b.box(.2,3.35,.2,sx*1.75,-.2,0,STEEL,BLK) for sx in(-1,1)];b.box(4.6,.2,.2,0,3.15,0,STEEL,BLK,bottom=True);b.box(3.0,.55,.07,0,2.35,0,PLASTER,(.025,.025,.028),bottom=True);[b.bar((sx*1.3,2.9,0),(sx*1.3,3.15,0),.025,STEEL,BLK,3) for sx in(-1,1)]
                for sx in(-1,1):
                    with b.at(sx*1.68,.05,0,sx*78): w=-sx*1.6;[b.box(1.62,.06,.05,w/2,yy,0,STEEL,BLK,bottom=True) for yy in(.08,1.05,1.95)];l or [b.box(.03,1.95,.03,w*(i+.5)/11,.08,0,STEEL,BLK) for i in range(11)];b.box(.07,2.1,.07,w,.0,0,STEEL,BLK)
                bloom(b,-1.9,2.9,0,.55,.9,None,rng,60);bloom(b,1.6,3.1,0,.8,.5,None,rng,60);bloom(b,-1.85,1.2,0,.3,2.2,None,rng,50)
            if l==0: q=gp+gd*.06;board(q[0],S.y+gy(*p)+2.62,q[1],gd[0],gd[1],2.8,.46,'WILD GARDEN');[S.solid(shapely.Point(*(gp+np.array([gd[1],-gd[0]])*sx*1.75)).buffer(.2,2),3) for sx in(-1,1)]
            # wire fence with concrete posts and paper bills along the road
            e0,e1=np.array(WG_POLY[0]),np.array(WG_POLY[1]);L_=np.hypot(*(e1-e0));m=int(L_/2.4);d=(e1-e0)/L_
            for i in range(m+1): a,z=lc(e0+d*L_*i/m);yy=gy(a,z);b.box(.09,1.75,.09,a,yy-.2,z,CONC,(.16,.13,.11))
            for i in range(m):
                u,v=lc(e0+d*L_*i/m),lc(e0+d*L_*(i+1)/m);l or [b.bar((u[0],gy(*u)+h,u[1]),(v[0],gy(*v)+h,v[1]),.012,STEEL,(.2,.18,.16),3) for h in(.45,.95,1.4)]
            if l==0: FENCE.append([round(float(v),1) for v in(*e0,*(e1-d*3))])
        lods.append(b)
    if True:
        for q,t in((.22,'PG'),(.30,'ROYAL GIRLS PG')): p=e0+d*L_*q+np.array([-.887,.462])*.2;board(p[0],S.y+gy(*lc(p))+1.1,p[1],-.887,.462,.8 if t=='PG' else .75,.9 if t=='PG' else .5,t)
    return S
def wild_all():
    o={'wild':garden,'rown':road_row('Baba Ki Thadi',(-100.5,-113),(-84,-74),14.6,[(5.4,shed),(5.2,rental('MAMA CAR RENTAL')),(4.9,salam),(.95,menu),(10.4,baba),(3.4,entry),(5.6,bamboo)],(3.0,.24)),'carts':carts(),
    'rows':road_row('Mangal Chai Ghar',(-70.4,-36.4),(-57,-10),14.2,[(5.6,mangal),(4.4,poswal),(4.4,rental('SHIV BIKE & CAR',('bikes','cars'),(.30,.42,.45))),(3.7,shutt('MOBILE WORLD',SHG,'text')),(4.0,rental('CAR RENTAL',('cars','cars'),(.55,.12,.05))),(5.0,openshed)],(3.0,.14)),
    'rowj':road_row2('Janak Choti Thadi',(-174.5,-353.2),(-198.5,-364.8),1)}
    return o
def road_row2(name,p0,p1,_): # the row across the crossing from Janak's: tea, snacks, a blue kiosk and white tents, facing the lane
    a,c=np.array(p0),np.array(p1)
    def F(lods):
        t=(c-a)/np.hypot(*(c-a));f=np.array([t[1],-t[0]]);l=min((shapely.LineString(e[8]) for e in E if e[2] in(4,5,6)),key=lambda l:l.distance(shapely.Point(*((a+c)/2))));q=np.array(l.interpolate(l.project(shapely.Point(*((a+c)/2)))).coords[0]);f=f if f@(q-(a+c)/2)>0 else -f;ry=float(np.degrees(np.arctan2(f[0],f[1])));xd=np.array([np.cos(np.radians(ry)),-np.sin(np.radians(ry))]);mid=(a+c)/2;S=Site(name,mid[0],mid[1],None,600,150);wd=lambda x,z:mid+xd*x+f*z;W=np.hypot(*(c-a))
        for lod in(0,1):
            b=B(lod);rng=np.random.default_rng(21);H=dict(sign=(lambda t_,x,z,y,w,h:board(*(lambda p:(p[0],S.y+y+dem(*p)-S.y,p[1]))(wd(x,z)),f[0],f[1],w,h,t_)) if lod==0 else lambda *a:None,solid=(lambda x,z,w,d,h:S.solid(shapely.Polygon([wd(x+u*w/2,z+v*d/2) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]),h)) if lod==0 else lambda *a:None)
            with b.at(0,0,0,ry):
                x=-W/2
                for w,k in((3.6,'pink'),(5.6,'net'),(5.0,'blue'),(6.6,'kulhad'),(5.6,'tent')):
                    m=x+w/2
                    with b.at(0,dem(*wd(m,0))-S.y,0):
                        if k=='pink': b.box(w-.3,1.0,1.4,m,0,-.8,PLASTER,(.34,.10,.32));b.box(w-.2,.55,2.0,m,2.25,-.8,PLASTER,(.42,.16,.38),bottom=True);[b.box(.08,2.3,.08,m+sx*(w/2-.2),0,sz-.8,STEEL,(.5,.5,.5)) for sx in(-1,1) for sz in(-.8,.8)];H['sign']('SNACKS CORNER',m,.23,2.52,w-.5,.42);H['solid'](m,-.8,w-.3,1.5,2.4)
                        elif k=='net': P=np.stack([np.c_[np.linspace(x,x+w,12),np.full(12,y)+rng.normal(0,.04,12),rng.normal(0,.06,12)-.2] for y in(.05,.9,1.8)]);b.grid(P,PLASTER,NET);b.grid(P,PLASTER,NET,flip=True);tinroof(b,x,x+w,-4,.6,2.3,2.6,rng);[b.bar((q,0,.3),(q,2.6,.3),.07,PLASTER,BAMB) for q in np.linspace(x,x+w,4)]
                        elif k=='blue': b.box(w,2.8,3.4,m,0,-1.75,PLASTER,(.03,.13,.36));interior(b,x+.4,x+w-1.6,2.2,.5,(.10,.12,.16),rng,.52);b.box(w,.5,.06,m,2.3,.05,PLASTER,(.05,.05,.06),bottom=True);H['sign']('JAIPUR FANCY FOODS',m,.10,2.55,w-.4,.42);poster(b,x+w-.75,1.3,.3,2.1,.02,'text',rng);H['solid'](m,-1.7,w,3.5,2.8);H['sign']('यहाँ पर मैगी मिलती है',m-.6,.55,.6,2.6,.36)
                        elif k=='kulhad': tinroof(b,x,x+w,-4,1.6,2.9,2.5,rng);b.box(w,.62,.06,m,2.35,1.55,PLASTER,(.52,.05,.03),bottom=True);H['sign']('स्पेशल कुल्हड़ चाय',m,1.60,2.66,w-.5,.56);b.box(w-2,.95,.7,m+.4,0,-.3,PLASTER,(.45,.35,.25));b.box(w,2.6,.08,m,0,-4,PLASTER,(.30,.10,.06));[b.bar((q,0,1.5),(q,2.5,1.5),.06,PLASTER,BAMB) for q in(x+.1,x+w-.1)];H['solid'](m,-2,w,4,2.5);lod or [stool(b,x+.8+i*.8,.8+(i%2)*.4,(.03,.12,.40)) for i in range(6)]
                        else: 
                            for q in(m-1.4,m+1.4): [b.bar((q+sx*1.35,0,sz*1.35-1),(q+sx*1.35,2.2,sz*1.35-1),.05,STEEL,(.6,.6,.6)) for sx in(-1,1) for sz in(-1,1)];R=[(q-1.5,2.2,.5),(q+1.5,2.2,.5),(q+1.5,2.2,-2.5),(q-1.5,2.2,-2.5)];[two(b,R[i],R[(i+1)%4],(q,3.3,-1),(q,3.3,-1.001),PLASTER,(.70,.68,.64),(.5,.48,.45)) for i in range(4)];lod or seats(b,q,-1,[(.05,.10,.40)],0,.4,4,WH)
                    x+=w
            lods.append(b)
        ROWZ.append(shapely.LineString([a,c]).buffer(4.5));return S
    return F
