# The west side of Manipal University Road and the start of the market south of it, stall by stall. Places, widths, heights, colours and the names on the boards are read off the street panoramas
# of April 2026 (bearings from four standpoints); nothing is copied from a picture. Run inside models.py. Hostel advertisements stay without a name.
MK_BUL=((120.6,410.7),95.);MK_ROW=((127.3,477.5),83.5);MK_ST=((133.95,437.0),104.)
def mk_frame(o,ry): c,s=np.cos(np.radians(ry)),np.sin(np.radians(ry));o=np.array(o);return lambda a,e:o+np.array([c,-s])*a+np.array([s,c])*e
MK_GM=(.02,.16,.075);MK_PINK=(.62,.17,.16);MK_TILE=(.33,.095,.065);MK_REDS=(.42,.075,.06);MK_TIMB=(.17,.075,.035);MK_DK_=(.045,.047,.05)
def mk_sheets(b,x0,x1,zb,zf,yb,yf,cols,rng,step=.8): # sheets of corrugated tin from the back edge to the front one
    n=max(1,int(round((x1-x0)/step)));w=(x1-x0)/n;m=1 if b.lod else 8
    for i in range(n):
        U=x0+i*w+np.linspace(0,w*1.05,m+1);e=np.array([.018*(j%2) for j in range(m+1)])+.022*(i%2)+rng.uniform(-.012,.012);c=np.array(cols[int(rng.integers(len(cols)))])*rng.uniform(.8,1.15);hi=np.c_[U,yb+e,np.full(m+1,zb)];lo=np.c_[U,yf+e,np.full(m+1,zf)];b.grid(np.stack([lo,hi]),STEEL,c);b.grid(np.stack([lo-[0,.02,0],hi-[0,.02,0]]),STEEL,(.09,.09,.09),flip=True)
def mk_tinwall(b,x0,x1,y0,y1,z,col,rng,back=False): # upright corrugated sheets
    n=1 if b.lod else int((x1-x0)/.09);U=np.linspace(x0,x1,n+1);e=np.array([.016*(j%2) for j in range(n+1)]);P=np.stack([np.c_[U,np.full(n+1,y0),z+e],np.c_[U,np.full(n+1,y1),z+e]]);b.grid(P,STEEL,col);back and b.grid(P,STEEL,np.array(col)*.6,flip=True)
def mk_net(b,x0,x1,y0,y1,z,col,rng,sag=.12): # green shade cloth, hung slack between posts
    n=2 if b.lod else 14;m=1 if b.lod else 5;U=np.linspace(0,1,n+1);G=[]
    for j in range(m+1): v=j/m;G.append(np.c_[x0+(x1-x0)*U,y0+(y1-y0)*v-0*U-(sag*np.sin(U*np.pi*2)**2 if j==m else 0),z+.05*np.sin(U*31+v*3)*(1-v*.5)])
    P=np.stack(G);c=np.array(col);b.grid(P,PLASTER,c);b.grid(P,PLASTER,c*.8,flip=True)
def mk_plates(b,x0,x1,y0,y1,z,nx,ny,bg,rng): # a printed board with rows of dishes
    two(b,(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),13,bg,back=(.35,.34,.32))
    if b.lod: return
    sx,sy=(x1-x0)/nx,(y1-y0)/ny;r=min(sx,sy)*.38
    for i in range(nx):
        for j in range(ny):
            c=[(.55,.24,.05),(.50,.08,.03),(.62,.42,.10),(.20,.30,.05),(.42,.16,.06),(.60,.50,.30)][int(rng.integers(6))];a=np.arange(11)/10*2*np.pi;x,y=x0+(i+.5)*sx,y0+(j+.5)*sy
            for q,k,cc in((r,.006,(.62,.60,.56)),(r*.78,.011,c),(r*.35,.015,np.array(c)*rng.uniform(.4,1.5))): C=np.stack([x+q*np.cos(a),y+q*np.sin(a)*(.9 if q==r else .8),0*a+z+k],1);b.tri(np.stack([np.broadcast_to([x,y,z+k],(10,3)),C[:-1],C[1:]],1),13,cc)
            b.box(sx*.5,sy*.05,.004,x,y0+j*sy+sy*.03,z+.004,13,(.62,.60,.55) if sum(bg)<.6 else (.05,.05,.05))
def mk_shelf(b,x0,x1,y0,y1,z,rng,rows=4): # stacked goods on the back wall
    if b.lod: return
    for h in np.linspace(y0,y1,rows):
        b.box(x1-x0,.03,.30,(x0+x1)/2,h,z+.15,PLASTER,MK_TIMB,bottom=True);x=x0+.03
        while x<x1-.12: w=rng.uniform(.07,.2);H=rng.uniform(.10,.26);b.box(w*.92,H,.14,x+w/2,h+.03,z+.17,13,[(.55,.05,.04),(.62,.40,.05),(.05,.14,.45),(.60,.58,.52),(.05,.28,.10),(.45,.15,.03),(.35,.05,.25)][int(rng.integers(7))]);x+=w
def mk_drum(b,x,z,col,y=0,s=1): b.lathe([(.25*s,y),(.29*s,y+.25*s),(.29*s,y+.55*s),(.26*s,y+.85*s),(.20*s,y+.88*s),(.20*s,y+.92*s)],12,PLASTER,col,x,z);b.disc(.2*s,x,y+.92*s,z,PLASTER,np.array(col)*.7,10)
def mk_stool(b,x,z,col,y=0):
    b.box(.30,.03,.30,x,y+.43,z,13,col,bottom=True)
    if not b.lod: [b.bar((x+i*.16,y-.04,z+j*.16),(x+i*.12,y+.43,z+j*.12),.04,13,col,4) for i in(-1,1) for j in(-1,1)];[b.box(.28,.03,.02,x,y+.20,z+j*.145,13,col,bottom=True) for j in(-1,1)];[b.box(.02,.03,.28,x+j*.145,y+.20,z,13,col,bottom=True) for j in(-1,1)]
def mk_plank(b,x,z,L,y=0,col=MK_REDS): # long bench on steel legs
    b.box(L,.05,.32,x,y+.43,z,PLASTER,col,bottom=True);b.lod or [b.bar((x+i*(L/2-.1),y-.04,z+j*.12),(x+i*(L/2-.1),y+.43,z+j*.12),.035,STEEL,(.12,.12,.12),4) for i in(-1,1) for j in(-1,1)]
def mk_carpet(b,P,a0,a1,e0,e1,gy,cols,rng,step=.6,up=.045): # paving that follows the ground, stone by stone
    A=np.linspace(a0,a1,(2 if b.lod else int(round((a1-a0)/1.2)))+1);E_=np.linspace(e0,e1,(2 if b.lod else int(round((e1-e0)/1.2)))+1);Y=lambda a,e:gy(a,e)+up
    if b.lod: G=np.array([[(a,Y(a,e),e) for a in A] for e in E_[::-1]]);b.grid(G,CONC,cols[0]);return
    na,ne=int((a1-a0)/step),int((e1-e0)/step);sa,se=(a1-a0)/na,(e1-e0)/ne;T=[];C=[];H={}
    y=lambda i,j:H.setdefault((i,j),Y(a0+i*sa,e0+j*se));g=.008
    for i in range(na):
        for j in range(ne):
            if rng.random()<.012: continue # a missing stone
            x0,x1,z0,z1=a0+i*sa+g,a0+(i+1)*sa-g,e0+j*se+g,e0+(j+1)*se-g;p=[(x0,y(i,j+1),z1),(x1,y(i+1,j+1),z1),(x1,y(i+1,j),z0),(x0,y(i,j),z0)];T+=[(p[0],p[1],p[2]),(p[0],p[2],p[3])];C+=[np.array(cols[(i+j)%len(cols)] if rng.random()<.96 else cols[0])*rng.uniform(.80,1.1)]*2
    b.tri(np.array(T),CONC,np.array(C))
    for e,s in((e1,1),(e0,-1)): L=np.array([(a,Y(a,e),e) for a in A]);D=L-[0,.35,0];b.grid(np.stack([D,L]),CONC,np.array(cols[0])*.7,flip=s<0)
def mk_flyers(b,x0,x1,y0,y1,z,n,rng):
    if b.lod: return
    for _ in range(n): x,y,w,h=rng.uniform(x0,x1),rng.uniform(y0,y1),rng.uniform(.2,.34),rng.uniform(.16,.3);b.box(w,h,.004,x,y,z+.004,13,[(.62,.60,.55),(.62,.40,.05),(.08,.15,.42),(.55,.10,.05)][int(rng.integers(4))])
def mk_bulbul(lods): # pink board over a green porch, three wide red steps
    o,ry=MK_BUL;P=mk_frame(o,ry);S=Site('Bulbul Food Court',o[0],o[1],dem(*o),700,140);S.hide=[[125.3,421.8]];gy=lambda a,e:dem(*P(a,e))-S.y;n=P(0,1)-P(0,0)
    for l in(0,1):
        b=B(l);rng=np.random.default_rng(41);W=10.2
        with b.at(0,0,0,ry):
            f=max(gy(a,2.) for a in(-5,0,5))+.62
            b.box(W,f+.8,4.6,0,-.8,-2.3,CONC,MK_TILE);mk_carpet(b,P,-5.0,4.4,1.75,4.6,gy,[(.36,.13,.095),(.40,.15,.11),(.31,.11,.08)],rng,.3)
            for i in range(3): b.box(8.7,f-.18*(i+1)+.7,.42,-.6,-.7,.21+.42*i,CONC,(.40,.14,.10) if i%2 else(.36,.12,.085)) # steps
            b.quad((-.55,f-.62,1.9),(.10,f-.62,1.9),(.10,f+.02,.0),(-.55,f+.02,.0),CONC,(.55,.53,.49)) # the ramp for the scooters
            with b.at(0,f,0):
                b.box(W,2.75,.08,0,0,-3.6,PLASTER,MK_GM);b.box(.10,2.75,3.6,-W/2,0,-1.8,PLASTER,MK_GM);b.box(.14,3.0,4.4,W/2,-.2,-1.8,PLASTER,(.56,.33,.29));b.box(W,.03,4.4,0,2.72,-2.1,PLASTER,(.10,.09,.08),bottom=True)
                if not l:
                    for x in np.arange(-4.6,4.7,.62): b.box(.03,2.6,.03,x,.05,-3.54,PLASTER,(.012,.11,.05)) # battens
                mk_sheets(b,-W/2-.1,W/2+.1,-3.9,.55,2.95,2.80,[(.30,.31,.31),(.25,.26,.26)],rng)
                for x in(-4.7,-3.2,.35,3.1,4.6): b.box(.09,2.8,.09,x,0,-.12,STEEL,MK_DK_)
                b.box(.95,2.1,.05,1.75,0,-3.54,PLASTER,(.008,.008,.009));b.box(1.1,.08,.10,1.75,2.1,-3.52,PLASTER,(.02,.02,.02))
                b.box(1.7,.95,.05,-.8,1.0,-3.54,PLASTER,(.02,.022,.022));b.box(1.9,.05,.4,-.8,.95,-3.4,STEEL,(.40,.40,.39),bottom=True) # hatch of the kitchen
                for x,y,w,h,c in((-3.6,1.5,.5,.7,(.60,.55,.45)),(-2.6,1.45,.6,.8,(.55,.12,.06)),(.75,1.5,.5,.65,(.62,.42,.08)),(3.1,1.4,.75,.9,(.58,.56,.50)),(4.1,1.55,.5,.7,(.10,.18,.42))): b.box(w,h,.02,x,y,-3.54,13,c)
                for x,z,L in((-2.6,-1.0,2.2),(-2.6,-2.5,2.2),(.2,-2.4,1.8),(3.2,-1.1,1.9),(3.3,-2.5,1.9)):
                    b.box(L,.04,.62,x,.74,z,STEEL,(.36,.37,.37),bottom=True);l or [b.bar((x+i*(L/2-.12),0,z+j*.24),(x+i*(L/2-.12),.74,z+j*.24),.035,STEEL,(.1,.1,.1),4) for i in(-1,1) for j in(-1,1)];[chair(b,x+q,z+s*.62,0 if s<0 else 180,(.05,.06,.07)) for q in np.arange(-L/2+.4,L/2,.7) for s in(-1,1)]
                cooler(b,-4.55,-3.1,(.05,.10,.30));ac(b,-4.6,1.0,.12);b.box(.8,1.0,.4,-4.6,0,.10,STEEL,(.14,.14,.14));mk_drum(b,4.35,-.2,(.03,.13,.42));gas(b,-1.9,-3.2);tank(b,3.0,2.95,-3.0,.8)
                b.box(W+.1,1.02,.06,0,2.62,.62,13,MK_PINK,bottom=True);[b.bar((x,2.65,.58),(x,3.5,-.4),.035,STEEL,MK_DK_,4) for x in(-4.6,-1.5,1.5,4.6)]
        p=P(.05,.665);l or board(p[0],S.y+f+3.13,p[1],n[0],n[1],W-.2,.82,'BULBUL FOOD COURT')
        # shade cloth, the parked white kiosk and the red hoarding on its loose blocks, towards the shed
        with b.at(0,0,0,ry):
            for a in(-11.0,-8.2,-5.5): b.cyl(.04,2.7,a,gy(a,-1.2),-1.2,STEEL,MK_TIMB,6)
            y=gy(-8,-1.2);mk_net(b,-11,-5.3,y-.05,y+2.45,-1.2,(.015,.17,.10),rng);mk_sheets(b,-11.2,-5.1,-4.5,-1.0,y+2.75,y+2.5,[(.02,.13,.08),(.03,.16,.10)],rng)
        K=np.array((124.2,415.6));
        with b.at(K[0]-S.x,dem(*K)-S.y,K[1]-S.z,86):
            [b.box(.06,.35,.06,i*.8,-.05,j*.55,STEEL,MK_DK_) for i in(-1,1) for j in(-1,1)];b.box(1.9,1.75,1.35,0,.30,0,STEEL,(.50,.50,.48),bottom=True);b.box(2.1,.05,1.6,0,2.05,.05,STEEL,(.42,.42,.41),bottom=True);mk_tinwall(b,-.9,.9,.38,1.95,.69,(.52,.52,.50),rng);b.box(.22,.22,.03,-.55,1.25,.72,STEEL,(.05,.05,.05));b.box(.05,.12,.04,.7,1.1,.72,STEEL,(.12,.12,.12))
        h0,h1=np.array((125.1,411.9)),np.array((128.2,412.7));m=(h0+h1)/2;d=(h1-h0)/np.hypot(*(h1-h0));rh=float(np.degrees(np.arctan2(d[1],-d[0]*0+d[0])));rz=180-np.degrees(np.arctan2(d[1],d[0]))*1.
        with b.at(m[0]-S.x,dem(*m)-S.y,m[1]-S.z,rz):
            for i in range(26): b.box(.38,.19,.28,rng.uniform(-1.7,1.7),-.03+.19*(i%3),rng.uniform(-.25,.25),CONC,np.array((.40,.37,.33))*rng.uniform(.8,1.1))
            [b.cyl(.04,3.0,x,0,-.05,STEEL,MK_TIMB,6) for x in(-1.5,1.5)];b.box(3.1,2.2,.05,0,.62,0,13,(.55,.045,.05),bottom=True);b.box(3.1,.36,.06,0,.62,0,13,(.03,.035,.10),bottom=True)
            for z in(.03,-.03):
                for x,w,y,h in((0,2.3,2.32,.30),(0,1.5,1.98,.16),(0,2.5,1.10,.07),(0,1.9,.75,.13)): b.box(w,h,.008,x,y,z,13,(.62,.60,.56))
                [b.box(.26,.26,.008,x,1.45,z,13,(.62,.60,.56)) for x in(-1.05,-.35,.35,1.05)]
        lods.append(b)
    S.solid(shapely.Polygon([P(a,e) for a,e in((-5.2,-4.6),(5.2,-4.6),(5.2,1.3),(-5.2,1.3))]),3.8);S.solid(shapely.Polygon([P(a,e) for a,e in((-11.1,-4.5),(-5.2,-4.5),(-5.2,-1.1),(-11.1,-1.1))]),2.6);S.solid(shapely.Point(*K).buffer(1.05,2),2.2);S.solid(shapely.LineString([h0,h1]).buffer(.22,cap_style=2),2.8);return S
def mk_pappu(lods): # tea and snack stalls under the neems, the shed behind the hoardings, the white house with the cafe on the lane
    o,ry=MK_ST;P=mk_frame(o,ry);S=Site('Pappu Ki Thadi',o[0],o[1],dem(*o),700,140);S.hide=[[131.5,441.]];gy=lambda a,e:dem(*P(a,e))-S.y;n=P(0,1)-P(0,0);sg=[]
    # x runs north: from the lane (-9.6) to the hoarding (9.6)
    BAY=[(-9.4,-6.4,'shut'),(-6.4,-3.2,'fruit'),(-3.2,.4,'red'),(.4,3.6,'tea'),(3.6,5.4,'stop'),(5.4,9.5,'pappu')]
    for l in(0,1):
        b=B(l);rng=np.random.default_rng(43)
        with b.at(0,0,0,ry):
            for x0,x1,k in BAY:
                xm,w=(x0+x1)/2,x1-x0;y=gy(xm,0);d=3.1
                with b.at(xm,y,0):
                    c=[(.03,.09,.26),(.10,.10,.10),(.16,.075,.03),(.05,.15,.09)][int(rng.integers(4))];b.box(w,2.75,.05,0,-.2,-d,STEEL,c);[b.box(.05,2.7,d,s*(w/2-.03),-.2,-d/2,PLASTER,np.array(MK_TIMB)*rng.uniform(.6,1.1)) for s in(-1,1)];[b.box(.10,2.85,.10,s*(w/2-.05),-.2,.0,PLASTER,MK_TIMB) for s in(-1,1)];b.box(w,.10,.10,0,2.62,0,PLASTER,MK_TIMB,bottom=True)
                    b.box(w-.1,.04,d,0,-.0,-d/2,CONC,(.20,.17,.14));mk_sheets(b,-w/2-.12,w/2+.12,-d-.3,1.15,2.72+.1*(k=='pappu'),2.98+.12*(k=='pappu'),[(.24,.25,.25),(.18,.11,.07),(.27,.27,.26)],rng);b.bar((0,2.7,-d),(0,2.95,1.0),.06,PLASTER,MK_TIMB)
                    if k=='shut': shutter(b,0,.0,w-.25,2.35,-.05,(.23,.24,.25));b.box(w-.2,.42,.05,0,2.36,.04,13,(.30,.31,.33),bottom=True);continue
                    mk_shelf(b,-w/2+.2,w/2-.2,.95,2.0,-d+.08,rng,4)
                    cy=.98;cw=w-.9;cx=-.25
                    if k=='pappu':
                        b.box(cw,cy,.05,cx,0,.72,13,(.58,.57,.54));l or mk_plates(b,cx-cw/2+.06,cx+cw/2-.06,.08,.93,.755,7,3,(.56,.55,.51),rng);b.box(cw,.04,.75,cx,cy,.40,STEEL,(.38,.38,.37),bottom=True)
                        for i in range(7): b.cyl(.045,.28,cx-cw/2+.25+i*.13,cy+.04,.55,GLASS,(.18,.30,.42),7)
                        b.box(.9,.55,.5,cx+.8,cy+.04,.25,GLASS,(.10,.13,.13));b.cyl(.22,.20,cx+.05,cy+.04,.3,STEEL,(.42,.42,.41),12)
                    else:
                        cc=dict(fruit=(.45,.10,.08),red=(.50,.055,.045),tea=(.24,.22,.20),stop=(.06,.06,.065))[k];b.box(cw,cy,.65,cx,0,.25,PLASTER,cc);b.box(cw+.1,.05,.8,cx,cy,.25,STEEL,(.36,.34,.31),bottom=True)
                        if k=='red' and not l:
                            for i in range(int(cw/.24)): [b.box(.10,.10,.006,cx-cw/2+.14+i*.24,.12+j*.2,.578,13,(.60,.52,.40)) for j in range(4)] # printed cloth
                        for i in range(int(cw/.3)): b.cyl(.09,.24,cx-cw/2+.2+i*.3,cy+.05,.42,PLASTER,[(.55,.06,.05),(.62,.40,.06),(.55,.50,.42),(.10,.30,.10)][i%4],8)
                        if k=='fruit': beads(b,np.c_[rng.uniform(cx-cw/2+.1,cx+cw/2-.1,70),cy+.12+rng.uniform(0,.12,70),rng.uniform(.0,.5,70)],.05,(.62,.38,.04))
                    l or [packets(b,-w/2+.25+i*.28,1.75,2.5,.12,rng) for i in range(int(w*.45/.28))];cooler(b,w/2-.5,-.55,RD if k!='tea' else (.05,.10,.32))
                    if k in('pappu','stop','tea'): t={'pappu':('PAPPU KI थड़ी',2.9,.86,(.60,.52,.36)),'stop':('FOOD STOP',1.5,1.2,(.02,.05,.035)),'tea':('CHAI & SNACKS',2.6,.62,(.60,.36,.05))}[k];b.box(t[1],t[2],.05,0,1.98 if k!='stop' else 1.75,1.18,13,t[3],bottom=True);sg.append((t[0],xm,1.21,y+(1.98 if k!='stop' else 1.75)+t[2]*(.6 if k!='stop' else .72),t[1]*.94,t[2]*(.62 if k!='stop' else .34)))
                    if k=='stop' and not l: mk_plates(b,-.6,.6,1.82,2.5,1.212,2,1,(.02,.05,.035),rng)
            # out in front
            for x,z,c in((-1.9,1.25,(.03,.10,.36)),(-1.3,1.35,(.02,.22,.13)),(1.0,1.45,(.04,.13,.40))): mk_drum(b,x,z,c,gy(x,z),.75)
            for x,z in((4.9,3.0),(5.7,3.7)): mk_stool(b,x,z,(.55,.05,.05),gy(x,z))
            for x,z in((5.9,2.8),(4.7,3.9),(6.2,3.4)): mk_stool(b,x,z,(.05,.05,.055),gy(x,z))
            y=gy(5.3,3.35);b.box(.75,.04,.75,5.3,y+.70,3.35,13,(.50,.035,.04),bottom=True);l or [b.bar((5.3+i*.3,y-.03,3.35+j*.3),(5.3+i*.3,y+.7,3.35+j*.3),.045,13,(.50,.035,.04),4) for i in(-1,1) for j in(-1,1)]
            mk_plank(b,-4.8,2.0,1.7,gy(-4.8,2));mk_plank(b,2.1,2.1,1.7,gy(2.1,2.1));crate(b,-2.6,gy(-2.6,1.5),1.5,(.45,.05,.04));crate(b,-2.6,gy(-2.6,1.5)+.25,1.5,(.03,.10,.35),6)
        for t,a,e,y,w,h in(sg if l==0 else []): p=P(a,e);board(p[0],S.y+y,p[1],n[0],n[1],w,h,t)
        # the shed behind: dark tin and shade cloth, and the two hoardings before it
        q=mk_frame((127.95,422.0),102.);c0=q(0,0)
        with b.at(c0[0]-S.x,dem(*c0)-S.y,c0[1]-S.z,102):
            mk_tinwall(b,-4.9,5.1,1.35,2.75,0,(.055,.058,.062),rng,True);mk_tinwall(b,-4.9,5.1,-.1,1.35,-.02,(.075,.07,.065),rng,True);mk_sheets(b,-5.1,5.3,-4.9,.35,3.15,2.85,[(.30,.30,.29),(.24,.24,.24),(.16,.12,.09)],rng);[b.box(.05,2.8,4.7,x,-.1,-2.4,STEEL,(.06,.06,.065)) for x in(-4.9,5.1)];b.box(10,2.8,.05,.1,-.1,-4.75,STEEL,(.06,.06,.065));[b.box(.09,2.95,.09,x,-.1,.06,PLASTER,MK_TIMB) for x in(-4.8,-1.6,1.7,5.0)]
            mk_net(b,.2,1.6,.1,2.6,.12,(.02,.17,.10),rng)
        q=np.array((130.2,425.0))
        with b.at(q[0]-S.x,dem(*q)-S.y,q[1]-S.z,95):
            [b.cyl(.045,3.9,x,-.2,-.08,STEEL,MK_TIMB,6) for x in(-2.1,0,2.1)];b.box(4.5,2.5,.05,0,1.25,0,13,(.60,.52,.16),bottom=True);b.box(4.5,1.1,.05,0,.15,0,13,(.03,.05,.16),bottom=True);b.box(1.0,.9,.01,-1.55,.25,.03,13,(.60,.59,.56));mk_flyers(b,-2.0,2.0,1.3,1.9,.03,13,rng);b.box(1.8,.16,.01,.7,.80,.03,13,(.60,.59,.56));b.box(1.5,.18,.01,.8,.42,.03,13,(.62,.42,.05))
            if not l: [b.box(.09,.09,.006,-1.98+i*.10,.30+j*.10,.036,13,(.02,.02,.02)) for i in range(9) for j in range(8) if rng.random()<.5]
        q=np.array((129.75,419.6))
        with b.at(q[0]-S.x,dem(*q)-S.y,q[1]-S.z,98): b.box(3.0,1.0,.05,0,.35,0,13,(.60,.59,.56),bottom=True);b.box(3.0,.22,.055,0,.35,0,13,(.05,.05,.055),bottom=True);[b.cyl(.035,1.4,x,-.1,-.05,STEEL,MK_TIMB,6) for x in(-1.3,1.3)];mk_flyers(b,-1.2,1.2,.75,1.1,.03,4,rng)
        # the white house: plain rough walls, tin edge; on its lane side the cafe with its board
        R=np.array([(126.4,447.3),(127.4,435.6),(130.4,434.8),(133.6,447.9)]);y0=min(dem(*v) for v in R)-S.y;b.prism(R-[S.x,S.z],y0-.5,y0+4.75,PLASTER,(.80,.78,.73),top=False);b.prism(np.array(shapely.Polygon(R).buffer(.12,join_style=2).exterior.coords)[:-1]-[S.x,S.z],y0+4.75,y0+4.85,STEEL,(.30,.28,.25))
        a,c=R[3],R[0];d=(a-c)/np.hypot(*(a-c));m=(a+c)/2;rs=float(np.degrees(np.arctan2(-d[1],d[0])));fs=mk_frame(m,rs)
        with b.at(m[0]-S.x,dem(*m)-S.y,m[1]-S.z,rs):
            for x,y,w,h in((-1.2,3.2,1.6,.5),(2.2,1.0,1.1,.4),(.4,4.1,.7,.25)): b.box(w,h,.012,x,y,.0,PLASTER,(.66,.63,.57))
            b.box(3.9,2.05,.05,-1.2,1.45,.03,13,(.030,.040,.032),bottom=True);mk_plates(b,-3.0,-1.7,1.55,2.55,.062,2,3,(.05,.06,.045),rng);l or mk_plates(b,.0,.7,1.55,2.5,.062,1,3,(.05,.06,.045),rng);[b.box(.9,.07,.01,-1.0,1.65+i*.18,.06,13,(.60,.52,.25)) for i in range(5)]
        k=mk_frame((122.6,447.0),rs)
        with b.at(122.6-S.x,dem(122.6,447.)-S.y,447.-S.z,rs): # wooden cafe hut next to it
            b.box(6.2,2.7,.06,0,-.1,-3.0,PLASTER,MK_DK_);[b.box(.06,2.7,3.0,x,-.1,-1.5,PLASTER,(.22,.075,.04)) for x in(-3.1,3.1)];mk_sheets(b,-3.3,3.3,-3.3,.9,2.95,2.75,[(.09,.09,.095),(.13,.12,.12)],rng)
            for x,w in((-2.45,1.2),(2.3,1.5)): [b.box(w,.17,.05,x,.02+i*.185,0,PLASTER,np.array((.30,.10,.05))*rng.uniform(.75,1.15)) for i in range(11)]
            b.box(2.2,1.0,.6,-.4,0,-.5,PLASTER,(.10,.09,.08));mk_shelf(b,-2.6,2.6,1.0,2.1,-2.9,rng);cooler(b,1.1,-1.6);b.box(5.0,.85,.06,0,2.35,.95,13,(.030,.040,.032),bottom=True);mk_plank(b,-1.2,1.6,1.8);mk_plank(b,1.6,1.7,1.8)
        if l==0:
            for f,x,e,y,w,h in((fs,-1.2,.065,2.98,3.5,.62),(k,0,.99,2.77,4.6,.62)): p=f(x,e);z=f(0,1)-f(0,0);board(p[0],dem(*f(0,0))+y,p[1],z[0],z[1],w,h,'अपना CAFÉ')
        lods.append(b)
    S.solid(shapely.Polygon([P(a,e) for a,e in((-9.5,-3.2),(9.5,-3.2),(9.5,.9),(-9.5,.9))]),3);S.solid(shapely.Polygon(R),4.8);q=mk_frame((127.95,422.0),102.);S.solid(shapely.Polygon([q(a,e) for a,e in((-4.9,-4.8),(5.1,-4.8),(5.1,.2),(-4.9,.2))]),3);S.solid(shapely.Polygon([k(a,e) for a,e in((-3.2,-3.1),(3.2,-3.1),(3.2,.3),(-3.2,.3))]),2.9);h=mk_frame((130.2,425.0),95);S.solid(shapely.LineString([h(-2.3,0),h(2.3,0)]).buffer(.2,cap_style=2),3.7);return S
def mk_bazaar(lods): # the long red roof opposite: clinic, tea shop, mobile repairs, chemist, eating places, with the paved strip and the transformer before it
    o,ry=MK_ROW;P=mk_frame(o,ry);S=Site('Market Row',o[0],o[1],dem(*o),800,150);S.hide=[[132.1,465.7],[128.5,474.2]];gy=lambda a,e:dem(*P(a,e))-S.y;n=P(0,1)-P(0,0);sg=[];RF=[(.44,.13,.105),(.48,.16,.13),(.38,.11,.09)];BL=[(.06,.17,.38),(.08,.21,.43)]
    for l in(0,1):
        b=B(l);rng=np.random.default_rng(47);D=5.2;X0,X1=-29.4,17.9
        with b.at(0,0,0,ry):
            Yg=lambda x:gy(x,.3);b.box(X1-X0,.8,D,(X0+X1)/2,Yg(-6)-.75,-D/2,CONC,(.33,.30,.26))
            base=max(Yg(x) for x in np.linspace(X0,X1,8))+.10
            with b.at(0,base,0):
                b.box(X1-X0,3.1,.12,(X0+X1)/2,-.3,-D,PLASTER,(.47,.43,.38));[b.box(.12,3.5,D,x,-.3,-D/2,PLASTER,(.45,.42,.37)) for x in(X0,X1)];b.box(X1-X0,.06,D,(X0+X1)/2,-.03,-D/2,CONC,(.34,.31,.27))
                mk_sheets(b,X0-.2,X1+.2,-D/2,.75,3.72,3.12,RF,rng,1.0);mk_sheets(b,X0-.2,X1+.2,-D/2,-D-.4,3.72,3.10,RF,rng,1.0) if 0 else b.quad((X1+.2,3.10,-D-.4),(X0-.2,3.10,-D-.4),(X0-.2,3.72,-D/2),(X1+.2,3.72,-D/2),STEEL,RF[0])
                mk_sheets(b,-19.2,5.8,.55,1.95,3.10,2.82,BL,rng,.95);[b.cyl(.035,3.0,x,-.15,1.85,STEEL,(.30,.30,.30),6) for x in np.arange(-19,6,3.55)]
                div=lambda x,c=(.42,.39,.34):b.box(.12,3.1,D-.3,x,0,-D/2-.1,PLASTER,c);[div(x) for x in(-27.0,-23.0,-19.0,-14.2,-9.4,-6.3,.35,5.6,10.4)]
                # clinic and its chemist
                b.box(2.3,2.9,.08,-28.2,0,-.15,PLASTER,(.55,.53,.49));shutter(b,-28.2,.05,2.0,2.35,-.05,(.26,.27,.28))
                b.box(3.9,2.9,.08,-25.0,0,-.9,PLASTER,(.55,.54,.51));glazing(b,-26.6,-23.6,.9,2.4,-.84,4,(.50,.50,.49),(.05,.07,.08));b.box(3.7,.95,.6,-25.0,0,-.45,PLASTER,(.55,.54,.50));mk_shelf(b,-26.6,-23.6,1.0,2.2,-.83,rng,4) if 0 else None
                b.box(3.8,2.9,.06,-21.0,0,-2.6,PLASTER,(.52,.50,.46));mk_shelf(b,-22.7,-19.4,.8,2.3,-2.55,rng,5);b.box(3.4,1.0,.5,-21.0,0,-.3,GLASS,(.16,.20,.20));b.box(3.5,.04,.6,-21.0,1.0,-.3,STEEL,(.42,.42,.41),bottom=True);b.box(3.4,.18,.52,-21.0,0,-.3,PLASTER,(.10,.10,.10))
                b.box(6.6,.72,.06,-23.0,2.72,.85,13,(.60,.59,.56),bottom=True)
                for x in(-25.9,-19.95): b.box(.42,.13,.012,x,3.01,.885,13,(.55,.03,.03));b.box(.13,.42,.012,x,2.87,.885,13,(.55,.03,.03))
                sg.append(('CLINIC & MEDICOS',-23,.9,base+3.08,5.0,.52))
                # two open tea and juice shops
                for x0,x1,c in((-19,-14.2,(.10,.085,.07)),(-14.2,-9.4,(.075,.075,.08))):
                    xm=(x0+x1)/2;b.box(x1-x0,2.9,.06,xm,0,-3.6,PLASTER,c);mk_shelf(b,x0+.3,x1-1.4,1.1,2.2,-3.55,rng,3);b.box(2.6,.95,.65,xm-.7,0,-.6,PLASTER,(.40,.08,.06) if x0<-15 else (.42,.40,.36));b.box(2.8,.04,.8,xm-.7,.95,-.6,STEEL,(.38,.38,.37),bottom=True);cooler(b,x1-.6,-.9,RD);cooler(b,x1-1.4,-.95,(.05,.05,.055));gas(b,x0+.4,-.7);b.cyl(.24,.25,xm-1.2,.99,-.6,STEEL,(.40,.40,.39),12);l or [packets(b,x0+.3+i*.27,1.9,2.6,.05,rng) for i in range(9)]
                    for q in(-1.1,.9): mk_plank(b,xm+q,1.2,1.7,.0,MK_REDS);mk_plank(b,xm+q,2.5,1.7,.0,MK_REDS);b.box(1.6,.04,.6,xm+q,.72,1.85,13,(.48,.05,.045),bottom=True);l or [b.bar((xm+q+i*.7,-.1,1.85+j*.2),(xm+q+i*.7,.72,1.85+j*.2),.04,STEEL,(.12,.12,.12),4) for i in(-1,1) for j in(-1,1)]
                b.box(4.3,.6,.05,-16.6,2.30,1.98,13,(.62,.40,.08),bottom=True);sg.append(('TEA & JUICE',-16.6,2.01,base+2.6,3.4,.46));b.box(3.0,.62,.05,-11.6,.32,2.82,13,(.55,.06,.05),bottom=True);sg.append(('SANDWICHES',-11.6,2.85,base+.63,2.6,.42));[b.box(.05,.5,.05,x,-.15,2.8,STEEL,MK_DK_) for x in(-13,-10.2)]
                # mobile repairs
                b.box(3.1,2.9,.06,-7.85,0,-2.4,PLASTER,(.50,.49,.46));mk_shelf(b,-9.2,-6.6,.9,2.2,-2.35,rng,5);b.box(2.0,.98,.5,-8.2,0,-.25,GLASS,(.14,.19,.22));b.box(2.1,.04,.6,-8.2,.98,-.25,STEEL,(.42,.42,.41),bottom=True);b.box(2.0,.14,.52,-8.2,0,-.25,PLASTER,(.06,.10,.25));b.box(3.0,.45,.05,-7.85,2.42,.02,13,(.55,.54,.50),bottom=True);mk_plates(b,-9.25,-6.5,2.45,2.84,.055,8,1,(.56,.55,.52),rng)
                # chemist: printed panels, counter, glass door, a teal counter under a window
                b.box(6.5,3.0,.08,-2.95,0,-.12,PLASTER,(.54,.55,.55));b.box(1.7,2.5,.03,-5.3,.05,-.05,13,(.50,.56,.60));l or [b.box(1.3,.09,.01,-5.3,1.9-i*.26,-.03,13,(.08,.12,.32) if i%3==0 else(.55,.05,.05) if i%3==1 else(.20,.22,.26)) for i in range(7)]
                b.box(3.0,1.05,.55,-2.7,0,.15,13,(.55,.57,.58));b.box(1.3,.62,.01,-3.4,.2,.435,13,(.05,.33,.40));b.box(1.3,.45,.01,-1.95,.35,.435,13,(.06,.09,.25));b.box(2.9,1.25,.04,-2.7,1.1,-.06,GLASS,(.05,.07,.08));l or mk_shelf(b,-4.0,-1.4,1.2,2.0,-.05,rng,3)
                b.box(.46,.14,.012,-2.7,2.03,.0,13,(.55,.02,.02));b.box(.14,.46,.012,-2.7,1.87,.0,13,(.55,.02,.02))
                b.box(1.15,2.25,.05,-.35,0,-.04,GLASS,(.07,.10,.11));[b.box(.06,2.3,.09,x,0,-.03,STEEL,(.42,.43,.43)) for x in(-.95,-.35,.25)];b.box(1.25,.07,.09,-.35,2.27,-.03,STEEL,(.42,.43,.43))
                b.box(5.1,3.0,.08,2.98,0,-.2,PLASTER,(.55,.54,.51));b.box(4.7,1.15,.5,2.98,0,.05,13,(.045,.36,.37));b.box(4.7,.10,.51,2.98,.95,.05,13,(.58,.58,.55),bottom=True);b.box(4.8,.05,.62,2.98,1.15,.05,STEEL,(.45,.45,.44),bottom=True);glazing(b,.7,5.3,1.25,2.5,-.10,5,(.46,.46,.45),(.05,.07,.08));b.box(.30,.09,.01,2.98,.55,.31,13,(.58,.04,.04));b.box(.09,.30,.01,2.98,.445,.31,13,(.58,.04,.04))
                sg.append(('LIFE CARE',-3.0,.03,base+2.74,3.9,.42));b.box(5.0,.85,.07,-.6,3.42,.45,13,(.54,.53,.38),bottom=True);[b.bar((x,3.2,.3),(x,4.2,.42),.04,STEEL,MK_DK_,4) for x in(-2.8,1.6)];sg.append(('LIFE CARE ',-.6,.50,base+3.85,3.8,.62));b.box(3.1,1.0,.07,-9.2,3.35,.45,13,(.04,.12,.42),bottom=True);[b.bar((x,3.1,.3),(x,4.3,.42),.04,STEEL,MK_DK_,4) for x in(-10.5,-7.9)];sg.append(('AKSHU MOBILE POINT',-9.2,.50,base+3.95,2.9,.40))
                # eating places: dishes on the wall, green mesh, the white lattice gate, banners along the bottom
                b.box(4.7,3.0,.08,8.0,0,-.15,PLASTER,(.12,.10,.08));mk_plates(b,5.7,7.9,.12,1.55,-.09,4,3,(.58,.42,.07),rng);mk_plates(b,7.95,10.3,.12,2.9,-.09,3,5,(.07,.06,.05),rng);b.box(2.2,1.4,.05,6.8,1.55,-.10,13,(.05,.16,.17))
                two(b,(10.45,.5,-.1),(12.2,.5,-.1),(12.2,2.9,-.1),(10.45,2.9,-.1),PLASTER,(.03,.10,.065));b.box(1.8,.5,.06,11.3,0,-.1,PLASTER,(.03,.16,.10));[b.box(.05,2.9,.06,x,0,-.07,STEEL,(.05,.13,.09)) for x in(10.45,11.3,12.2)]
                b.box(1.9,2.5,.04,13.2,.05,-.10,PLASTER,(.10,.12,.11));[b.box(.06,2.5,.06,x,.05,-.05,STEEL,(.56,.56,.54)) for x in(12.3,13.2,14.1)];l or [b.bar((12.3+.9*i,.2+j*.6,-.04),(13.2+.9*i,.8+j*.6,-.04),.03,STEEL,(.56,.56,.54),4) for i in(0,1) for j in range(4)];l or [b.bar((13.2+.9*i,.2+j*.6,-.04),(12.3+.9*i,.8+j*.6,-.04),.03,STEEL,(.56,.56,.54),4) for i in(0,1) for j in range(4)]
                b.box(3.7,3.0,.06,16.0,0,-.25,PLASTER,(.035,.045,.045));mk_net(b,14.3,17.8,1.2,2.95,-.12,(.045,.055,.055),rng,.05)
                for i,(c,t) in enumerate((((.52,.05,.04),0),((.60,.40,.05),0),((.52,.05,.04),0))): mk_plates(b,14.3+i*1.18,14.3+(i+1)*1.18-.03,.30,1.15,.02,2,1,c,rng)
                for x in(-29.2,-23.0,-14.2,-6.3,.35,5.6,10.4,14.2,17.8): b.box(.14,3.1,.14,x,0,.02,PLASTER,(.44,.40,.35))
                for x in(-20,-3,9): tank(b,x,3.25,-3.6,.9,(.02,.02,.022) if x!=-3 else(.45,.45,.42))
            mk_carpet(b,P,X0,X1,.05,6.4,gy,[(.50,.44,.355),(.54,.475,.385),(.46,.405,.325)],rng,.5,.05)
            # transformer on two concrete poles, the cable coils and the meter box
            for x in(11.9,15.0):
                b.box(.24,8.6,.20,x,gy(x,4.5)-.3,4.5,CONC,(.40,.37,.33),taper=.05)
            y=gy(13.4,4.5);b.box(3.7,.14,.10,13.45,y+7.4,4.42,STEEL,(.24,.17,.13),bottom=True);b.box(3.5,.10,.10,13.45,y+5.6,4.40,STEEL,(.24,.17,.13),bottom=True);b.box(3.4,.12,.45,13.45,y+3.3,4.5,STEEL,(.22,.16,.12),bottom=True)
            b.box(1.15,1.05,.65,13.45,y+3.42,4.5,STEEL,(.10,.13,.11),bottom=True);l or [b.box(.03,.8,.95,12.95+i*.125,y+3.5,4.5,STEEL,(.085,.115,.10),bottom=True) for i in range(9)];[b.lathe([(.05,y+4.45),(.09,y+4.55),(.05,y+4.62),(.09,y+4.7),(.04,y+4.82)],8,PLASTER,(.25,.09,.05),x,4.5) for x in(13.1,13.45,13.8)];b.cyl(.13,.6,14.2,y+4.35,4.5,STEEL,(.10,.13,.11),10)
            for x in(12.4,13.45,14.5): b.lathe([(.04,y+7.52),(.08,y+7.6),(.04,y+7.68),(.08,y+7.76),(.03,y+7.86)],7,PLASTER,(.42,.40,.37),x,4.42);l or b.bar((x,y+7.8,4.42),(x+(.0),y+5.72,4.42),.015,PLASTER,(.02,.02,.02),3);l or b.bar((x,y+5.65,4.42),(13.45+(x-13.45)*.34,y+4.8,4.5),.018,PLASTER,(.02,.02,.02),3)
            b.box(.5,.75,.28,11.9,y+1.2,4.75,STEEL,(.42,.42,.40),bottom=True)
            if not l:
                for cx,cy,r,c in((12.2,1.9,.55,(.03,.09,.30)),(12.6,2.6,.45,(.03,.09,.30)),(14.8,2.1,.5,(.02,.02,.022)),(14.9,.5,.5,(.02,.02,.022))):
                    for q in range(4): t=np.linspace(0,2*np.pi,15);C=np.stack([cx+(r+q*.03)*np.cos(t),y+cy+(r*.9+q*.025)*np.sin(t)+.4,np.full(15,4.72+q*.03)],1);[b.bar(u,v,.022,PLASTER,c,3) for u,v in zip(C[:-1],C[1:])]
            x=-10.6;y1=gy(x,4.6);b.box(.24,8.2,.20,x,y1-.3,4.6,CONC,(.40,.37,.33),taper=.05);b.box(1.5,.12,.10,x,y1+7.2,4.55,STEEL,(.24,.17,.13),bottom=True);b.box(.9,1.0,.05,x+.1,y1+3.3,4.75,13,(.50,.04,.05),bottom=True)
            if not l:
                for q in(-.6,0,.6): u,v=np.array((x+q*.2,y1+7.35,4.55+q*.5)),np.array((11.9,y+7.6,4.42+q*.3));t=np.linspace(0,1,13)[:,None];C=u+(v-u)*t-np.c_[0*t,3.2*t*(1-t),0*t];[b.bar(i,j,.018,PLASTER,(.02,.02,.02),3) for i,j in zip(C[:-1],C[1:])]
        for t,a,e,y_,w,h in(sg if l==0 else []): p=P(a,e);board(p[0],S.y+y_,p[1],n[0],n[1],w,h,t)
        lods.append(b)
    S.solid(shapely.Polygon([P(a,e) for a,e in((X0,-D-.1),(X1,-D-.1),(X1,.4),(X0,.4))]),3.6);[S.solid(shapely.Point(*P(a,e)).buffer(.2,1),8) for a,e in((11.9,4.5),(15.0,4.5),(-10.6,4.6))];return S
# ---- Dahmi Kalan Road at the school. The gate and its board, the wall, the verandah block and the shed come from the same kind of panoramas (April 2026)
SCH=((132.3,563.3),256.);STB=((102.2,560.7),71.4);GAN=((647.9,1414.0),18.6)
OCS=(.60,.34,.085);RUS=(.36,.085,.055);CRS=(.66,.60,.47)
def mk_school(lods):
    o,ry=SCH;P=mk_frame(o,ry);S=Site('Mahatma Gandhi Govt. School',o[0],o[1],dem(*o),800,150);S.hide=[[158.3,583.7],[135.3,554.4]];gy=lambda a,e:dem(*P(a,e))-S.y;n=P(0,1)-P(0,0)
    for l in(0,1):
        b=B(l);rng=np.random.default_rng(53)
        with b.at(0,0,0,ry):
            def wall(x0,x1,h=2.2,cap=RUS,col=CRS): # rendered wall in steps with the ground, painted coping
                m=max(1,int(round((x1-x0)/4)));w=(x1-x0)/m
                for i in range(m): x=x0+(i+.5)*w;y=gy(x,0);b.box(w,h+.5,.22,x,y-.5,0,PLASTER,np.array(col)*rng.uniform(.95,1.04));b.box(w,.13,.32,x,y+h,0,PLASTER,cap,bottom=True);b.box(w,.38,.235,x,y-.1,0,PLASTER,np.array(col)*.72)
            wall(-15.5,-3.65);wall(6.7,17.2);wall(-44,-15.5,1.7,(.42,.36,.27),(.55,.45,.31))
            for x0,x1 in((-3.65,-2.65),(2.42,3.55),(5.4,6.7)): x=(x0+x1)/2;y=gy(x,0);b.box(x1-x0,3.0,.62,x,y-.5,0,PLASTER,CRS);b.box(x1-x0+.14,.16,.76,x,y+2.5,0,PLASTER,RUS,bottom=True);b.box(x1-x0-.1,.14,.5,x,y+2.66,0,PLASTER,RUS);l or b.box(.42,.34,.01,x,y+1.75,.32,13,(.62,.50,.12))
            for x0,x1,h in((-2.62,-.12,1.95),(-.08,2.40,1.95),(3.58,5.38,1.75)): # barred gates
                y=gy((x0+x1)/2,0)+.08;[b.bar((x0,y+q,0),(x1,y+q,0),.05,STEEL,MK_DK_,4) for q in(.05,h*.5,h)];[b.bar((x,y,0),(x,y+h,0),.045,STEEL,MK_DK_,4) for x in(x0,x1)];l or [b.bar((x,y,0),(x,y+h+.1,0),.022,STEEL,MK_DK_,4) for x in np.arange(x0+.14,x1,.14)]
            # the board across the gate on two pipes
            yb=gy(1.6,0);[b.cyl(.075,6.2,x,yb-.2,.45,STEEL,MK_DK_,8) for x in(-2.55,5.95)]
            with b.at(1.65,yb+5.35,.45,0):
                b.box(9.7,1.36,.16,0,-.68,0,13,(.66,.56,.42),bottom=True);b.box(7.4,1.24,.18,0,-.62,0,13,(.035,.25,.42),bottom=True);[b.box(.7,.62,.19,x,-.30,0,13,(.05,.34,.48),bottom=True) for x in(-4.25,4.25)];b.box(5.0,.10,.19,0,-.34,0,13,(.60,.58,.50),bottom=True);b.box(6.2,.09,.19,0,-.50,0,13,(.60,.45,.12),bottom=True)
            # pictures painted on the wall, left without portraits
            for x,w,c in((-9.9,2.7,(.62,.33,.05)),(9.4,3.6,(.52,.56,.56))):
                y=gy(x,0)+.55;b.box(w,1.25,.012,x,y,.115,13,c);b.box(w*.86,.16,.014,x,y+.95,.115,13,(.62,.58,.50));l or [b.box(w*.36,.07,.014,x-w*.2,y+.70-i*.16,.115,13,(.25,.08,.05)) for i in range(4)];l or b.disc and [b.box(.36,.36,.014,x+w*.26,y+.25,.115,13,(.10,.28,.12))]
            # water tank behind the wall and the tin roof over the cycles
            yt=gy(-13.5,-3);b.cyl(2.6,2.7,-13.6,yt-.2,-3.4,PLASTER,(.62,.47,.47),24);b.cyl(2.68,.22,-13.6,yt+2.4,-3.4,PLASTER,RUS,24);b.disc(2.6,-13.6,yt+2.55,-3.4,PLASTER,(.45,.40,.36),24);tank(b,-13.2,yt+2.55,-3.4,1.15,(.60,.60,.58))
            for x in(-9.8,-6.6,-3.4): [b.cyl(.05,2.9,x,gy(x,z)-.1,z,STEEL,MK_DK_,6) for z in(-4.4,-7.6)]
            yc=gy(-6.6,-6);b.box(8.0,.10,4.4,-6.5,yc+2.8,-6.0,STEEL,(.10,.085,.075),bottom=True)
            # a clump of weeds, rubble and the iron frame of a bench on the verge
            if not l:
                for _ in range(15): x,z=rng.uniform(-24,-7),rng.uniform(1.0,6.4);bloom(b,x,gy(x,z)-.05,z,rng.uniform(.5,1.1),rng.uniform(.35,.95),None,rng,70,(.10,.14,.045))
                for _ in range(20): x,z=rng.uniform(-14,-3),rng.uniform(1,7);r=rng.uniform(.08,.24);b.box(r*2,r,r*1.5,x,gy(x,z)-.03,z,CONC,np.array((.44,.38,.31))*rng.uniform(.7,1.2))
            y=gy(-4.9,4.2);YB=(.62,.40,.05);[b.bar((x,y-.05,z),(x,y+(1.05 if z<4 else .5),z),.05,STEEL,YB,5) for x in(-6.3,-3.7) for z in(3.8,4.6)];[b.bar((-6.3,y+h,z),(-3.7,y+h,z),.05,STEEL,YB,5) for h,z in((.5,3.8),(.5,4.6),(.78,3.8),(1.05,3.8),(.5,4.2))]
            for i,x in enumerate(np.arange(-40,-6,5.2)): y=gy(x,8.6);b.bar((x,y-.3,8.6),(x+rng.uniform(-.25,.25),y+rng.uniform(1.2,1.6),8.6+rng.uniform(-.2,.2)),.055,STEEL,(.20,.09,.05),4)
            # shops to the right of the wall
            for i,(c,k) in enumerate((((.07,.07,.075),0),((.20,.09,.05),1),((.10,.10,.11),0))):
                x=19.4+i*4.3;z=.9;y=gy(x,z)
                with b.at(x,y,z):
                    b.box(4.2,.35,4.4,0,-.2,-1.9,CONC,(.42,.38,.32));b.box(4.2,2.9,.06,0,.1,-3.9,PLASTER,c);[b.box(.08,2.9,3.9,q,.1,-1.95,PLASTER,c) for q in(-2.1,2.1)];mk_sheets(b,-2.2,2.2,-4.2,1.5,3.15,2.85,[(.10,.10,.105),(.17,.15,.13)],rng);b.box(4.0,.62,.05,0,2.32,.04,13,[(.50,.05,.20),(.08,.10,.32),(.55,.36,.06)][i],bottom=True)
                    if k: shutter(b,0,.15,3.7,2.1,-.02,(.24,.25,.26))
                    else: glazing(b,-1.9,1.0,.15,2.3,-.05,3,(.30,.30,.30),(.05,.06,.07));mk_shelf(b,-1.9,1.9,.7,2.0,-3.85,rng);b.box(.9,2.1,.05,1.5,.15,-.03,PLASTER,(.09,.04,.03))
            y=gy(17.6,2.6);[b.bar((x,y-.2,2.6),(x,y+1.0,2.6),.09,STEEL,MK_DK_,5) for x in(17.6,)];b.box(2.3,2.0,.10,17.6,y+1.0,2.6,13,(.60,.20,.30),bottom=True);b.box(1.0,1.1,.12,18.0,y+1.5,2.6,13,(.45,.05,.12),bottom=True)
            # the verandah block along the yard: ochre, plinth and pillars in rust
        A=np.array((134.6,581.5));Bv=np.array((180.2,596.6));d=(Bv-A)/np.hypot(*(Bv-A));L=float(np.hypot(*(Bv-A)));m=(A+Bv)/2;nn_=np.array((d[1],-d[0]));rb=float(np.degrees(np.arctan2(nn_[0],nn_[1])));m=m+nn_*6.2
        with b.at(m[0]-S.x,dem(*m)-S.y,m[1]-S.z,rb):
            b.box(L,.95,8.4,0,-.5,-4.2,CONC,RUS);b.box(L,3.3,5.8,0,.45,-5.5,PLASTER,OCS);b.box(L+.5,.24,8.9,0,3.75,-4.1,PLASTER,OCS,bottom=True);b.box(L+.52,.10,8.92,0,3.70,-4.1,PLASTER,RUS,bottom=True);k=int(L/3.4)
            for i in range(k+1): x=-L/2+.2+i*(L-.4)/k;b.box(.34,3.3,.34,x,.45,-.3,PLASTER,OCS);b.box(.40,.7,.40,x,.45,-.3,PLASTER,RUS)
            for i in range(k): x=-L/2+(i+.5)*L/k;(b.box(1.15,2.2,.05,x,.45,-2.57,PLASTER,(.05,.13,.16)) if i%3==1 else (b.box(1.5,1.25,.04,x,1.35,-2.58,PLASTER,(.03,.035,.04)),l or [b.bar((x-.7+j*.2,1.35,-2.53),(x-.7+j*.2,2.6,-2.53),.02,STEEL,(.30,.12,.07),4) for j in range(8)]))
            tank(b,-L*.3,3.95,-6,1);tank(b,L*.25,3.95,-6,1)
        if l==0: p=P(1.65,.55);board(p[0],S.y+yb+5.35+.16,p[1],n[0],n[1],7.1,.62,'MAHATMA GANDHI GOVT. SCHOOL')
        lods.append(b)
    line=lambda a0,a1:shapely.LineString([P(a0,0),P(a1,0)]).buffer(.2,cap_style=2)
    S.solid(line(-44,-2.65),2.2);S.solid(line(-2.65,6.7),2.4);S.solid(line(6.7,17.2),2.2);S.solid(shapely.Polygon([P(a,e) for a,e in((17.2,-3.1),(30.2,-3.1),(30.2,1.0),(17.2,1.0))]),3);S.solid(shapely.Point(*P(-13.6,-3.4)).buffer(2.6,3),2.6)
    q=[A,Bv,Bv-nn_*0+nn_*6.0,A+nn_*6.0];S.solid(shapely.Polygon([A-nn_*2,Bv-nn_*2,Bv+nn_*6.2,A+nn_*6.2]),3.8);S.solid(shapely.LineString([P(-6.3,4.2),P(-3.7,4.2)]).buffer(.4,cap_style=2),1);return S
def mk_stationers(lods): # the long white block opposite the school: a gateway through it, shops under a tin awning, a railing with white posts on the roof; the bakery stall beside it
    o,ry=STB;P=mk_frame(o,ry);S=Site('Kumawat Stationers',o[0],o[1],dem(*o),800,150);S.hide=[[91,559],[101,548],[106.5,532]];gy=lambda a,e:dem(*P(a,e))-S.y;n=P(0,1)-P(0,0);sg=[];L=34.2;D=9.6;WH=(.78,.77,.73);GP=5.2
    for l in(0,1):
        b=B(l);rng=np.random.default_rng(59)
        with b.at(0,0,0,ry):
            y=max(gy(a,.2) for a in np.linspace(0,L,8))+.12
            with b.at(0,y,0):
                b.box(L-GP,1.0,D+.6,GP+(L-GP)/2,-.9,-D/2+.1,CONC,(.46,.42,.36))
                b.box(L-GP,4.0,D-.6,GP+(L-GP)/2,.05,-D/2-.3,PLASTER,(.62,.60,.55));b.box(.5,4.0,D,.25,-.9+.9,-D/2,PLASTER,WH);b.box(.5,4.9,D,.25,-.9,-D/2,PLASTER,(.66,.58,.44));b.box(L,.34,D+.5,L/2,3.9,-D/2+.1,PLASTER,WH,bottom=True) # first floor on a gateway
                b.box(L-4.2,3.3,D-.1,4.2+(L-4.2)/2,4.2,-D/2-.05,PLASTER,WH);b.box(4.2,3.3,.2,2.1,4.2,-2.4,PLASTER,(.60,.57,.52));b.box(L+.3,.26,D+.7,L/2,7.4,-D/2+.1,PLASTER,WH,bottom=True);b.box(.25,3.3,.25,.12,4.2,.05,PLASTER,WH)
                [b.bar((.1,4.25+h,.1),(4.2,4.25+h,.1),.05,STEEL,MK_DK_,4) for h in(.15,.55,.95)];b.box(1.0,2.1,.05,1.3,4.25,-2.28,PLASTER,(.25,.17,.12));ac(b,3.4,6.2,.08);b.box(1.4,1.2,.05,3.2,4.9,-2.28,PLASTER,(.05,.05,.05))
                xs=np.arange(5.2,L-.9,1.95)
                for i,x in enumerate(xs): w=1.35 if i%4!=2 else .8;b.box(w,1.25,.03,x+.4,5.35,.005,PLASTER,(.05,.045,.04));b.box(w-.14,1.12,.035,x+.4,5.42,.012,PLASTER,[(.30,.20,.13),(.22,.16,.12),(.09,.10,.11)][int(rng.integers(3))]);b.box(.05,1.15,.05,x+.4,5.40,.02,PLASTER,(.03,.03,.03))
                [b.box(.26,7.9,.14,x,0,.03,PLASTER,WH) for x in np.arange(GP+.1,L,5.75)]
                for x in np.arange(.15,L+.1,4.25): b.box(.24,.95,.24,x,7.6,.05,PLASTER,WH)
                [b.bar((.1,7.66+h,.05),(L-.1,7.66+h,.05),.045,STEEL,MK_DK_,4) for h in(.2,.75)];l or [b.bar((x,7.86+(i%2)*.5,.05),(x+.55,7.86+(1-i%2)*.5,.05),.025,STEEL,MK_DK_,4) for i,x in enumerate(np.arange(.4,L-1,.55))]
                for x in(7.2,12.6): # solar water heaters
                    with b.at(x,7.65,-2.4): b.quad((-1,.25,.6),(1,.25,.6),(1,1.15,-.5),(-1,1.15,-.5),GLASS,(.02,.025,.05));b.cyl(.01,.01,0,0,0,STEEL,(.5,.5,.5),4);b.bar((-1.1,1.25,-.55),(1.1,1.25,-.55),.36,STEEL,(.55,.55,.54),8)
                b.box(5,1.9,4,L-4,7.65,-6,PLASTER,(.66,.60,.50))
                # shops: a, b, front
                for x0,x1,k in((5.4,8.9,'door'),(8.9,12.6,'open'),(12.6,16.4,'shut'),(16.4,21.6,'food'),(21.6,27.0,'food'),(27.0,30.6,'shut'),(30.6,34.0,'open')):
                    xm,w=(x0+x1)/2,x1-x0-.3
                    if k=='shut': shutter(b,xm,.1,w,2.9,.04,(.24,.235,.22))
                    elif k=='door': b.box(w,2.9,.05,xm,.1,.02,PLASTER,(.03,.03,.035));glazing(b,x0+.2,x1-.2,.15,2.8,.06,3,(.42,.40,.36),(.05,.065,.07))
                    else:
                        b.box(w,2.9,.04,xm,.1,.015,PLASTER,(.07,.06,.055));mk_shelf(b,x0+.25,x1-.25,.9,2.4,.0,rng,4);b.box(w-.9,.98,.6,xm-.3,.1,.75,PLASTER if k=='food' else GLASS,(.44,.36,.24) if k=='food' else (.16,.19,.20));b.box(w-.8,.04,.7,xm-.3,1.08,.75,STEEL,(.42,.42,.40),bottom=True)
                        if k=='food': l or mk_plates(b,xm-.3-(w-.9)/2+.05,xm-.3+(w-.9)/2-.05,.16,1.02,1.06,6,2,(.50,.30,.10),rng);b.cyl(.2,.24,xm+.6,1.12,.75,STEEL,(.42,.42,.41),12);cooler(b,x1-.55,.75,RD)
                mk_sheets(b,5.4,16.6,.1,2.75,3.30,3.02,[(.30,.31,.31),(.34,.34,.33)],rng);[b.cyl(.045,3.1,x,-.1,2.6,STEEL,MK_DK_,6) for x in(5.6,11,16.4)];mk_sheets(b,16.7,L+.1,.1,2.5,3.35,3.10,[(.36,.24,.14),(.28,.27,.25)],rng);[b.cyl(.045,3.1,x,-.1,2.35,STEEL,MK_DK_,6) for x in(22,28,33.8)]
                b.box(10.6,1.0,.09,11.0,3.02,2.78,13,(.62,.62,.60),bottom=True);b.box(10.6,.10,.11,11.0,3.02,2.78,13,(.05,.18,.42),bottom=True);sg.append(('KUMAWAT STATIONERS',11.0,2.84,y+3.58,9.6,.70))
                b.box(8.6,.72,.08,21.2,3.72,2.4,13,(.64,.36,.14),bottom=True);sg.append(('PARATHA CORNER' if 0 else 'PARATHA',22.6,2.46,y+4.09,4.2,.56));b.box(10.2,.78,.07,22.4,2.90,2.55,13,(.60,.56,.50),bottom=True);l or [(b.box(.55,.5,.01,x,3.04,2.59,13,(.45,.14,.05)),b.box(1.0,.30,.01,x+1.0,3.14,2.59,13,(.52,.05,.04))) for x in(18.6,21.2,23.8,26.0)]
                b.box(5.5,.7,.07,30.8,3.05,2.5,13,(.10,.14,.40),bottom=True)
            mk_carpet(b,P,5.4,L-.2,.55,4.9,gy,[(.52,.46,.37),(.55,.48,.39),(.48,.42,.33)],rng,.42,.05);b.box(.35,.5,6.2,5.2,gy(5.2,3)-.15,2.9,CONC,(.50,.46,.39));l or [b.box(.3,.03,4.3,x,gy(x,2.7)+.05,2.7,CONC,(.40,.15,.11)) for x in(9.5,17.5,25.5)]
            # bakery stall south of the gateway, under the neem
            with b.at(-4.6,gy(-4.6,.5),.6):
                b.box(8.4,2.9,.06,0,-.1,-4.2,PLASTER,(.05,.05,.06));[b.box(.06,2.9,4.2,x,-.1,-2.1,PLASTER,(.06,.055,.06)) for x in(-4.2,4.2)];mk_sheets(b,-4.4,4.4,-4.5,1.3,3.15,2.80,[(.16,.13,.10),(.24,.24,.24)],rng);mk_shelf(b,-3.9,3.9,.8,2.2,-4.1,rng);cooler(b,-3.5,-.6,(.05,.12,.36));cooler(b,-2.6,-.6,(.05,.12,.36));cooler(b,3.5,-.6,RD);b.box(3.6,1.0,.6,.6,0,-.5,GLASS,(.17,.16,.13));b.box(3.7,.04,.7,.6,1.0,-.5,STEEL,(.40,.40,.38),bottom=True)
                b.box(6.4,.82,.07,.8,2.42,1.34,13,(.035,.06,.24),bottom=True);b.box(3.2,.80,.07,-2.9,2.95,1.30,13,(.04,.10,.34),bottom=True);p0=y*0;l or mk_plates(b,-1.6,3.9,1.98,2.36,1.33,8,1,(.05,.05,.06),rng)
                for x,z,r,c in((-1.6,2.6,20,(.55,.05,.04)),(-.8,3.1,200,(.55,.05,.04)),(1.0,2.7,-20,(.32,.48,.05)),(1.8,3.2,170,(.60,.46,.05)),(2.9,2.6,10,(.55,.05,.04))): chair(b,x,z,r,c)
        if l==0:
            for t,a,e,yy,w,h in sg+[('TIWARI BAKERS & FAST FOOD',-3.8,2.0,gy(-4.6,.5)+2.86,5.9,.52)]: p=P(a,e);board(p[0],S.y+yy,p[1],n[0],n[1],w,h,t)
        lods.append(b)
    R=lambda a0,a1,e0,e1:shapely.Polygon([P(a,e) for a,e in((a0,e0),(a1,e0),(a1,e1),(a0,e1))]);S.solid(R(GP,L,-D,.9),7.6);S.solid(R(0,.5,-D,.1),7.6);S.solid(R(-8.9,-.35,-3.7,.6),3);return S
def mk_gantry(lods): # green board over the road where it leaves the highway, and the bare steel frame of a tall hoarding
    o,ry=GAN;S=Site('Manipal University gantry',o[0],o[1],dem(*o),1200,220);th=np.radians(ry);ax=np.array((np.cos(th),-np.sin(th)));nz_=np.array((np.sin(th),np.cos(th)));GR=(.02,.20,.10);GY=(.30,.31,.31);W=6.6
    for l in(0,1):
        b=B(l)
        with b.at(0,0,0,ry):
            ys=[dem(*(np.array(o)+ax*s*W))-S.y for s in(-1,1)]
            for s,y in zip((-1,1),ys): [b.cyl(.09,7.6-y,s*W+q,y-.3,0,STEEL,GR,8) for q in(-.3,.3)];l or [b.bar((s*W-.3,y+h,0),(s*W+.3,y+h+.55,0),.035,STEEL,GR,4) for h in np.arange(.2,6.6-y,.6)];b.box(1.1,.5,.8,s*W,y-.3,0,CONC,(.45,.41,.35))
            b.box(2*W+1.2,1.05,.14,0,6.15,0,13,GR,bottom=True);[b.bar((-W-.6,h,0),(W+.6,h,0),.07,STEEL,GY,5) for h in(6.1,7.25)]
        q=np.array((630.6,1389.4))
        with b.at(q[0]-S.x,dem(*q)-S.y,q[1]-S.z,ry):
            [b.bar((i*.55,-.3,j*.55),(i*.55,12.2,j*.55),.11,STEEL,GY,5) for i in(-1,1) for j in(-1,1)];N=9 if not l else 3
            for i in range(N): h0,h1=12*i/N,12*(i+1)/N;[(b.bar((-.55,h0,j*.55),(.55,h1,j*.55),.05,STEEL,GY,4),b.bar((j*.55,h1,-.55),(j*.55,h0,.55),.05,STEEL,GY,4)) for j in(-1,1)]
            for z in(-.5,.5): [b.bar((-4.6,h,z),(4.6,h,z),.09,STEEL,GY,5) for h in(12.2,18.6)];[b.bar((x,12.2,z),(x,18.6,z),.07 if abs(x)<4 else .1,STEEL,GY,4) for x in np.linspace(-4.6,4.6,4 if l else 9)];l or [b.bar((-4.6+i*1.84,12.2+(i%2)*6.4,z),(-4.6+(i+1)*1.84,18.6-(i%2)*6.4,z),.05,STEEL,GY,4) for i in range(5)]
            b.box(8.2,.7,.05,.3,17.5,.58,13,(.03,.10,.36),bottom=True);b.box(1.8,.6,1.8,0,-.3,0,CONC,(.45,.41,.35))
        if l==0: [board(o[0]+nz_[0]*.12*s,S.y+6.70,o[1]+nz_[1]*.12*s,nz_[0]*s,nz_[1]*s,9.6,.80,'MANIPAL UNIVERSITY JAIPUR ') for s in(1,-1)]
        lods.append(b)
    for s in(-1,1): S.solid(shapely.Point(*(np.array(o)+ax*s*W)).buffer(.8,2),6)
    S.solid(shapely.Point(630.6,1389.4).buffer(.95,1),12);return S
def market_all(): return {'school':mk_school,'stationers':mk_stationers,'gantry':mk_gantry,'bulbul':mk_bulbul,'pappu':mk_pappu,'bazaar':mk_bazaar}
