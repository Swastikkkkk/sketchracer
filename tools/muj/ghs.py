# The new hostel ground behind Joggers Park and the two messes of the hostels, run inside models.py. The towers themselves are ordinary buildings (campus.py EXTRA); here are the low ones whose roofs one sees from above.
# Known: both messes and their gyms are named on OpenStreetMap, three floors each; solar panels on one roof, three turf pitches on the other, kitchen plant on the annex and heaters on the services, off the satellite picture of 2026. The first mess follows photographs (see quess); of the second none was found: its walls take the ochre of the campus, plain
STL=(.52,.53,.54);TEAL=(.045,.150,.175);PALE=(.72,.70,.64)
def down(b,rad,x,y,z,mat,col,n=18): # a round plate seen from below
    n=n if not b.lod else 8;a=np.arange(n+1)/n*2*np.pi;P=np.stack([x+rad*np.sin(a),np.full(n+1,y),z+rad*np.cos(a)],1);b.tri(np.stack([np.repeat([[x,y,z]],n,0),P[1:],P[:-1]],1),mat,col)
def painted(b,x,z,y0,y1,k,rad=.42): # a round column painted all over with leaves and rings
    C=[((.020,.16,.42),(.30,.55,.70)),((.025,.19,.10),(.42,.58,.36)),((.60,.36,.06),(.72,.62,.40)),((.30,.035,.03),(.66,.42,.30)),((.55,.52,.46),(.34,.30,.27))][k%5]
    b.lathe([(rad,y0),(rad,y1)],16,PLASTER,C[0],x,z);b.lod or [b.lathe([(rad+.012,y),(rad+.012,y+.07)],16,PLASTER,C[1],x,z) for y in(y0+.10,y1-.55)]
    if b.lod: return
    def plate(a,y,R,c,o,pet=0): # a round or petalled flower that lies on the curve of the column
        n=10 if not pet else pet*4;t=np.arange(n+1)/n*2*np.pi;q=R*(1+(.30*np.cos(t*pet) if pet else 0*t));u=a+q*np.cos(t)/rad;P=np.stack([x+(rad+o)*np.sin(u),y+q*np.sin(t),z+(rad+o)*np.cos(u)],1);m=np.array([x+(rad+o)*np.sin(a),y,z+(rad+o)*np.cos(a)]);b.tri(np.stack([np.repeat(m[None],n,0),P[:-1],P[1:]],1),PLASTER,c)
    n=max(2,int((y1-y0-.7)/.62))
    for i in range(n):
        for j in range(4): a=(j+.5*(i%2))*np.pi/2+k;y=y0+.50+i*.62;plate(a,y,.235,C[1],.008,6);plate(a,y,.125,C[0],.014);plate(a,y,.060,C[1],.020);plate(a+np.pi/4,y,.07,C[1],.008)
def chair(b,x,z,s,y,col): # a moulded shell on four steel legs; s: which way its back is
    p=[(.21,.45),(-.05,.43),(-.19,.47),(-.245,.60),(-.275,.88)];w=[.19,.21,.20,.17,.19]
    for i in range(4): (a,h),(c,k)=p[i],p[i+1];A,B_,C_,D_=(x-w[i],y+h,z-s*a),(x+w[i],y+h,z-s*a),(x+w[i+1],y+k,z-s*c),(x-w[i+1],y+k,z-s*c);b.quad(A,B_,C_,D_,PLASTER,col);b.quad(D_,C_,B_,A,PLASTER,tuple(np.array(col)*.8))
    for u,t in((-.17,.17),(.17,.17),(-.17,-.15),(.17,-.15)): b.bar((x+u*.8,y+.43,z-s*t*.7),(x+u*1.12,y,z-s*t*1.25),.024,STEEL,STL,3)
def table(b,x,z,y,col=(.70,.42,.035)):
    b.box(1.80,.035,.76,x,y+.725,z,PLASTER,col,bottom=True)
    for u in(-.58,.58): b.box(.07,.70,.07,x+u,y+.02,z,STEEL,STL);b.box(.08,.04,.62,x+u,y,z,STEEL,STL)
def dining(b,x0,x1,z0,z1,y,top,l,seed=3,aisle=2): # x0..x1, z0..z1 (behind the wall, z0 the far side), floor y, ceiling top: checkered floor, round plates under the ceiling, painted columns, fans, long rows of tables
    t=.90;nx,nz=int(round((x1-x0)/t)),int(round((z1-z0)/t));X=np.linspace(x0,x1,nx+1);Z=np.linspace(z0,z1,nz+1);T=[];C=[];rt=np.random.default_rng(seed)
    if l: b.quad((x0,y,z1),(x1,y,z1),(x1,y,z0),(x0,y,z0),MARBLE,(.62,.48,.28))
    else:
        for i in range(nx):
            for j in range(nz): p=[(X[i],y,Z[j+1]),(X[i+1],y,Z[j+1]),(X[i+1],y,Z[j]),(X[i],y,Z[j])];T+=[[p[0],p[1],p[2]],[p[0],p[2],p[3]]];C+=[tuple(np.array((.60,.335,.055) if (i+j)%2 else (.66,.62,.54))*rt.uniform(.94,1.04))]*2
        b.tri(np.array(T),MARBLE,np.array(C))
    cx=np.arange(x0+2.6,x1-1,5.1);cz=[z for z in np.arange(z1-3.6,z0+1,-5.0)]
    for i,x in enumerate(cx):
        for j,z in enumerate(cz):
            painted(b,x,z,y,top,i+2*j+seed) if not l else b.cyl(.42,top-y,x,y,z,PLASTER,(.10,.22,.30),6,cap=False);R=1.55 if (i+j)%2 else 1.15;b.lathe([(R,top-.42),(R,top-.28)],20,PLASTER,PALE if (i+j)%3 else (.42,.10,.05),x,z);down(b,R,x,top-.42,z,PLASTER,(.62,.60,.55))
            if l: continue
            fx,fz=x+2.5,z-.4
            if fx<x1-1: # a ceiling fan
                b.bar((fx,top,fz),(fx,top-.75,fz),.035,STEEL,PALE,4);b.lathe([(.12,top-.86),(.13,top-.75)],8,STEEL,PALE,fx,fz)
                for k in range(3): a=k*2.094+i;d=np.array([np.cos(a),0,np.sin(a)]);e=np.array([-d[2],0,d[0]])*.075;c=np.array([fx,top-.80,fz]);p=[c+d*.12-e,c+d*.12+e,c+d*.68+e,c+d*.68-e];b.quad(*p,STEEL,PALE);b.quad(*p[::-1],STEEL,(.50,.49,.46))
    if l: 
        for z in np.arange(z1-1.7,z0+1,-2.35): b.box(x1-x0-3,.10,.8,(x0+x1)/2,y+.66,z,PLASTER,(.70,.42,.035),bottom=True)
        return
    for z in np.arange(z1-1.7,z0+1.2,-2.35):
        for i,x in enumerate(np.arange(x0+1.4,x1-1.,1.84)):
            if i%7==6 or any(abs(x-a)<1.4 and abs(z-c)<1.15 for a in cx for c in cz): continue # aisles and columns
            table(b,x,z,y)
            for u in(-.44,.44):
                for sd in(1,-1):
                    if rt.random()<.94: chair(b,x+u+rt.uniform(-.05,.05),z+sd*(.52+rt.uniform(0,.14)),sd,y,(.62,.205,.055) if rt.random()<.78 else (.66,.56,.36))
def opening(b,a,e,y0,T,col,l,cut=.75,line=PALE): # the cut upper corners of a bay between piers and the pale line round it. a, e: its sides, wall at z 0
    for x,k in((a,1),(e,-1)): t=[(x,T,.01),(x,T-cut,.01),(x+k*cut,T,.01)];n=np.cross(np.subtract(t[1],t[0]),np.subtract(t[2],t[0]))[2];b.tri([t if n>0 else t[::-1]],PLASTER,col)
    if l: return
    for x,k in((a,-1),(e,1)): b.box(.11,T-cut-y0,.05,x+k*.055,y0,.02,PLASTER,line);b.bar((x+k*.05,T-cut,.02),(x-k*(cut-.04),T+.05,.02),.09,PLASTER,line,4)
    b.box(e-a-2*cut+.1,.11,.05,(a+e)/2,T,.02,PLASTER,line,bottom=True)
YL2=(.74,.42,.10);COR2=(.50,.105,.068)
def checker(b,x0,x1,z0,z1,y,t=.9): # floor alone
    X=np.linspace(x0,x1,int(round((x1-x0)/t))+1);Z=np.linspace(z0,z1,int(round((z1-z0)/t))+1);T=[];C=[]
    for i in range(len(X)-1):
        for j in range(len(Z)-1): p=[(X[i],y,Z[j+1]),(X[i+1],y,Z[j+1]),(X[i+1],y,Z[j]),(X[i],y,Z[j])];T+=[[p[0],p[1],p[2]],[p[0],p[2],p[3]]];C+=[(.60,.335,.055) if (i+j)%2 else (.66,.62,.54)]*2
    b.tri(np.array(T),MARBLE,np.array(C))
def screen(b,a,e,y,h,z,glass=True): # glass between steel posts under a handrail; without it, bars
    n=max(2,int(round((e-a)/1.3)));X=np.linspace(a,e,n+1);[two(b,(u+.05,y+.10,z),(v-.05,y+.10,z),(v-.05,y+h-.10,z),(u+.05,y+h-.10,z),GLASS,(.055,.095,.105)) for u,v in zip(X[:-1],X[1:]) if glass];glass or b.lod or [b.bar((a,y+q*h,z+.02),(e,y+q*h,z+.02),.028,STEEL,STL,4) for q in(.04,.36,.68)]
    b.bar((a,y+h,z+.02),(e,y+h,z+.02),.055,STEEL,STL,6);b.lod or [b.box(.045,h,.045,x,y,z+.02,STEEL,STL) for x in X]
def ghs_all():
    GREEN=(.016,.050,.022);SHEET=(.60,.61,.60);DUCT=(.46,.47,.47);LT=(.52,.49,.43)
    def hall(name,R,H,fl,gf,front=None,col=OCH,sign=None,glass=True,roof=None):
        def f(lods):
            r=np.array(R,float);r=r[:-1] if np.allclose(r[0],r[-1]) else r;c=shapely.Polygon(r).centroid;S=Site(name,c.x,c.y,base(r),1500,200);g=shapely.Polygon(r);S.solid(g,H);fh=(H-.9-gf)/max(1,fl-1)
            for l in(0,1):
                b=B(l);q=S.loc(r);b.prism(q,H-.95,H-.9,CONC,LT,wall=False)
                O_=orient(q,1);ed=[(O_[(i+1)%len(O_)]-O_[i]) for i in range(len(O_))];ln=[float(np.hypot(*e)) for e in ed];tn=[float(ed[i][0]*ed[(i+1)%len(ed)][1]-ed[i][1]*ed[(i+1)%len(ed)][0]) for i in range(len(ed))];sg_=np.sign(sum(tn));ix=iter([i for i in range(len(ed)) if ln[i]>=.4])
                for L in walls(b,q):
                    iw=next(ix);ne=len(ed);cut0=3.6 if glass and ln[iw-1]>12 and tn[iw-1]*sg_>0 else 0;cut1=3.6 if glass and ln[(iw+1)%ne]>12 and tn[iw]*sg_>0 else 0
                    M=b.M;mid=(M@np.array([L/2,0,0,1.]))[[0,2]]+[S.x,S.z];nn=(M@np.array([0,0,1.,0]))[[0,2]];fr=front is not None and nn@np.array(front)>.9;n=max(1,int(round(L/5.2)));w=L/n
                    deep=glass and L>12;b.quad((0,gf-.45 if deep else -1.5,0),(L,gf-.45 if deep else -1.5,0),(L,H,0),(0,H,0),PLASTER,col);b.quad((L,H,-.28),(0,H,-.28),(0,H-.95,-.28),(L,H-.95,-.28),PLASTER,col);b.quad((0,H,0),(L,H,0),(L,H,-.28),(0,H,-.28),PLASTER,CRM)
                    b.box(L+.2,.30,.30,L/2,gf-.15,.08,PLASTER,OCD,bottom=True);b.box(L+.2,.22,.24,L/2,H-1.15,.06,PLASTER,OCD,bottom=True)
                    for i in range(n):
                        x=(i+.5)*w
                        if deep: # the dining hall: a veranda between piers, tables on it, glass and doors behind
                            VD=3.6;T_=gf-.45;a,e=x-w/2+.42,x+w/2-.42;opening(b,a,e,.25,T_,col,l)
                            for p_ in((i*w,i*w+.42),((i+1)*w-.42,(i+1)*w)): b.quad((p_[0],-1.5,.01),(p_[1],-1.5,.01),(p_[1],T_,.01),(p_[0],T_,.01),PLASTER,col)
                            b.quad((a,-1.5,0),(a,-1.5,-.8),(a,T_,-.8),(a,T_,0),PLASTER,YL2);b.quad((e,-1.5,-.8),(e,-1.5,0),(e,T_,0),(e,T_,-.8),PLASTER,YL2);l or b.box(.90,.9,.05,i*w,.0,.02,PLASTER,(.24,.07,.05))
                            g0,g1=max(x-w/2+.25,cut0+.25),min(x+w/2-.25,L-cut1-.25);g1-g0>1 and glazing(b,g0,g1,.25,T_-.7,-VD+.06,max(1,int(round((g1-g0)/1.2))),col=(.60,.58,.52),g=TEAL,mid=2.6)
                            if not l:
                                painted(b,i*w+w/2 if i%2 else x,-1.9,.2,T_-.02,i) if i%3==1 else None
                                if i%3!=1: table(b,x-.9,-1.7,.2);table(b,x+.95,-1.7,.2);[chair(b,x+o,-1.7+k*.6,k,.2,(.62,.205,.055) if (i+int(o*3))%4 else (.66,.56,.36)) for o in(-1.35,-.5,.5,1.4) for k in(1,-1)]
                                down(b,1.2,x,T_-.30,-1.9,PLASTER,PALE);b.lathe([(1.2,T_-.30),(1.2,T_-.16)],18,PLASTER,(.42,.10,.05),x,-1.9)
                            if i==0: b.quad((cut0,.2,0),(L,.2,0),(L,.2,-VD),(cut0,.2,-VD),MARBLE,(.52,.42,.28)) if l else checker(b,cut0,L,-VD,0,.2);b.quad((0,-1.5,.02),(L,-1.5,.02),(L,.2,.02),(0,.2,.02),PLASTER,(.30,.27,.23));b.quad((cut0,T_,-VD),(L,T_,-VD),(L,T_,0),(cut0,T_,0),PLASTER,(.44,.40,.33));b.quad((cut0,-.2,-VD),(L-cut1,-.2,-VD),(L-cut1,T_,-VD),(cut0,T_,-VD),PLASTER,(.62,.52,.32));cut0 or b.quad((0,-1.5,0),(0,-1.5,-VD),(0,T_,-VD),(0,T_,0),PLASTER,YL2);cut1 or b.quad((L,-1.5,-VD),(L,-1.5,0),(L,T_,0),(L,T_,-VD),PLASTER,YL2);b.box(L+.2,.17,.7,L/2,0,.35,CONC,(.34,.32,.29))
                        elif L>5: glazing(b,x-w*.3,x+w*.3,gf-1.75,gf-.75,.05,3)
                        for k in range(fl-1):
                            y=gf+k*fh+1.0
                            if L>5: hh=min(1.75,fh-1.35);glazing(b,x-w/2+.55,x+w/2-.55,y,y+hh,.05,4,col=(.60,.58,.52) if glass else BLK,g=TEAL if glass else (.03,.04,.045),mid=y+hh*.68);b.box(w-.9,.11,.55 if glass else .5,x,y+hh+.10,.27,PLASTER,PALE if glass else CRM,bottom=True);b.lod or glass and (b.box(w-1.0,.09,.22,x,y-.09,.11,PLASTER,PALE,bottom=True),i%4==2 and k==0 and b.box(.85,.60,.34,x+w*.22,y-.85,.17,STEEL,(.60,.60,.58),bottom=True),i<n-1 and b.box(.55,fh-.4,.20,(i+1)*w,gf+k*fh+.25,.10,PLASTER,YL2 if (i+k)%2 else COR2))
                    if fr: # the way in: steps, a flat canopy on four posts, double doors
                        x=L/2;b.box(9.6,.30,4.6,x,-.10,2.3,CONC,LT);b.box(10.,.34,4.8,x,3.7,2.4,PLASTER,OCD,bottom=True);[b.box(.34,3.6,.34,x+u,.1,4.3,PLASTER,CRM) for u in(-4.5,-1.6,1.6,4.5)]
                        b.box(3.4,2.75,.10,x,.2,.32,GLASS,(.05,.06,.065));l or [b.box(.07,2.75,.14,x+u,.2,.34,STEEL,(.55,.55,.55)) for u in(-1.7,-.85,0,.85,1.7)]
                        if l==0 and sign: p=mid+nn*4.86;S.sg=(p[0],S.y+4.75,p[1],nn[0],nn[1]);b.box(5.4,1.3,.14,x,4.04,4.74,13,(.66,.63,.56),bottom=True)
                if roof: roof(b,S,H-.9,l)
                lods.append(b)
            if sign: board(S.sg[0],S.sg[1]-.06,S.sg[2],S.sg[3],S.sg[4],4.9,1.0,sign)
            return S
        return f
    from grounds import U,V
    ryg=float(np.degrees(np.arctan2(.3535,.9354)));gridat=lambda b,S,u,v:(lambda p:b.at(p[0]-S.x,0,p[1]-S.z,ryg))(U*u+V*v) # a frame along the campus grid: x along, z across
    def sun(b,S,y,l): # panels over most of the roof, the south-east corner free
        for i in range(11):
            with gridat(b,S,-264,47.5+i*4.0): w=29. if i<8 else 18.;b.quad((-14.5,y+.35,1.3),(-14.5+w,y+.35,1.3),(-14.5+w,y+1.05,-1.2),(-14.5,y+1.05,-1.2),STEEL,(.030,.045,.085));b.quad((-14.5+w,y+.33,1.3),(-14.5,y+.33,1.3),(-14.5,y+1.03,-1.2),(-14.5+w,y+1.03,-1.2),STEEL,(.3,.3,.3));l or [b.box(.06,.6,.06,-14.5+j*w/6,y,-.4,STEEL,(.4,.4,.4)) for j in range(7)]
        with gridat(b,S,-243.5,80): b.box(4.,2.8,5.,0,y,0,PLASTER,OCL);b.box(4.4,.2,5.4,0,y+2.8,0,PLASTER,CRM)
    def turf(b,S,y,l): # one long pitch and two short ones, a net on posts round them
        with gridat(b,S,-273.2,161.6):
            WH_=(.62,.63,.60)
            for u,v,w,h in((6.6,0,11.4,44.),(-6.6,-11.3,11.8,21.4),(-6.6,11.3,11.8,21.4)):
                b.quad((u-w/2,y+.05,v+h/2),(u+w/2,y+.05,v+h/2),(u+w/2,y+.05,v-h/2),(u-w/2,y+.05,v-h/2),13,GREEN)
                if not l:
                    for a in(-1,1): b.box(w-.8,.01,.08,u,y+.055,v+a*(h/2-.4),13,WH_);b.box(.08,.01,h-.8,u+a*(w/2-.4),y+.055,v,13,WH_)
                    b.box(w-.8,.01,.08,u,y+.055,v,13,WH_)
            GR=(.05,.13,.09);X,Z,F=12.8,22.9,4.2
            for s in(-1,1):
                for i in range(6): b.box(.08,F,.08,-X+i*2*X/5,y,s*Z,STEEL,GR)
                for i in range(1,9): b.box(.08,F,.08,s*X,y,-Z+i*2*Z/9,STEEL,GR)
                for t in(.9,F/2,F-.05): b.box(2*X,.05,.05,0,y+t,s*Z,STEEL,GR);b.box(.05,.05,2*Z,s*X,y+t,0,STEEL,GR)
                if not l:
                    for t in np.arange(-X+.6,X,.6): b.box(.014,F,.014,t,y,s*Z,STEEL,(.04,.09,.065))
                    for t in np.arange(-Z+.6,Z,.6): b.box(.014,F,.014,s*X,y,t,STEEL,(.04,.09,.065))
                    for t in np.arange(.5,F,.6): b.box(2*X,.014,.014,0,y+t,s*Z,STEEL,(.04,.09,.065));b.box(.014,.014,2*Z,s*X,y+t,0,STEEL,(.04,.09,.065))
    def unit(b,x,y,z,w,h,d,l): b.box(w,h,d,x,y+.25,z,PLASTER,DUCT,bottom=True);l or [b.cyl(min(w,d)*.32,.16,x+u,y+.25+h,z,STEEL,(.10,.10,.105),10) for u in((-w/4,w/4) if w>1.6*d else(0,))]
    def plant(b,S,y,l): # the annex: a pale sheet roof at the turf end, air handlers and ducts, a green shade
        with gridat(b,S,-272.5,200.5):
            b.box(15,.18,8.2,-4.,y+2.5,-8.6,STEEL,SHEET,bottom=True);[b.box(.12,2.5,.12,-4.+u,y,-8.6+v,STEEL,DUCT) for u in(-7.2,0,7.2) for v in(-3.9,3.9)];b.box(6,3.,8,11.5,y,-8.4,PLASTER,OCL);b.box(6.3,.2,8.3,11.5,y+3.,-8.4,PLASTER,CRM)
            b.quad((-15.5,y+2.2,9.),(-11,y+2.4,9.),(-11,y+2.4,-1.),(-15.5,y+2.2,-1.),13,(.045,.20,.09));b.quad((-11,y+2.38,9.),(-15.5,y+2.18,9.),(-15.5,y+2.18,-1.),(-11,y+2.38,-1.),13,(.03,.12,.06));[b.box(.08,2.2,.08,u,y,v,STEEL,DUCT) for u in(-15.4,-11.1) for v in(-.9,8.9)]
            for x,z,w,h,d in((-6.5,1.5,3.6,1.7,2.),(-6.5,5.,3.6,1.7,2.),(-1.5,3.2,2.2,1.5,3.6),(5.5,1.8,3.,1.4,1.8),(5.5,5.2,3.,1.4,1.8),(11.5,4.,2.,1.9,3.),(1.8,8.6,5.,1.2,1.5)): unit(b,x,y,z,w,h,d,l)
            for x,z,w,d in((-3.9,-.6,8.,.8),(2.4,4.2,.8,8.6),(8.4,3.2,.7,7.)): b.box(w,.7,d,x,y+.5,z,STEEL,DUCT,bottom=True)
    def heaters(b,S,y,l): # the services: a bank of water heaters to the east, plant to the west
        with gridat(b,S,-327.,330.6):
            for i in range(5):
                z=-7.6+i*3.4
                for j in range(6 if not l else 1):
                    x,w=(3.6+j*2.75,2.45) if not l else(10.5,16.2);b.quad((x-w/2,y+.3,z+1.),(x+w/2,y+.3,z+1.),(x+w/2,y+1.4,z-.8),(x-w/2,y+1.4,z-.8),GLASS,(.03,.05,.09));b.quad((x+w/2,y+.29,z+1.),(x-w/2,y+.29,z+1.),(x-w/2,y+1.39,z-.8),(x+w/2,y+1.39,z-.8),STEEL,(.35,.35,.35))
                    l or b.bar((x-w/2,y+1.6,z-.95),(x+w/2,y+1.6,z-.95),.42,STEEL,(.66,.66,.65),8)
            b.box(7.,2.8,7.,-5.,y,-6.6,PLASTER,OCL);b.box(7.3,.2,7.3,-5.,y+2.8,-6.6,PLASTER,CRM)
            for x,z,w,h,d in((-18.,-5.,3.4,1.6,2.),(-18.,-1.6,3.4,1.6,2.),(-18.,1.8,3.4,1.6,2.),(-18.,5.2,3.4,1.6,2.),(-12.,5.6,2.4,1.5,3.2)): unit(b,x,y,z,w,h,d,l)
    def canopy(lods): # the red tent roof on the forecourt: four sides, and a smaller one raised over the middle
        P=np.array(GHSG);c=P.mean(0);S=Site('Hostel Canopy',c[0],c[1],dem(*c),700,120);q=P-c;RED=(.52,.060,.035);RIN=(.26,.035,.022)
        for l in(0,1):
            b=B(l);r=orient(q,1)
            def tent(k,y0,y1):
                for i in range(4): a,e=r[i]*k,r[(i+1)%4]*k;T=(0,y1,0);A,E_=(a[0],y0,a[1]),(e[0],y0,e[1]);b.tri([[A,E_,T],[A,T,E_]] if 0 else [[A,E_,T]],13,RED);b.tri([[E_,A,T]],13,RIN);b.bar(A,E_,.10,STEEL,(.60,.59,.56))
            tent(1.,3.4,5.4);tent(.36,5.1,6.)
            for a in r:
                u=a*.94;b.cyl(.10,3.5,u[0],0,u[1],STEEL,(.60,.59,.56),8 if not l else 5)
                if l==0: S.solids.append([[round(float(v),1) for v in(c[0]+u[0]+i*.2,c[1]+u[1]+j*.2)] for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]);S.tops.append(3.4)
            lods.append(b)
        return S
    A,D_=ring('1141643445'),ring('1356153775')
    # the first mess, after photographs of 2017 to 2023: coral plaster; round its north-west corner two tall open-air floors behind wide openings with cut corners, yellow inside, rails along the upper one; above a ledge the third floor with
    # tall panes between orange piers, under a thin flat roof that reaches far out; the rest of the wall closed, with rows of small square windows. The south and east sides were on no photograph: they carry on the closed wall
    def quess(lods):
        r=np.array(A,float);r=r[:-1] if np.allclose(r[0],r[-1]) else r;c=shapely.Polygon(r).centroid;S=Site('Hostel Mess',c.x,c.y,base(r),1500,200);g=shapely.Polygon(r);H=13.3;S.solid(g,H)
        COR=(.50,.105,.068);YEL=(.74,.42,.10);LED=(.62,.36,.12);ORA=(.62,.25,.045);ROOF=(.56,.30,.24);WH_=(.70,.68,.63);DIM=(.42,.38,.30);GRA=(.045,.045,.05);A_,BY=25.6,3;P=A_/BY;W_=1.25;D=12.5;F0,M0,M1,T,LE=.36,3.45,4.25,7.1,7.25
        import mapbox_earcut as ec_
        def flat(b,p,y,col):
            for q in shapely.get_parts(p):
                if q.geom_type!='Polygon' or q.area<.02: continue
                t=np.array(q.exterior.coords)[:-1];t=t if shapely.is_ccw(q.exterior) else t[::-1];T_=ec_.triangulate_float64(t,np.array([len(t)],np.uint32)).reshape(-1,3);V_=np.array([(x,y(x,z),z) for x,z in t])[T_];n=np.cross(V_[:,1]-V_[:,0],V_[:,2]-V_[:,0])[:,1];V_[n<0]=V_[n<0][:,::-1];b.tri(V_,PLASTER,col)
        def closed(b,x0,x1,l):
            b.quad((x0,-1.5,0),(x1,-1.5,0),(x1,H,0),(x0,H,0),PLASTER,COR);b.box(x1-x0,.28,.10,(x0+x1)/2,7.55,.05,PLASTER,WH_,bottom=True);n=int((x1-x0-1.2)/2.05);o=(x1-x0-(n-1)*2.05)/2
            for i in range(n):
                x=x0+o+i*2.05;blind=i%6 in(3,4)
                if i%6==5: continue
                for y in(2.5,5.5):
                    if blind: l or [b.box(1.16 if k<2 else .10,.10 if k<2 else 1.16,.05,x+(0,0,-.53,.53)[k],y+(-.08,.98,-.08,-.08)[k],.025,PLASTER,WH_,bottom=True) for k in range(4)]
                    else: window(b,x,y,1.,1.,False,WH_,wcol=COR)
                if i%2: b.box(1.15,2.7,.05,x,8.9,.02,PLASTER,YEL,bottom=True)
                else: window(b,x,9.7,1.1,1.1,False,WH_,wcol=COR)
        def opened(b,west,L,l): # u: metres from the corner; on the west side to the right, on the north side to the left
            X=(lambda u:u) if west else (lambda u:L-u);bx=lambda u0,u1,h,d,y,z,m,col,**k:b.box(abs(u1-u0),h,d,(X(u0)+X(u1))/2,y,z,m,col,**k)
            def qd(u0,u1,y0,y1,z,m,col,back=False): a,e=sorted((X(u0),X(u1)));(a,e)=(e,a) if back else (a,e);b.quad((a,y0,z),(e,y0,z),(e,y1,z),(a,y1,z),m,col)
            qd(0,A_,T,H,0,PLASTER,COR);qd(0,A_,-1.5,F0,0,PLASTER,(.30,.27,.23))
            for i in range(BY+1):
                u=min(max(i*P,W_/2),A_-W_/2);bx(u-W_/2,u+W_/2,T-F0,.9,F0,-.45,PLASTER,YEL);qd(u-W_/2,u+W_/2,F0,T,.01,PLASTER,COR);bx(u-W_/2-.03,u+W_/2+.03,.9,.06,F0,.02,PLASTER,(.25,.07,.05))
            for i in range(BY): # cut corners, the edge of the upper floor, glass above and below it
                a,e=(W_ if i==0 else i*P+W_/2),(A_-W_ if i==BY-1 else (i+1)*P-W_/2)
                p_,q_=sorted((X(a),X(e)));opening(b,p_,q_,F0+.9,T,COR,l)
                bx(a,e,M1-M0,.35,M0,-.35,PLASTER,LED,bottom=True);screen(b,p_,q_,M1,1.05,-.24);screen(b,p_,q_,M0-.92,.90,-.24,False)
            for y,col in((M0,DIM),(T-.02,DIM)): a,e=sorted((X(0),X(A_)));b.quad((a,y,-D),(e,y,-D),(e,y,-.1),(a,y,-.1),PLASTER,col) # ceilings
            a,e=sorted((X(0),X(A_)));b.quad((a,M1,-.35),(e,M1,-.35),(e,M1,-D),(a,M1,-D),PLASTER,(.45,.38,.26));a,e=sorted((X(0 if west else D),X(A_)));b.quad((a,F0,-.02),(e,F0,-.02),(e,F0,-.9),(a,F0,-.9),MARBLE,(.40,.33,.27));dining(b,a+(.9 if west else 0),e,-D+.05,-.9,F0+.01,M0,l,4+west)
            qd(D,A_,F0,T,-D,PLASTER,(.60,.54,.40));k=X(A_)-.02*(1 if west else -1);w=[(k,F0,0),(k,F0,-D),(k,T,-D),(k,T,0)];b.quad(*(w if west else w[::-1]),PLASTER,YEL)
            if not l: # upstairs the same columns; against the back wall the counter, a mural and the way up
                for i in range(1,BY*2): painted(b,X(i*P/2),-4.6,M1,T,i+west)
                for i in range(1,BY*2): R=1.3;b.lathe([(R,T-.40),(R,T-.27)],18,PLASTER,PALE,X(i*P/2),-4.6);down(b,R,X(i*P/2),T-.40,-4.6,PLASTER,(.62,.60,.55))
                for u in np.arange(2.2,A_-1.5,2.4): table(b,X(u),-2.0,M1,(.62,.36,.05));[chair(b,X(u)+o,-2.0+k*.6,k,M1,(.62,.205,.055)) for o in(-.44,.44) for k in(1,-1)]
                bx(D+1.,D+7.5,.92,.75,F0,-D+1.3,STEEL,STL);bx(D+1.,D+7.5,.05,.85,F0+.92,-D+1.3,STEEL,(.62,.63,.63));bx(D+1.4,D+7.1,.45,.04,F0+1.05,-D+1.6,GLASS,(.16,.26,.28))
                for k,(u,w,h,c) in enumerate(((D+8.6,2.0,1.5,(.10,.24,.42)),(D+10.2,1.5,2.1,(.36,.14,.24)),(D+11.6,1.3,1.6,(.12,.30,.28)))): bx(u-w/2,u+w/2,h,.02,F0+.6,-D+.03,PLASTER,c);b.lathe([(w*.42,F0+.6+h),(w*.44,F0+.75+h),(w*.30,F0+1.0+h),(.03,F0+1.35+h)],8,PLASTER,c,X(u),-D+.02)
                if west:
                    for k in range(20): h=(M1-F0)*(k+1)/20;b.box(.30,.17,1.5,X(D-.6-k*.30),F0+h-.17,-D+1.0,MARBLE,(.46,.40,.33),bottom=True)
                    b.bar((X(D-.45),F0+1.0,-D+1.8),(X(D-6.6),M1+1.0,-D+1.8),.05,STEEL,STL,6);[b.bar((X(D-.6-k*.9),F0+(M1-F0)*(k*3+1)/20,-D+1.8),(X(D-.6-k*.9),F0+(M1-F0)*(k*3+1)/20+.95,-D+1.8),.03,STEEL,STL,4) for k in range(7)]
            bx(-1.0,A_,.42,1.0,LE,.5,PLASTER,LED,bottom=True);bx(-1.5,A_,.20,1.5,12.10,.75,PLASTER,PALE,bottom=True) # the ledge, and the thin pale slab that reaches out below the parapet
            for u0,u1 in((1.3,6.9),(8.1,13.7),(17.2,18.6),(19.8,21.2),(22.4,23.8)): a,e=sorted((X(u0),X(u1)));glazing(b,a,e,8.35,12.0,.05,max(1,int((e-a)/1.15)),col=(.60,.58,.52),g=TEAL,mid=10.6);bx(u0-.12,u1+.12,.10,.30,8.25,.15,PLASTER,PALE)
            for u in(.55,7.5,14.2,16.7,19.2,21.8,24.4): bx(u-.40,u+.40,4.0,.42,8.1,.21,PLASTER,COR);bx(u+.40,u+.56,4.0,.30,8.1,.15,PLASTER,ORA)
            bx(14.75,16.1,3.4,.06,8.5,.03,PLASTER,WH_);l or [bx(14.8+i*.32,14.98+i*.32,.18,.02,8.6+j*.34,.07,PLASTER,COR,bottom=True) for i in range(4) for j in range(10)]
            bx(.2,A_,.17,1.1,0,.35,CONC,(.30,.28,.25));bx(.2,A_,.17,.6,.17,.12,CONC,(.34,.32,.29))
        for l in(0,1):
            b=B(l);q=S.loc(r);b.prism(q,H-.95,H-.9,CONC,LT,wall=False)
            for L in walls(b,q):
                M=b.M;nn=(M@np.array([0,0,1.,0]))[[0,2]];a,v=nn@U,nn@V;gy=lambda x,z:dem(*((M@np.array([x,0,z,1.]))[[0,2]]+[S.x,S.z]))-S.y;b.quad((L,H,-.28),(0,H,-.28),(0,H-.95,-.28),(L,H-.95,-.28),PLASTER,COR);b.quad((0,H,0),(L,H,0),(L,H,-.28),(0,H,-.28),PLASTER,CRM)
                if a<-.9: # west
                    opened(b,True,L,l);closed(b,A_,L,l)
                    # the yellow wall of the ramp beside the last opening
                    T_=[(A_-1.,2.05),(A_+10.4,1.45)];[b.quad(*(k if s>0 else k[::-1]),PLASTER,YEL) for s,z in((1,3.7),(-1,3.48)) for k in[[(T_[0][0],-.6,z),(T_[1][0],-.6,z),(T_[1][0],T_[1][1],z),(T_[0][0],T_[0][1],z)]]];b.quad((T_[0][0],T_[0][1],3.7),(T_[1][0],T_[1][1],3.7),(T_[1][0],T_[1][1],3.48),(T_[0][0],T_[0][1],3.48),PLASTER,CRM);[b.quad(*k,PLASTER,YEL) for k in([(T_[1][0],-.6,3.7),(T_[1][0],-.6,3.48),(T_[1][0],1.45,3.48),(T_[1][0],1.45,3.7)],[(T_[0][0],-.6,3.48),(T_[0][0],-.6,3.7),(T_[0][0],2.05,3.7),(T_[0][0],2.05,3.48)])]
                    if l==0: w_=[(M@np.array([x,0,z,1.]))[[0,2]]+[S.x,S.z] for x,z in((A_-1,3.45),(A_+10.4,3.45),(A_+10.4,3.75),(A_-1,3.75))];S.solids.append([[round(float(i),1) for i in k] for k in w_]);S.tops.append(2.)
                    from plants import put;[put(b,x,gy(x,z),z,0,0,2.03,.36,.72,0) for z,x0,x1 in((8.6,2,25),(8.6,29,50),(5.4,38,50)) for x in np.arange(x0+1,x1,2.)]
                    pz=shapely.box(-7.4,.9,A_-1.2,7.6)
                elif v<-.9: opened(b,False,L,l);closed(b,0,L-A_,l);pz=shapely.box(L-A_,.9,L+.9,7.6)
                else: closed(b,0,L,l);continue
                iv=np.linalg.inv(M);pz=pz.difference(shapely.union_all([shapely.LineString([(iv@np.array([x-S.x,0,z-S.z,1.]))[[0,2]] for x,z in e[8]]).buffer(e[6]/2+.45) for e in E if e[2]<=8 and np.hypot(*(np.array(e[8]).mean(0)-[S.x,S.z]))<120])) # not on the lanes
                flat(b,pz,lambda x,z:gy(x,z)+.05,(.17,.165,.155))
                if not l: # granite laid in black, grey and white stripes
                    for ang,st,wd,col,h in((32,3.4,1.1,GRA,.056),(-58,4.6,.9,GRA,.060),(32,6.8,.30,(.46,.45,.42),.064),(-58,9.2,.30,(.46,.45,.42),.068)):
                        n_=int(60/st);flat(b,shapely.union_all([af.rotate(shapely.box(-40,i*st,40,i*st+wd),ang,origin=(0,0)) for i in range(-n_,n_)]).intersection(pz),lambda x,z:gy(x,z)+h,col)
            sun(b,S,H-.9,l);lods.append(b)
        return S
    # the dark red arcade along the ground floor of the blocks on the hostel boulevard, after a photograph of August 2023 (of the south side; the north side is taken to be the same)
    def arcade(lods):
        S=Site('Hostel Arcades',-128,183,dem(-128,183),800,170);RED_=(.225,.026,.026);YE=(.60,.31,.055);LN=(.52,.40,.30);ED=[]
        for i in('1158512990','1158514978','1158514979','15765627','1158516081','1151360712','1151360714'):
            w=ring(i) if i in Wd else ring(next(m for m in REL if m[0]==i)[2][0][1]);w=orient(w,1)
            for a,c in zip(w,np.roll(w,-1,0)):
                e=c-a;L=float(np.hypot(*e));n=np.array([-e[1],e[0]])/max(L,1e-6);m=(a+c)/2;v=(m-np.array([-128.,184.]))@V
                if L<7 or abs(v)>30 or n@V*np.sign(v)>-.85: continue
                ED.append((a,c,L,n))
        for l in(0,1):
            b=B(l)
            for a,c,L,n in ED:
                m=(a+c)/2;y=min(dem(*a),dem(*c))-S.y;e=c-a;D=2.5;k=max(1,int(round(L/4.3)));w=L/k
                with b.at(m[0]-S.x,y,m[1]-S.z,float(np.degrees(np.arctan2(-e[1],e[0])))):
                    b.box(L+.1,1.15,.30,0,3.05,D-.15,PLASTER,RED_,bottom=True);b.box(L+.3,.12,D+.25,0,4.2,D/2,PLASTER,LN,bottom=True);b.quad((-L/2,3.1,0),(L/2,3.1,0),(L/2,3.1,D),(-L/2,3.1,D),PLASTER,(.30,.10,.07));b.box(L+.1,.22,D+.3,0,-.10,D/2,CONC,(.34,.31,.27))
                    for sx in(-1,1): b.box(.30,1.15,D-.3,sx*(L/2-.10),3.05,D/2-.1,PLASTER,RED_,bottom=True)
                    for i in range(k+1): x=min(max(-L/2+i*w,-L/2+.25),L/2-.25);b.box(.50,3.1,.42,x,.08,D-.22,PLASTER,RED_);b.box(.62,3.1,.14,x,.08,.27,PLASTER,YE)
                    b.quad((-L/2,0,.22),(L/2,0,.22),(L/2,3.1,.22),(-L/2,3.1,.22),PLASTER,YE)
                    for i in range(k):
                        x=-L/2+(i+.5)*w
                        if i%3==1: b.box(1.5,2.35,.06,x,.12,.25,GLASS,(.035,.04,.045));l or [b.box(.06,2.35,.10,x+u,.12,.27,PLASTER,LN) for u in(-.75,0,.75)]
                        else: glazing(b,x-w/2+.75,x+w/2-.75,1.0,2.5,.25,3)
                if l==0: S.solids.append([[round(float(q),1) for q in p] for p in(a,c,c+n*D,a+n*D)]);S.tops.append(4.3)
            lods.append(b)
        return S
    return {'ghs_mess':quess,'ghs_dove':hall('Blue Dove Mess',D_,13.5,3,4.9,(-.3535,-.9354),col=(.56,.20,.075),sign='MESS',roof=turf),
        'ghs_annex':hall('Blue Dove Annex',GHSF,13.6,4,3.9,glass=False,roof=plant),'ghs_services':hall('Hostel Services',GHSE,9.4,2,4.6,glass=False,roof=heaters),'ghs_yard0':hall('Hostel Yard',GHSH[0],4.2,1,3.3,glass=False),'ghs_yard1':hall('Hostel Yard',GHSH[1],4.2,1,3.3,glass=False),'ghs_canopy':canopy,'ghs_arcade':arcade}
