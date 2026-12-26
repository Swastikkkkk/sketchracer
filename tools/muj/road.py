# Manipal University Road, run inside models.py: the gate of the hostels and the tall blocks B8 to B11 and the one beside them, behind their fence, after Street View of April 2026
# Known: two carriageways between square ochre piers 4.3 m high, an island with a clipped hedge and the blue board before them, a striped awning and a guard room on the right. The blocks have eight floors in bays: cream, maroon with small white balconies and a raised parapet, ochre. Only the side to the road was on a picture up close; the other sides go on in the same pattern
OY,CY,MR,YY=(.74,.325,.045),(.92,.56,.23),(.46,.085,.075),(.84,.66,.25)
HGA,HGB=-72.,116.2;HGO=GU*HGA+GV*HGB;HGR=110.7
def hostelgate(lods):
    rail,flat=VIPK['rail'],VIPK['flat'];tint=VIPK['tint'];S=Site('Hostel Gate',HGO[0],HGO[1],dem(*HGO),1300,230);c,s=np.cos(np.radians(HGR)),np.sin(np.radians(HGR));wd=lambda a,e:(S.x+a*c+e*s,S.z-a*s+e*c);gy=lambda a,e:dem(*wd(a,e))-S.y;P=shapely.Polygon;PX=(4.3,-4.3,-13.3,-21.7,-29.2);BRN=(.20,.085,.045);r=np.random.default_rng(5)
    box=lambda x,z,w,d,h:S.solid(P([wd(x+u*w/2,z+v*d/2) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]),h)
    for l in(0,1):
        b=B(l)
        with b.at(0,0,0,HGR):
            for x in PX:
                y=gy(x,0);b.box(1.2,3.62,1.2,x,y-.3,0,PLASTER,OY);b.box(1.26,.10,1.26,x,y+3.30,0,PLASTER,tint(BRN,.8),bottom=True);b.box(1.2,.78,1.2,x,y+3.40,0,PLASTER,(.33,.165,.085));b.box(1.32,.10,1.32,x,y+4.16,0,PLASTER,(.27,.125,.065),bottom=True);l or b.box(1.34,.35,1.34,x,y-.1,0,PLASTER,tint(OY,.7))
            for x0,x1 in((-12.65,-4.95),(-28.55,-22.35),(5.0,14.9),(18.2,21.5)):
                rail(b,x0,x1,0,gy((x0+x1)/2,0))
            # the island: black and yellow kerb, hedge round it, cycads, the blue board on two posts
            isl=P([(-4.3,1.6),(-4.4,11),(-5.6,15),(-8.2,16.4),(-10.6,15.2),(-11.9,11),(-12.0,1.6)]).buffer(-.4).buffer(.4);flat(b,isl,.16,gy,GRASS,(.13,.18,.05),(.5,.47,.4),.05)
            R=orient(np.array(isl.buffer(.03).exterior.coords)[:-1],1);R=np.r_[R,R[:1]];LN=shapely.LineString(R);n=int(LN.length/.9)
            for i in range(n):
                p,q=(np.array(LN.interpolate(t/n,normalized=True).coords[0]) for t in(i,i+1));m=(p+q)/2;d=q-p
                with b.at(m[0],gy(*m),m[1],float(np.degrees(np.arctan2(-d[1],d[0])))): b.box(float(np.hypot(*d))+.02,.20,.16,0,0,0,PLASTER,(.62,.40,.03) if i%2 else (.02,.02,.02))
            hedge(b,np.array(isl.buffer(-.75).exterior.coords),lambda x,z:gy(x,z)+.12,.62,.62,l)
            for x,z,h in((-7.2,5.2,1.2),(-9.6,8.2,1.0),(-6.4,8.6,.9)): put(b,x,gy(x,z)+.1,z,r.uniform(0,360) if not l else 0,5,1.15,1.15,h*.62,4)
            y=gy(-8.85,12.2);b.box(2.15,1.95,.16,-8.85,y+.62,12.2,13,(.012,.055,.42),bottom=True);[b.box(.09,.8,.09,-8.85+u,y,12.15,STEEL,(.2,.2,.21)) for u in(-.8,.8)]
            # the side for people on foot: paved step with the same kerb, awning, guard room, pots
            stp=P([(5.1,1.0),(5.1,9.5),(7.0,13.2),(10.6,13.8),(14.6,10.5),(14.8,1.0)]);flat(b,stp,.17,gy,PLASTER,(.40,.215,.15),(.5,.47,.4),.03);R=orient(np.array(stp.buffer(.02).exterior.coords)[:-1],1);R=np.r_[R,R[:1]];LN=shapely.LineString(R);n=int(LN.length/.9)
            for i in range(n):
                p,q=(np.array(LN.interpolate(t/n,normalized=True).coords[0]) for t in(i,i+1));m=(p+q)/2;d=q-p
                with b.at(m[0],gy(*m),m[1],float(np.degrees(np.arctan2(-d[1],d[0])))): b.box(float(np.hypot(*d))+.02,.21,.14,0,0,0,PLASTER,(.62,.40,.03) if i%2 else (.02,.02,.02))
            y=gy(10,4);x0,x1,z0,z1=5.4,14.4,1.4,6.4;k=18
            for i in range(k if not l else 6):
                kk=k if not l else 6;u,v=x0+(x1-x0)*i/kk,x0+(x1-x0)*(i+1)/kk;cc=(.62,.42,.055) if i%2 else (.025,.10,.36)
                two(b,(u,y+2.75,z1),(v,y+2.75,z1),(v,y+3.35,z0),(u,y+3.35,z0),13,cc);two(b,(u,y+2.45,z1+.02),(v,y+2.45,z1+.02),(v,y+2.76,z1+.02),(u,y+2.76,z1+.02),13,cc)
            for x in(x0+.1,(x0+x1)/2,x1-.1): b.box(.09,2.75,.09,x,y,z1-.1,STEEL,(.05,.05,.055));b.box(.09,3.3,.09,x,y,z0+.1,STEEL,(.05,.05,.055))
            for x in(7.4,9.6): b.box(.32,1.05,1.3,x,y+.15,4.2,STEEL,(.42,.43,.44))
            b.box(.75,1.15,.6,5.9,gy(5.9,9)+.16,8.8,13,(.72,.72,.70))
            y=gy(16.5,0);b.box(3.1,3.0,3.0,16.5,y-.1,-.4,PLASTER,OY);b.box(3.6,.18,3.6,16.5,y+2.9,-.4,PLASTER,(.33,.165,.085),bottom=True);window(b,16.5,y+1.1,1.6,1.1,shade=False,frame=(.45,.42,.36))
            with b.at(16.5,y,-.4,-90): 
                b.quad((-.5,0,1.57),(.5,0,1.57),(.5,2.1,1.57),(-.5,2.1,1.57),PLASTER,(.09,.055,.035))
            yy=gy(8.8,11.4)+.16
            for j,(rr,hh) in enumerate(((1.55,.30),(1.05,.55))): b.cyl(rr,hh,8.8,yy,11.4,PLASTER,tint(OY,.9),16 if not l else 8)
            if not l:
                for i in range(15): t=i*.42;q=1.32 if i%2 else .85;h0=.30 if i%2 else .55;x,z=8.8+np.cos(t)*q,11.4+np.sin(t)*q;b.cyl(.10,.24,x,yy+h0,z,PLASTER,(.42,.13,.06),8,r1=.15);shrub(b,x,yy+h0+.2,z,.20,0,l,r)
            # the welcome board on its two trestles, beside the way out
            with b.at(-13.6,gy(-13.6,15.5),15.5,8):
                for x in(-1.35,1.35):
                    for e in(-1,1):
                        for k_ in range(4 if not l else 1): t0,t1=(k_/4,(k_+1)/4) if not l else (0,1);b.bar((x+e*.5*(1-t0),1.25*t0,0),(x+e*.5*(1-t1),1.25*t1,0),.07,PLASTER,(.55,.04,.03) if k_%2 else (.75,.74,.70))
                b.box(1.9,.85,.05,0,.30,0,13,(.78,.66,.12),bottom=True)
        lods.append(b)
    for x in PX: box(x,0,1.3,1.3,4.2)
    for x0,x1 in((-12.65,-4.95),(-28.55,-22.35),(5.0,14.9),(18.2,21.5)): box((x0+x1)/2,0,x1-x0,.35,2.4)
    box(16.5,-.4,3.2,3.1,3);box(8.8,11.4,2.8,2.8,.9);box(-8.85,12.2,2.2,.4,2.4)
    nx,nz=s,c;p=wd(-8.85,12.30);y=S.y+gy(-8.85,12.2);board(p[0],y+1.55,p[1],nx,nz,1.7,.95,'GHS');board(p[0],y+2.32,p[1],nx,nz,1.9,.26,'MANIPAL UNIVERSITY JAIPUR');p=wd(-13.6,15.56);board(p[0],S.y+gy(-13.6,15.5)+.74,p[1],nx,nz,1.6,.35,'WELCOMES YOU')
    for x in(0,-17.5): p=wd(x,0);GLIST.append([round(float(v),2) for v in(p[0],p[1],dem(*p),HGR,7.3)]+[2])
    S.hide=[[-17.0,149.6]];p=wd(-6,0);GATES.append((p[0],p[1],25.));return S
# B8 to B11, outlines in campus grid metres
TWR={'b8':[(-102.6,-74.8),(-160.9,-75.2),(-160.9,-61.7),(-137.0,-61.5),(-137.0,-53.1),(-121.3,-53.0),(-121.3,-61.1),(-110.3,-61.0),(-110.4,-39.9),(-96.3,-39.8),(-96.2,-70.5),(-102.6,-70.6)],
'b9':[(-161.8,-117.8),(-213.3,-117.7),(-212.8,-87.9),(-196.2,-87.2),(-196.6,-103.4),(-181.1,-103.1),(-166.1,-102.3),(-165.8,-85.5),(-149.3,-85.5),(-149.7,-121.8),(-161.6,-121.5)],
'b10':[(-236.3,-65.8),(-230.6,-65.8),(-230.5,-61.8),(-169.8,-62.0),(-170.0,-75.2),(-222.6,-75.1),(-223.0,-113.1),(-236.7,-113.1)],
'b11':[(-160.0,-191.9),(-258.0,-192.0),(-257.9,-174.0),(-160.0,-174.0)],'b12':[(-183.0,-152.0),(-258.0,-152.0),(-258.0,-134.0),(-182.9,-134.0)]}
BAYS=(('C',6.5),('M',5.4),('O',15.),('M',3.8))
def tower(id,near):
    def f(lods):
        O=np.array([GU*a+GV*e for a,e in TWR[id]]);pg=shapely.Polygon(O);c=pg.centroid;S=Site({'b8':'B8 Hostel','b9':'B9 Hostel','b10':'B10 Hostel','b11':'B11 Hostel','b12':'Hostel block'}[id],c.x,c.y,base(O),2600,near);R=O-[S.x,S.z];FH,GF=3.2,3.5;H=GF+7*FH+1.05;S.solid(pg,H);far=id in('b11','b12')
        S.hide=[[round(float(v),1) for v in q] for q in HIDES[id]]
        for l in(0,1):
            b=B(l);b.prism(R,H-.95,H-.9,CONC,(.40,.37,.32),wall=False);k0=0
            for L in walls(b,R):
                n=max(1,round(L/30.7));P=list(BAYS)*n if L>22 else [BAYS[2],BAYS[3]] if L>13 else [BAYS[2]] if L>6.5 else [BAYS[1]];w=sum(q[1] for q in P);x=0;k0+=1
                for i,(k,q) in enumerate(P):
                    q*=L/w;m=k=='M';col=MR if m else (YY if far else CY) if k=='C' else OY;top=H+(2.9 if m else 0);z=.35 if m else 0;xc=x+q/2
                    b.quad((x,-1.5,z),(x+q,-1.5,z),(x+q,top,z),(x,top,z),PLASTER,col)
                    if m:
                        b.quad((x,-1.5,0),(x,-1.5,z),(x,top,z),(x,top,0),PLASTER,col);b.quad((x+q,-1.5,z),(x+q,-1.5,0),(x+q,top,0),(x+q,top,z),PLASTER,col);b.quad((x+q,H-1,-2.4),(x,H-1,-2.4),(x,top,-2.4),(x+q,top,-2.4),PLASTER,col);b.quad((x,H-1,-2.4),(x,H-1,0),(x,top,0),(x,top,-2.4),PLASTER,col);b.quad((x+q,H-1,0),(x+q,H-1,-2.4),(x+q,top,-2.4),(x+q,top,0),PLASTER,col);b.quad((x,top-.02,z),(x+q,top-.02,z),(x+q,top-.02,-2.4),(x,top-.02,-2.4),CONC,(.40,.37,.32))
                        if not l:
                            for e in(x+.09,x+q-.09): b.quad((e-.07,0,z+.02),(e+.07,0,z+.02),(e+.07,top,z+.02),(e-.07,top,z+.02),PLASTER,(.74,.70,.62)) # the white edge
                    else: b.quad((x+q,H-1,-.2),(x,H-1,-.2),(x,H,-.2),(x+q,H,-.2),PLASTER,col);b.quad((x,H,0),(x+q,H,0),(x+q,H,-.2),(x,H,-.2),PLASTER,(.62,.55,.42))
                    if not l:
                        for j in range(int(q/1.35)): u=x+(j+.5)*q/int(q/1.35);b.quad((u-.21,top-.66,z+.02),(u+.21,top-.66,z+.02),(u+.21,top-.26,z+.02),(u-.21,top-.26,z+.02),PLASTER,(.10,.065,.04))
                    U=(.5,) if m else (.20,.80) if k=='C' else (.10,.36,.60,.90) if q>11 else (.25,.75) if q>5 else (.5,)
                    for fl in range(8):
                        y=GF+(fl-1)*FH if fl else 0
                        for j,t in enumerate(U):
                            u=x+q*t
                            if fl==0 and k=='O' and j in(1,2) and q>11: continue
                            window(b,u,y+.95,1.75 if not m else 1.45,1.35,shade=False,frame=(.70,.64,.54)) if z==0 else None
                            if m:
                                with b.at(0,0,z): window(b,u,y+.95,1.45,1.35,shade=False,frame=(.70,.64,.54))
                            if l: continue
                            sh=2.25 if not m else 1.8;yy=y+2.38;T=tuple(np.array(col)*.92);b.quad((u-sh/2,yy,z+.62),(u+sh/2,yy,z+.62),(u+sh/2,yy+.42,z),(u-sh/2,yy+.42,z),PLASTER,col);b.quad((u-sh/2,yy-.02,z),(u+sh/2,yy-.02,z),(u+sh/2,yy-.02,z+.62),(u-sh/2,yy-.02,z+.62),PLASTER,tuple(np.array(col)*.6));b.tri([[(u-sh/2,yy,z),(u-sh/2,yy,z+.62),(u-sh/2,yy+.42,z)],[(u+sh/2,yy,z+.62),(u+sh/2,yy,z),(u+sh/2,yy+.42,z)]],PLASTER,T)
                            if fl and (m or(k=='O' and j in(1,2) and (fl+j)%2)): w2=.95;b.quad((u-w2,y+.02,z+.55),(u+w2,y+.02,z+.55),(u+w2,y+.88,z+.55),(u-w2,y+.88,z+.55),JALI,(.74,.72,.67));b.quad((u-w2,y+.02,z),(u-w2,y+.02,z+.55),(u-w2,y+.88,z+.55),(u-w2,y+.88,z),JALI,(.74,.72,.67));b.quad((u+w2,y+.02,z+.55),(u+w2,y+.02,z),(u+w2,y+.88,z),(u+w2,y+.88,z+.55),JALI,(.74,.72,.67));b.box(2*w2+.08,.09,.62,u,y+.86,z+.29,PLASTER,(.74,.72,.67),bottom=True);b.quad((u-w2,y+.02,z),(u+w2,y+.02,z),(u+w2,y+.02,z+.55),(u-w2,y+.02,z+.55),PLASTER,(.30,.27,.22))
                        if k=='C' and not l and fl and q>5: # a blank frame between the two windows
                            for a0,a1,h0,h1 in((-.75,.75,.80,.88),(-.75,.75,2.32,2.40),(-.75,-.67,.88,2.32),(.67,.75,.88,2.32)): b.quad((xc+a0,y+h0,.02),(xc+a1,y+h0,.02),(xc+a1,y+h1,.02),(xc+a0,y+h1,.02),PLASTER,(.74,.68,.55))
                    if k=='O' and q>11: # the way in: a dark porch under a flat slab
                        b.quad((xc-2.4,-.3,.03),(xc+1.6,-.3,.03),(xc+1.6,2.9,.03),(xc-2.4,2.9,.03),PLASTER,(.05,.035,.025));b.box(4.8,.28,1.9,xc-.4,2.95,.95,PLASTER,(.70,.64,.54),bottom=True);l or [b.box(.32,3.0,.32,xc-.4+e,0,1.7,PLASTER,(.70,.64,.54)) for e in(-2.2,2.2)]
                    x+=q
            rr=np.random.default_rng(len(id)+int(id[1:]));q=shapely.Polygon(R).buffer(-4.5);bx=q.bounds
            for i in range(14):
                x,z=rr.uniform(bx[0],bx[2]),rr.uniform(bx[1],bx[3])
                if q.contains(shapely.Point(x,z)):
                    with b.at(x,H-.92,z,20.7): (b.box(3.6,2.7,3.2,0,0,0,PLASTER,CY) if i%4==0 else b.box(2.2,1.1,1.5,0,0,0,STEEL,(.45,.45,.44)))
            lods.append(b)
        return S
    return f
TOWP={'b8': [(-163.5, -11.3), (-143.4, -14.2), (-132.4, -22.7), (-120.4, -26.5), (-114.5, -10.7)], 'b9': [(-230.6, -31.0), (-225.1, -16.8), (-215.5, -36.6), (-201.3, -41.6), (-186.6, -47.2), (-180.7, -32.1)], 'b10': [(-244.9, 1.4), (-239.0, 16.7), (-224.2, 11.5), (-207.8, 5.2), (-251.8, -16.4), (-191.4, -1.1)], 'b11': [(-297.2, -83.3), (-279.8, -89.9), (-262.3, -96.5), (-243.8, -103.5), (-224.2, -110.9)], 'b12': [(-283.2, -45.9), (-265.6, -52.5), (-248.1, -59.1), (-230.5, -65.8)]} # the plain buildings that stood in their place
HIDES={k:[] for k in TWR}
def pool(lods): # the reservoir of the university between B9 and the road: open water in a concrete bank
    P=[GU*a+GV*e for a,e in((-146,-169),(-106,-169),(-106,-87),(-146,-87))];c=np.mean(P,0);S=Site('Reservoir',c[0],c[1],base(np.array(P)),900,160);S.hide=[[-138.3,-70.4]];h=max(dem(*p) for p in P)-S.y+.35;q=shapely.Polygon([p-c for p in P])
    for l in(0,1):
        b=B(l);A,I,W2=(orient(np.array(q.buffer(d,join_style=2).exterior.coords)[:-1],1) for d in(3.2,1.,-.6))
        k=int(np.argmin(np.hypot(*(I-A[0]).T)));I=np.roll(I,-k,0);k=int(np.argmin(np.hypot(*(W2-A[0]).T)));W2=np.roll(W2,-k,0)
        for i in range(4):
            j=(i+1)%4;v=lambda p,y:(p[0],y,p[1]);b.quad(v(A[i],-1.2),v(A[j],-1.2),v(I[j],h+.5),v(I[i],h+.5),CONC,(.40,.35,.27));b.quad(v(I[i],h+.5),v(I[j],h+.5),v(W2[j],h+.45),v(W2[i],h+.45),CONC,(.52,.49,.43));b.quad(v(W2[i],h+.45),v(W2[j],h+.45),v(W2[j],h-.4),v(W2[i],h-.4),CONC,(.30,.29,.26))
        b.quad(*[(p[0],h,p[1]) for p in W2],WATER,(.012,.030,.024));lods.append(b)
    S.solid(shapely.Polygon(P).buffer(2.2),1.2);return S
def babaside(lods): # beside Baba Ki Thadi: the split cane fence goes on, a thicket behind it
    p0,p1=np.array((-83.6,-73.2)),np.array((-79.9,-64.5));m=(p0+p1)/2;d=p1-p0;L=float(np.hypot(*d));ry=float(np.degrees(np.arctan2(-d[1],d[0])));S=Site('Baba fence',m[0],m[1],dem(*m),500,120);gy=lambda x,z:dem(S.x+x,S.z+z)-S.y
    for l in(0,1):
        b=B(l);r=np.random.default_rng(4);n=int(L/.06) if not l else 6
        for i in range(n):
            t=(i+.5)/n;p=p0+d*t-m
            with b.at(p[0],gy(*p),p[1],ry): b.box(L/n*.92,1.75+r.uniform(-.14,.16),.05,0,-.05,r.uniform(-.03,.03),PLASTER,tuple(np.array((.17,.115,.065))*r.uniform(.6,1.45)))
        e=np.array((d[1],-d[0]))/L # away from the street
        for i in range(12): q=p0+d*(i/9-.05)+e*r.uniform(1.3,4.6)-m;shrub(b,q[0],gy(*q)-.1,q[1],r.uniform(1.1,1.75) if not l else 1.4,0,l,r,1 if i%3 else 2)
        lods.append(b)
    S.solid(shapely.LineString([p0,p1]).buffer(.15),1.7);return S
def highside(lods): # on the road before Highland: the transformer on its poles, the lattice mast, the bend sign and the blue container across the way
    o=np.array((-180.,-562.));S=Site('Highland roadside',o[0],o[1],dem(*o),900,170);gy=lambda x,z:dem(x,z)-S.y;at=lambda b,x,z,ry:b.at(x-S.x,gy(x,z),z-S.z,ry);RST=(.13,.055,.035)
    for l in(0,1):
        b=B(l)
        with at(b,-189.2,-551.6,-54): # square lattice mast, 11 m
            H=11.;w=lambda y:.46-.26*y/H
            for sx in(-1,1):
                for sz in(-1,1): b.bar((sx*w(0),0,sz*w(0)),(sx*w(H),H,sz*w(H)),.075,STEEL,RST)
            n=9 if not l else 3
            for i in range(n):
                y0,y1=H*i/n,H*(i+1)/n;a,c=w(y0),w(y1)
                for u,v in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))): b.bar((u[0]*a,y0,u[1]*a),(v[0]*c,y1,v[1]*c),.045,STEEL,RST);l or b.bar((v[0]*a,y0,v[1]*a),(u[0]*c,y1,u[1]*c),.045,STEEL,RST)
            b.box(2.4,.09,.09,0,H-.5,0,STEEL,RST,bottom=True);b.box(1.7,.09,.09,0,H-1.7,0,STEEL,RST,bottom=True)
        with at(b,-192.6,-549.8,-54): # two concrete poles with the transformer between them
            for x in(-1.5,1.5): b.box(.30,8.2,.30,x,0,0,PLASTER,(.42,.40,.36),taper=.05)
            for y in(2.95,6.3,7.7): b.box(3.7,.13,.13,0,y,.2,STEEL,RST,bottom=True);b.box(3.7,.13,.13,0,y,-.2,STEEL,RST,bottom=True)
            b.box(1.25,1.0,.75,0,3.1,0,STEEL,(.13,.14,.085),bottom=True);b.box(1.5,.12,.95,0,4.1,0,STEEL,(.13,.075,.045),bottom=True);b.cyl(.17,.95,.1,4.5,0,STEEL,(.13,.075,.045),8)
            for x in(-.4,0,.4): b.cyl(.06,.42,x,4.2,.25,STEEL,(.25,.12,.07),6)
            for x in np.arange(-.6,.7,.2) if not l else (): b.box(.05,.75,.18,x,3.2,.46,STEEL,(.11,.12,.075))
        with at(b,-188.0,-546.4,-20): b.box(.09,2.1,.09,0,0,0,STEEL,(.10,.07,.06));b.tri([[(-.48,1.25,.06),(.48,1.25,.06),(0,2.12,.06)]],13,(.55,.03,.03));b.tri([[(-.33,1.34,.07),(.33,1.34,.07),(0,1.94,.07)]],13,(.74,.73,.70));b.tri([[(.48,1.25,-.0),(-.48,1.25,-.0),(0,2.12,-.0)]],STEEL,(.3,.3,.3))
        r=np.random.default_rng(9)
        for i in range(14 if not l else 5): x,z=-189.4+r.uniform(-1.9,1.9),-547.9+r.uniform(-1.4,1.4);q=r.uniform(.25,.52);ctx=at(b,x,z,r.uniform(0,180));ctx.__enter__();b.box(q*2,q*1.2,q*1.4,0,-.08,0,CONC,tuple(np.array((.50,.41,.33))*r.uniform(.8,1.15)),taper=.12);ctx.__exit__(None,None,None)
        with at(b,-169.3,-580.2,30.8): # the container
            BL=(.020,.045,.30);b.box(6.1,2.55,2.44,0,.12,0,STEEL,BL)
            if not l:
                for i in range(20):
                    for sg in(-1,1): b.box(.13,2.2,.05,-2.85+i*.3,.30,sg*1.235,STEEL,tuple(np.array(BL)*.75))
                b.quad((.2,1.1,1.29),(1.9,1.1,1.29),(1.9,2.0,1.29),(.2,2.0,1.29),13,(.62,.62,.60));[b.box(6.12,.12,.12,0,y,sg*1.2,STEEL,tuple(np.array(BL)*.8)) for y in(.12,2.57) for sg in(-1,1)]
        lods.append(b)
    for x,z,w,d,h in((-189.2,-551.6,1.,1.,9),(-192.6,-549.8,3.6,.8,7),(-189.4,-547.9,3.4,2.4,.8)): S.solid(shapely.box(x-w/2,z-d/2,x+w/2,z+d/2),h)
    a=np.radians(30.8);S.solid(shapely.Polygon([(-169.3+u*3.05*np.cos(a)+v*1.22*np.sin(a),-580.2-u*3.05*np.sin(a)+v*1.22*np.cos(a)) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]),2.6);return S
def road_all():
    for k,(x,z) in [(k,q) for k,v in TOWP.items() for q in v]: HIDES[k].append((x,z))
    return {'gate_ghs':hostelgate,'pool8':pool,'babaside':babaside,'highside':highside,**{k:tower(k,190 if k=='b8' else 150) for k in TWR}}
