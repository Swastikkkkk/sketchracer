# The new hostel ground behind Joggers Park and the two messes of the hostels, run inside models.py. The towers themselves are ordinary buildings (campus.py EXTRA); here are the low ones whose roofs one sees from above.
# Known: both messes and their gyms are named on OpenStreetMap, three floors each; solar panels on one roof, three turf pitches on the other, kitchen plant on the annex and heaters on the services, off the satellite picture of 2026. No photograph of the fronts was found: walls take the ochre of the campus, plain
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
    return {'ghs_mess':hall('Hostel Mess',A,13.3,3,4.9,(.3535,.9354),sign='MESS',roof=sun),'ghs_dove':hall('Blue Dove Mess',D_,13.5,3,4.9,(-.3535,-.9354),sign='MESS',roof=turf),
        'ghs_annex':hall('Blue Dove Annex',GHSF,13.6,4,3.9,glass=False,roof=plant),'ghs_services':hall('Hostel Services',GHSE,9.4,2,4.6,glass=False,roof=heaters),'ghs_yard0':hall('Hostel Yard',GHSH[0],4.2,1,3.3,glass=False),'ghs_yard1':hall('Hostel Yard',GHSH[1],4.2,1,3.3,glass=False),'ghs_canopy':canopy}
