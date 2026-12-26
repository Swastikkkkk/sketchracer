# The new hostel ground behind Joggers Park and the two messes of the hostels, run inside models.py. The towers themselves are ordinary buildings (campus.py EXTRA); here are the low ones whose roofs one sees from above.
# Known: both messes and their gyms are named on OpenStreetMap, three floors each; solar panels on one roof, three turf pitches on the other, kitchen plant on the annex and heaters on the services, off the satellite picture of 2026. The first mess follows photographs (see quess); of the second none was found: its walls take the ochre of the campus, plain
def ghs_all():
    GREEN=(.016,.050,.022);SHEET=(.60,.61,.60);DUCT=(.46,.47,.47);LT=(.52,.49,.43)
    def hall(name,R,H,fl,gf,front=None,col=OCH,sign=None,glass=True,roof=None):
        def f(lods):
            r=np.array(R,float);r=r[:-1] if np.allclose(r[0],r[-1]) else r;c=shapely.Polygon(r).centroid;S=Site(name,c.x,c.y,base(r),1500,200);g=shapely.Polygon(r);S.solid(g,H);fh=(H-.9-gf)/max(1,fl-1)
            for l in(0,1):
                b=B(l);q=S.loc(r);b.prism(q,H-.95,H-.9,CONC,LT,wall=False)
                for L in walls(b,q):
                    M=b.M;mid=(M@np.array([L/2,0,0,1.]))[[0,2]]+[S.x,S.z];nn=(M@np.array([0,0,1.,0]))[[0,2]];fr=front is not None and nn@np.array(front)>.9;n=max(1,int(round(L/5.2)));w=L/n
                    b.quad((0,-1.5,0),(L,-1.5,0),(L,H,0),(0,H,0),PLASTER,col);b.quad((L,H,-.28),(0,H,-.28),(0,H-.95,-.28),(L,H-.95,-.28),PLASTER,col);b.quad((0,H,0),(L,H,0),(L,H,-.28),(0,H,-.28),PLASTER,CRM)
                    b.box(L+.2,.30,.30,L/2,gf-.15,.08,PLASTER,OCD,bottom=True);b.box(L+.2,.22,.24,L/2,H-1.15,.06,PLASTER,OCD,bottom=True)
                    for i in range(n):
                        x=(i+.5)*w
                        if glass and L>12: # the dining hall: glass from knee height to the beam between plain piers
                            glazing(b,x-w/2+.55,x+w/2-.55,.45,gf-.55,.05,3,mid=gf-1.55);b.box(.8,gf-.15,.26,i*w+.4 if i==0 else i*w,0,.13,PLASTER,OCD);i==n-1 and b.box(.8,gf-.15,.26,L-.4,0,.13,PLASTER,OCD)
                        elif L>5: glazing(b,x-w*.3,x+w*.3,gf-1.75,gf-.75,.05,3)
                        for k in range(fl-1):
                            y=gf+k*fh+1.0
                            if L>5: glazing(b,x-w/2+.7,x+w/2-.7,y,y+min(1.6,fh-1.5),.05,3);b.lod or b.box(w-1.1,.12,.5,x,y+min(1.6,fh-1.5)+.12,.25,PLASTER,CRM,bottom=True)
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
            for i in range(BY): # cut corners, the edge of the upper floor and its rail
                a,e=(W_ if i==0 else i*P+W_/2),(A_-W_ if i==BY-1 else (i+1)*P-W_/2)
                for u,k in((a,1),(e,-1)): t=[(X(u),T,.01),(X(u),T-.95,.01),(X(u+k*.95),T,.01)];n=np.cross(np.subtract(t[1],t[0]),np.subtract(t[2],t[0]))[2];b.tri([t if n>0 else t[::-1]],PLASTER,COR)
                bx(a,e,M1-M0,.35,M0,-.35,PLASTER,LED,bottom=True)
                for y in(M1+1.02,) if l else (M1+1.02,M1+.74,M1+.48,M1+.22): bx(a,e,.05 if y>M1+1 else .025,.05,y,-.30,STEEL,(.10,.10,.105),bottom=True)
                l or [b.box(.05,1.05,.05,X(a+(e-a)*(j+.5)/6),M1,-.30,STEEL,(.10,.10,.105)) for j in range(6)]
            for y,col in((M0,DIM),(T-.02,DIM)): a,e=sorted((X(0),X(A_)));b.quad((a,y,-D),(e,y,-D),(e,y,-.1),(a,y,-.1),PLASTER,col) # ceilings
            a,e=sorted((X(0),X(A_)));b.quad((a,F0,-.02),(e,F0,-.02),(e,F0,-D),(a,F0,-D),PLASTER,(.56,.47,.30));b.quad((a,M1,-.35),(e,M1,-.35),(e,M1,-D),(a,M1,-D),PLASTER,(.45,.38,.26))
            qd(D,A_,F0,T,-D,PLASTER,(.60,.54,.40));k=X(A_)-.02*(1 if west else -1);w=[(k,F0,0),(k,F0,-D),(k,T,-D),(k,T,0)];b.quad(*(w if west else w[::-1]),PLASTER,YEL)
            if not l:
                for i in range(1,BY*2): # painted columns, tables and chairs
                    for z in(-4.6,-9.): 
                        for y0,y1 in((F0,M0),(M1,T)): b.lathe([(.42,y0),(.42,y1)],10,PLASTER,[(.045,.17,.34),(.035,.17,.085),(.55,.50,.42),(.40,.07,.05)][(i+int(z))%4],X(i*P/2),z)
                rt=np.random.default_rng(4+west)
                for u in np.arange(2.6,A_-1.5,3.):
                    for z in(-2.4,-6.8):
                        x=X(u);b.box(1.8,.05,.80,x,F0+.72,z,PLASTER,YEL,bottom=True);b.box(.08,.72,.5,x,F0,z,STEEL,(.35,.35,.35))
                        for i,j in((-.5,1),(.5,1),(-.5,-1),(.5,-1)): q=(.56,.19,.05) if rt.random()<.75 else (.60,.46,.26);b.box(.42,.05,.40,x+i,F0+.42,z+j*.72,PLASTER,q,bottom=True);b.box(.40,.42,.05,x+i,F0+.47,z+j*.93,PLASTER,q);b.box(.05,.42,.05,x+i,F0,z+j*.72,STEEL,(.4,.4,.4))
            bx(-1.0,A_,.42,1.0,LE,.5,PLASTER,LED,bottom=True);bx(-1.8,A_,.30,1.8,H-.62,.9,PLASTER,ROOF,bottom=True) # the ledge, and the roof that reaches out
            for u0,u1 in((1.3,6.9),(8.1,13.7),(17.2,18.6),(19.8,21.2),(22.4,23.8)): a,e=sorted((X(u0),X(u1)));glazing(b,a,e,8.55,11.9,.05,max(1,int((e-a)/1.4)),mid=10.9)
            for u in(.55,7.5,14.2,16.7,19.2,21.8,24.4): bx(u-.38,u+.38,4.0,.22,8.2,.11,PLASTER,ORA)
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
    return {'ghs_mess':quess,'ghs_dove':hall('Blue Dove Mess',D_,13.5,3,4.9,(-.3535,-.9354),sign='MESS',roof=turf),
        'ghs_annex':hall('Blue Dove Annex',GHSF,13.6,4,3.9,glass=False,roof=plant),'ghs_services':hall('Hostel Services',GHSE,9.4,2,4.6,glass=False,roof=heaters),'ghs_yard0':hall('Hostel Yard',GHSH[0],4.2,1,3.3,glass=False),'ghs_yard1':hall('Hostel Yard',GHSH[1],4.2,1,3.3,glass=False),'ghs_canopy':canopy,'ghs_arcade':arcade}
