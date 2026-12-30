# What Street View of April 2026 shows beside the road and was still missing, run inside models.py after ghs.py: the gate of Joggers Park, the front of Janak, the walls and stalls at the liquor shop, Stoa and the way out to the highway, the benches before B8.
# Places were worked out from the pictures: the foot of a thing below the horizon gives its distance (the camera stands 2.5 m high), its column the direction. Good to a metre or two. Boards carry plain lettering
def st_bench(b,x,z,ry=0,y=0): # red planks on pale concrete frames, seat to +z
    with b.at(x,y,z,ry):
        for u in(-.62,.62): b.box(.12,.44,.46,u,-.05,0,CONC,(.52,.47,.40));b.box(.12,.62,.12,u,.38,-.22,CONC,(.52,.47,.40))
        if b.lod: b.box(1.75,.05,.42,0,.42,.02,PLASTER,(.46,.075,.05),bottom=True);b.box(1.75,.36,.05,0,.54,-.19,PLASTER,(.46,.075,.05),bottom=True)
        else: [b.box(1.8,.045,.12,0,.42,-.13+i*.15,PLASTER,(.48,.08,.052),bottom=True) for i in range(3)];[b.box(1.8,.12,.045,0,.55+i*.17,-.17,PLASTER,(.48,.08,.052),bottom=True) for i in range(3)]
def st_board(b,x,z,w,h,y,col,legs=(.05,.05,.05),r=0): # a flex board on two iron legs
    with b.at(x,0,z,r): b.box(w,h,.06,0,y,0,PLASTER,col,bottom=True);[b.box(w+.08,.05,.1,0,v,0,STEEL,legs,bottom=True) for v in(y-.03,y+h-.02)];[b.box(.06,y+h+.3,.06,u*(w/2-.1),-.3,-.06,STEEL,legs) for u in(-1,1)]
JGO=GU*-63.+GV*271.2 # the gate of the lane behind Joggers Park
def jgate(lods):
    rail,flat=VIPK['rail'],VIPK['flat'];S=Site('Joggers Park Gate',JGO[0],JGO[1],dem(*JGO),1200,220);RY=110.7;c,s=np.cos(np.radians(RY)),np.sin(np.radians(RY));wd=lambda a,e:(S.x+a*c+e*s,S.z-a*s+e*c);gy=lambda a,e:dem(*wd(a,e))-S.y;P=shapely.Polygon;OG=(.72,.335,.065);r=np.random.default_rng(3);PX=(-4.75,4.75,-12.6,-16.4,14.2)
    box=lambda x,z,w,d,h:S.solid(P([wd(x+u*w/2,z+v*d/2) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]),h)
    ends=[(np.array((x,0.)),np.array(q)) for x,q in((-16.4,(-20.5,8.6)),(14.2,(20.5,8.6)))]
    for l in(0,1):
        b=B(l)
        with b.at(0,0,0,RY):
            for x in PX: # square ochre piers, a groove below the top and one above the foot
                y=gy(x,0);h=3.35 if abs(x)<13 else 3.7;b.box(1.05,h+.3,1.05,x,y-.3,0,PLASTER,OG)
                if not l: [b.box(1.07,.045,1.07,x,y+v,0,PLASTER,(.42,.18,.03),bottom=True) for v in(.55,h-.55)]
                b.box(1.10,.07,1.10,x,y+h,0,PLASTER,(.60,.27,.05),bottom=True)
            for x0,x1 in((-12.1,-9.4),(5.3,8.2),(8.9,13.7)): rail(b,x0,x1,0,gy((x0+x1)/2,0))
            rail(b,-8.7,-5.3,0,gy(-7,0))
            y=gy(-14.5,-1.2);b.box(2.7,2.6,2.4,-14.5,y-.1,-1.3,PLASTER,(.055,.06,.07));b.box(3.1,.14,2.8,-14.5,y+2.5,-1.2,PLASTER,(.35,.33,.30),bottom=True);b.box(1.2,.9,.05,-14.9,y+1.1,-.07,GLASS,(.10,.13,.15),bottom=True);b.box(.7,2.0,.05,-13.7,y,-.07,PLASTER,(.22,.20,.18)) # the guard's cabin between the two piers
            for p,q in ends: # the wall comes forward to the line along the street
                d=q-p;L=float(np.hypot(*d));m=(p+q)/2
                with b.at(m[0],gy(*m),m[1],float(np.degrees(np.arctan2(-d[1],d[0])))): rail(b,-L/2,L/2)
            for cx,w in((-7.9,3.6),(8.4,4.4)): # two green islands with white kerbs, a tree on each
                isl=af.scale(shapely.Point(cx,2.6).buffer(1,12),w,1.75);flat(b,isl,.14,gy,GRASS,(.085,.145,.03),(.62,.60,.55),.12);leafy(b,cx,2.6,6.6,r,gy(cx,2.6),1.25)
            for e in(1,-1): # the trees of the lane inside
                for i in range(6 if not l else 3): k=i if not l else i*2;z=-8-k*9.;x=e*6.2;leafy(b,x,z,5.2+.5*(k%3),r,gy(x,z),1.15)
        lods.append(b)
    for x in PX: box(x,0,1.1,1.1,3.4)
    for x0,x1 in((-12.1,-9.4),(-8.7,-5.3),(5.3,8.2),(8.9,13.7)): box((x0+x1)/2,0,x1-x0,.35,2.4)
    box(-14.5,-1.3,2.8,2.5,2.6);[box(cx,2.6,.5,.5,4) for cx in(-7.9,8.4)];[box(e*6.2,-8-k*9.,.4,.4,4) for e in(1,-1) for k in range(6)]
    for p,q in ends: S.solid(shapely.LineString([wd(*p),wd(*q)]).buffer(.18,cap_style=2),2.4)
    p=wd(0,0);GLIST.append([round(float(v),2) for v in(p[0],p[1],dem(*p),RY,8.45)]+[2]);q=GU*-54.5+GV*271.2;GATES.append((q[0],q[1],21.));return S
def janakf(b,rng,H): # the side of Janak to the lane: blue board, grey sheet on the left, three pierced posts, benches inside, purple boards round the corner
    l=b.lod;sg=H['sign'];JAL=(.42,.27,.23);NV=(.030,.055,.26);PU=(.20,.045,.27)
    sheets(b,-5.0,5.0,-2.6,3.15,.35,2.95,(.30,.27,.23),rng,.9,.06);rags(b,-4.6,1.4,-2.4,3.2,.2,3.06,(.40,.37,.32),rng);rags(b,1.4,4.8,-2.4,3.2,.2,3.06,(.30,.28,.25),rng)
    if not l:
        for i in range(22): p=(rng.uniform(-4.8,4.6),3.12+rng.uniform(0,.12),rng.uniform(-2.3,.3));a=rng.uniform(0,3.1);b.bar(p,(p[0]+np.cos(a)*1.7,p[1]+rng.uniform(-.02,.16),p[2]+np.sin(a)*.6),.035,PLASTER,(.24,.17,.11),3)
    for x in(-4.8,-2.3,4.75): b.cyl(.055,3.1,x,-.2,.3,PLASTER,WOOD if x<4 else (.30,.17,.09),6)
    b.cyl(.05,4.1,4.75,-.1,.3,PLASTER,(.30,.17,.09),6);b.tri([[(4.75,4.0,.3),(4.95,3.55,.3),(4.75,3.45,.3)],[(4.75,4.0,.3),(4.75,3.45,.3),(4.95,3.55,.3)]],PLASTER,(.70,.20,.02)) # the little flag on the corner post
    cloth(b,-4.8,-2.4,1.75,3.0,.38,(.25,.235,.215),rng,.14)
    b.box(7.0,1.02,.07,1.22,2.02,.42,PLASTER,NV,bottom=True);b.box(1.7,.98,.02,3.82,2.04,.465,PLASTER,(.66,.58,.42),bottom=True) # cream end of the board with a round face on it
    if not l: shape(b,[(3.95+np.cos(t)*.30,2.52+np.sin(t)*.34) for t in np.arange(16)*np.pi/8],.485,.012,PLASTER,(.80,.62,.42));b.box(.34,.07,.012,3.95,2.42,.50,PLASTER,(.05,.04,.04),bottom=True);b.box(.56,.12,.012,3.95,2.80,.50,PLASTER,(.05,.04,.04),bottom=True)
    sg('JANAK',.1,.47,2.75,3.6,.60);sg('CHOTI THADI',.2,.47,2.26,4.9,.50);sg('Since 2012',3.4,.485,2.93,.75,.13)
    def jali(x,z,h=1.95,w=.74,a=0): # precast lattice, set upright as a post
        with b.at(x,H['gy'](x,z),z,a):
            if l: b.box(w,h,.13,0,0,0,CONC,tuple(np.array(JAL)*.75));return
            for i in range(5): b.box(.055,h,.14,-w/2+.03+i*(w-.06)/4,0,0,CONC,JAL)
            for j in range(12): b.box(w,.055,.13,0,j*(h-.055)/11,0,CONC,JAL,bottom=True)
    for x,z,a in((-4.9,1.25,4),(-2.35,1.05,-5),(4.1,1.55,7)): jali(x,z,1.95,.74,a);H['solid'](x,z,.8,.35,1.9)
    b.box(9.4,2.7,.08,0,0,-2.6,PLASTER,(.09,.065,.10));b.box(.9,1.95,.75,2.9,.05,-.55,PLASTER,(.62,.58,.50));l or [b.box(.02,1.7,.02,2.9+u,.2,-.165,PLASTER,(.35,.32,.28)) for u in(-.42,0,.42)] # white cupboard
    b.box(1.15,1.05,.6,1.5,.05,-.5,PLASTER,(.62,.10,.03));b.box(1.0,.5,.02,1.5,.42,-.19,PLASTER,(.72,.45,.04),bottom=True) # red and yellow chest
    b.box(1.4,.95,.05,.05,.3,-.65,PLASTER,(.05,.06,.09),bottom=True);l or poster(b,.05,1.3,.35,1.2,-.62,'text',rng,(.10,.20,.34))
    b.box(.10,2.4,.6,-2.25,0,-.2,PLASTER,PU);b.box(2.3,.95,.6,-3.5,0,-1.3,PLASTER,(.16,.10,.09));b.box(2.5,.05,.75,-3.5,.95,-1.25,PLASTER,(.30,.22,.17))
    if not l:
        [bottles(b,-4.4,2.2,h+.03,-2.4,rng,.14) for h in(1.1,1.5,1.9)];[b.box(6.8,.03,.3,-1.1,h,-2.4,PLASTER,WOOD,bottom=True) for h in(1.1,1.5,1.9)];[packets(b,.9+i*.25,1.35,1.95,-.1,rng) for i in range(8)];b.cyl(.27,.62,-3.4,.0,.35,PLASTER,(.03,.10,.38),10);b.cyl(.22,.5,-2.9,.0,.55,PLASTER,(.03,.10,.38),10)
    for x,z,w in((-.7,.35,1.5),(.5,.75,1.3)): # purple benches and low tables
        b.box(w,.06,.36,x,.44,z,PLASTER,(.30,.12,.30),bottom=True);l or [b.box(.07,.44,.3,x+u*(w/2-.1),0,z,PLASTER,(.26,.10,.26)) for u in(-1,1)]
    b.box(1.1,.06,.6,-.9,.72,-.35,PLASTER,WOOD,bottom=True);l or [b.box(.06,.72,.06,-.9+u*.48,0,-.35+v*.24,PLASTER,WOOD) for u in(-1,1) for v in(-1,1)]
    b.box(.07,.95,2.9,4.86,1.98,-1.1,PLASTER,PU,bottom=True) # round the corner
    with b.at(4.9,0,-1.1,90): l or [b.box(.75,.42,.012,-.95,2.05,.015,PLASTER,(.72,.52,.05),bottom=True),b.box(.55,.34,.012,1.05,2.05,.015,PLASTER,(.72,.52,.05),bottom=True)]
    sg('ROOMS FOR STUDENTS',4.93,-1.1,2.66,2.5,.36,90);b.box(.08,2.4,.10,4.8,0,-2.5,PLASTER,PU)
    for x,z,q,u in((3.2,2.5,.62,.5),(5.1,2.9,.85,1.1)): # two boulders
        n=9;R=np.random.default_rng(int(q*100));rr=R.uniform(.8,1.12,n);t=np.arange(n)*2*np.pi/n;T=[np.stack([x+np.cos(t+u)*rr*q*k,0*t+y*q+H['gy'](x,z),z+np.sin(t+u)*rr*q*.75*k],1) for y,k in((-.2,1.05),(.38,1.0),(.70,.62),(.80,.05))]
        for A,C in zip(T[:-1],T[1:]):
            for i in range(n): j=(i+1)%n;b.quad(tuple(A[j]),tuple(A[i]),tuple(C[i]),tuple(C[j]),CONC,tuple(np.array((.30,.235,.17))*R.uniform(.75,1.2)))
        H['solid'](x,z,q*1.7,q*1.3,.7)
    H['solid'](0,-1.3,9.6,2.4,2.8)
def shed(b,rng,H): # opposite the liquor shop: a stall under striped sheets, printed net along its front, bags of rubbish, the long wall of blocks and the leaning pole
    l=b.lod;gy=H['gy']
    n=11 if not l else 5
    for i in range(n): x0,x1=-4.6+9.4*i/n,-4.6+9.4*(i+1)/n;y=.03*(i%2);b.quad((x0,3.0+y,1.2),(x1,3.0+y,1.2),(x1,3.55+y,-3.4),(x0,3.55+y,-3.4),13,(.10,.25,.45) if i%3 else (.55,.55,.52));b.quad((x0,2.99+y,1.2),(x0,3.54+y,-3.4),(x1,3.54+y,-3.4),(x1,2.99+y,1.2),13,(.22,.22,.21))
    for x in(-4.4,-.2,4.6): b.cyl(.05,3.3,x,-.3,1.05,STEEL,(.13,.07,.05),6)
    b.box(4.0,2.9,3.2,2.9,-.2,-1.9,PLASTER,(.40,.36,.31));b.box(2.6,2.3,.06,2.9,.1,-.27,STEEL,(.23,.16,.11));l or [b.box(2.6,.03,.03,2.9,.2+i*.16,-.235,STEEL,(.13,.09,.06)) for i in range(14)]
    for x0,x1 in((-4.3,-.3),(-.1,4.5)): b.box(x1-x0,1.35,.04,(x0+x1)/2,.12,1.1,PLASTER,(.060,.078,.022),bottom=True);l or [b.box(rng.uniform(.3,1.1),.05,.012,rng.uniform(x0+.6,x1-.6),.3+rng.uniform(0,1.0),1.125,PLASTER,(.17,.19,.09),bottom=True) for _ in range(18)]
    b.box(.42,.42,.012,-2.9,.9,1.13,PLASTER,(.72,.71,.68),bottom=True);l or b.box(.26,.26,.012,-2.9,.98,1.14,PLASTER,(.08,.08,.08),bottom=True)
    rags(b,-6.4,-3.6,-1.6,2.1,.8,1.0,(.02,.17,.09),rng,.25);cloth(b,-8.6,-6.9,.2,1.7,-2.6,(.02,.20,.10),rng,.16);b.box(1.9,.42,.4,-5.6,0,1.5,PLASTER,(.16,.07,.05))
    for i in range(16 if not l else 5): x,z=-7.4+rng.normal(0,1.1),.4+rng.normal(0,.7);q=rng.uniform(.22,.42);b.lathe([(q*.7,-.05),(q,q*.5),(q*.8,q*1.1),(q*.2,q*1.5)],7,PLASTER,[(.62,.60,.56),(.55,.53,.50),(.10,.16,.34),(.66,.64,.60)][i%4],x,z)
    if not l: sacks(b,-6.3,1.9,rng,9);sacks(b,-8.3,1.3,rng,8)
    W0,W1=(-5.0,-4.6),(-36.,-3.4);blockwall(b,W1,W0,2.45,rng,(.36,.33,.29));H['line'](W1,W0,2.4)
    b.bar((-10.8,-.3,.3),(-9.4,9.6,.3),.17,PLASTER,(.20,.13,.08),7);b.bar((-10.9,8.5,.3),(-8.1,8.9,.3),.10,PLASTER,(.20,.13,.08),5);pylon(b,-7.6,-.6,9.2,.1);H['solid'](-10.7,.3,.4,.4,8);H['solid'](-7.6,-.6,.4,.4,8);b.box(.62,1.2,.03,-10.6,.9,.45,PLASTER,(.62,.30,.10),bottom=True);l or b.box(.5,.5,.012,-10.6,1.3,.47,PLASTER,(.70,.60,.35),bottom=True)
    for i in range(12): x=-12-i*2.0;shrub(b,x,gy(x,-2.2)-.1,-2.2+rng.uniform(-.5,.6),rng.uniform(.8,1.35),1,l,rng,1)
    H['solid'](0,-1.2,9.2,4.6,3.2)
def stoawall(b,rng,H): # across the lane from the red wall: stained cream plaster over a kerb of stone, then a stall under thatch
    l=b.lod;gy=H['gy'];CW=(.62,.54,.42)
    for x0,x1 in((-13.5,-4.6),(-4.4,4.2),(4.4,13.2)):
        y=gy((x0+x1)/2,0);b.box(x1-x0,2.95,.24,(x0+x1)/2,y-.5,0,19,CW);b.box(x1-x0+.1,.10,.34,(x0+x1)/2,y+2.45,0,19,(.56,.49,.39),bottom=True)
    for x in(-13.5,-4.5,4.3,13.2): b.box(.42,3.05,.40,x,gy(x,0)-.5,0,19,CW)
    b.box(26.6,.42,.30,0,-.3,1.25,CONC,(.40,.31,.23));H['line']((-13.6,0),(13.4,0),2.5)
    y=gy(16.4,-1.2);[b.cyl(.06,2.3,x,y-.1,z,PLASTER,WOOD,6) for x in(14.6,18.2) for z in(-2.6,.1)]
    b.quad((14.2,y+2.15,.5),(18.6,y+2.15,.5),(18.6,y+2.55,-2.9),(14.2,y+2.55,-2.9),PLASTER,(.30,.23,.15));b.quad((14.2,y+2.1,.5),(14.2,y+2.5,-2.9),(18.6,y+2.5,-2.9),(18.6,y+2.1,.5),PLASTER,(.16,.12,.08))
    l or [b.bar((14.3+i*.36,y+2.2+rng.uniform(0,.08),.65),(14.3+i*.36+rng.uniform(-.2,.2),y+2.62,-3.0),.04,PLASTER,tuple(np.array((.34,.27,.17))*rng.uniform(.6,1.3)),3) for i in range(13)]
    b.box(3.4,1.0,.06,16.4,y,.05,PLASTER,(.10,.15,.04),bottom=True);b.box(3.4,.95,.7,16.4,y,-1.6,PLASTER,(.24,.18,.12));H['solid'](16.4,-1.2,4.0,3.0,2.3)
    for i in range(7): shrub(b,14.8+i*.55,y,.55+rng.uniform(-.1,.2),.55,0,l,rng);
    leafy(b,14.0,-.9,4.6,rng,y,1.0)
def wayout(b,rng,H): # between the shops and the green board. z runs down the road to the highway, x to the side of the outlet: its bare cement walls behind a row of trees, across the road the low wall of the field and two boards
    l=b.lod;gy=H['gy'];sg=H['sign'];CE=(.37,.335,.29)
    for x,z,L,r in((9.71,8.99,26.3,-93.85),(20.17,-3.45,19.3,176.2)):
        with b.at(x,0,z,r):
            y=gy(x,z);n=3;w=L/n
            for i in range(n): b.box(w,9.75,.10,-L/2+(i+.5)*w,y-.5,.07,19,tuple(np.array(CE)*(1,.93,1.05)[i]))
            [b.box(L,.10,.14,0,y+v,.09,CONC,(.27,.25,.22),bottom=True) for v in(3.1,6.2)];b.box(L+.3,.16,.4,0,y+9.2,.0,CONC,(.33,.30,.26),bottom=True);l or [b.cyl(.06,8.8,x_,y,.2,PLASTER,(.16,.15,.14),6) for x_ in(-L*.32,L*.27)]
            if r<0:
                for x_,c in((-8.2,(.20,.05,.24)),(1.6,(.50,.10,.07))): b.box(1.5,2.0,.05,x_,y+2.4,.16,PLASTER,c,bottom=True);l or poster(b,x_,1.3,y+2.5,y+4.3,.20,'text',rng,c)
    for i in range(7): x,z=6.9-.25*(i%2),-9.5+i*4.3;(l and i%2) or leafy(b,x,z,6.4+(i%3)*.7,rng,gy(x,z),.95);H['solid'](x,z,.4,.4,4)
    A,C=np.array((-21.8,-36.5)),np.array((-14.,20.7))
    for i in range(9): p,q=A+(C-A)*i/9,A+(C-A)*(i+1)/9;m=(p+q)/2;y=gy(*m);seg(b,p,q,y+1.15,.38,(.52,.43,.32),mat=19);H['line'](p,q,1.15)
    if not l:
        for i in range(26): t=rng.random();m=A+(C-A)*t;shrub(b,m[0]+rng.uniform(.4,1.8),gy(*m)-.1,m[1],rng.uniform(.5,.95),1,l,rng,1)
    y=gy(-15.6,-9.5);st_board(b,-15.6,-9.5,2.5,3.2,y+.75,(.55,.035,.03),r=150)
    for t,h,v,w in(('BOYS',.45,3.35,1.5),('PREMIUM HOSTEL',.30,2.85,2.2),('AC ROOMS  WI-FI  MEALS',.17,1.9,2.2),('BOOK NOW',.26,1.25,1.6)): sg(t,-15.6+.05*np.sin(np.radians(150)),-9.5+.05*np.cos(np.radians(150)),y+v,w,h,150)
    H['solid'](-15.6,-9.5,2.4,.3,3.5,150);y=gy(-9.4,21);[b.cyl(.14,6.2,-9.4+u,y-.3,21,STEEL,(.45,.46,.46),8) for u in(-2.2,2.2)];b.box(6.6,3.4,.22,-9.4,y+5.7,21,PLASTER,(.66,.66,.64),bottom=True);[b.box(1.5,.35,.24,-9.4+u,y+v,21,PLASTER,(.60,.06,.05),bottom=True) for u,v in((-2.6,5.6),(2.6,8.9),(-2.6,8.9))];sg('STUDENT HOSTEL',-9.4,20.86,y+7.5,5.2,.8,180);sg('Rooms near the campus',-9.4,20.86,y+6.6,4.2,.36,180);[H['solid'](-9.4+u,21,.5,.5,6) for u in(-2.2,2.2)]
def b8front(lods): # the red benches along the fence before B8 to B10, where the pictures have them
    C=np.array((-84.6,-41.5));ax=np.array((-.94,.342));rt=np.array((-.342,-.94));W=shapely.LineString([(-129.7,-102),(-115.3,-57.8),(-98.6,-25.4),(-92,-12)]);S=Site('Benches',-107,-42,dem(-107,-42),420,120)
    P=[]
    for r in(-19.5,-16.8,-4.2,6.8,16.5,27,38):
        g=shapely.LineString([C+rt*r,C+rt*r+ax*60]).intersection(W)
        if g.geom_type=='Point': s=W.project(g);a,c=(np.array(W.interpolate(s+d).coords[0]) for d in(-.5,.5));t=(c-a)/np.hypot(*(c-a));n=np.array((-t[1],t[0]));n=n if n@(C-np.array((g.x,g.y)))>0 else -n;P.append((np.array((g.x,g.y))+n*1.35,float(np.degrees(np.arctan2(*n)))))
    for l in(0,1):
        b=B(l)
        for q,a in P: st_bench(b,q[0]-S.x,q[1]-S.z,a,dem(*q)-S.y)
        lods.append(b)
    for q,a in P: S.solid(shapely.Point(*q).buffer(.75,2),.9)
    return S
def schoolside(b,rng,H): # past the school: two neems by the road and the painted boards on iron legs between them; opposite, red and yellow chairs before the snack stalls
    l=b.lod;gy=H['gy'];sg=H['sign']
    for x,z,h in((119.9,592.5,7.4),(115.6,604.5,6.8)): leafy(b,x-118,z-590,h,rng,gy(x-118,z-590),1.1);H['solid'](x-118,z-590,.5,.5,5)
    for x,z,c,t in((116.6,597.5,(.62,.16,.24),'COACHING'),(114.3,603.,(.52,.05,.05),'MEDICAL STORE')): y=gy(x-118,z-590);st_board(b,x-118,z-590,1.9,2.5,y+.8,c,r=160);l or poster(b,0,0,0,0,0,'text',rng) if 0 else None;sg(t,x-118+.05*np.sin(np.radians(160)),z-590+.05*np.cos(np.radians(160)),y+2.7,1.7,.32,160)
def st_chairs(lods):
    S=Site('Snack tables',104.6,571.,dem(104.6,571.),240,90);r=np.random.default_rng(4)
    for l in(0,1):
        b=B(l)
        for i,(x,z) in enumerate(((0,0),(-1.4,3.6),(1.2,-3.8))):
            y=dem(S.x+x,S.z+z)-S.y;table(b,x,z,y,(.60,.10,.06))
            for k in range(4):
                a=k*90+r.uniform(-20,20)
                with b.at(x,0,z,a): chair(b,0,.80,1,y,((.62,.05,.04),(.60,.52,.03))[(i+k)%2])
        lods.append(b)
    return S
def street_all(): return {'jgate':jgate,'janakf':spot('Janak front',-177.3,-374.8,12.,janakf),'shed':spot('Stalls opposite the liquor shop',204.2,1014.,-37.,shed),'stoawall':spot('Lane wall',2.3,875.6,-91.,stoawall),'wayout':spot('Way out',643.,1396.,18.,wayout,1400,240),'b8front':b8front,'schoolside':spot('Dahmi Kalan Road boards',118.,590.,0,schoolside),'snacks':st_chairs}
