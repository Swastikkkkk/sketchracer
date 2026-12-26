# Academic Block 3 and the Lecture Hall Complex. Run inside models.py after college.py. After the architect's photographs (Hafeez Contractor, 2023 and 2025), sizes along the walls from the satellite picture of 2026
FP,FG,HJ=22,23,24 # clean paint, the same with grooves across it, white screens of six pointed stars
N3=(.42,.238,.050);N3D=(.29,.145,.034);N3W=(.74,.73,.70);N3T=(.36,.075,.055);N3G=(.030,.030,.034);N3R=(.235,.040,.034)
def n3wall(b,x0,x1,y0,y1,z=0,c=None,m=22): # in lengths of ten metres, so that a dark corner stays in its corner
    n=max(1,int(round((x1-x0)/10))) if not b.lod else 1;X=np.linspace(x0,x1,n+1);[b.quad((u,y0,z),(v,y0,z),(v,y1,z),(u,y1,z),m,c or N3) for u,v in zip(X[:-1],X[1:])]
def n3screen(b,x,y,w,h,z,arched=False,fr=.055): # a white frame and the screen in it, h up to the crown of an arch
    n=8 if not b.lod else 4;y1=y+h-(w/2 if arched else 0)
    for q,m,zz in((0,13,z),(fr,HJ,z+.018)) if not b.lod else ((0,HJ,z),):
        r=w/2-q;b.quad((x-r,y+q,zz),(x+r,y+q,zz),(x+r,y1-(0 if arched else q),zz),(x-r,y1-(0 if arched else q),zz),m,N3W)
        if arched: t=np.linspace(0,np.pi,n+1);E_=np.c_[x+np.cos(t)*r,y1+np.sin(t)*r,np.full(n+1,zz)];b.tri(np.stack([np.repeat(np.array([[x,y1,zz]]),n,0),E_[:-1],E_[1:]],1),m,N3W)
def n3rects(b,x0,x1,y0,y1,X,w,y,h,z,d=.30,fill=None,col=None,mat=22,rc=None): # wall from x0 to x1 and y0 to y1 with a row of square openings set d deep
    col=col or N3;rc=rc or col;fill=fill or(lambda x:n3screen(b,x,y,w,h,z-d))
    if b.lod:
        b.quad((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),mat,col);[n3screen(b,x,y,w,h,z+.08) for x in X];return
    n3wall(b,x0,x1,y0,y,z,col,mat);n3wall(b,x0,x1,y+h,y1,z,col,mat);e=[x0]+[v for x in X for v in(x-w/2,x+w/2)]+[x1]
    for u,v in zip(e[::2],e[1::2]): b.quad((u,y,z),(v,y,z),(v,y+h,z),(u,y+h,z),mat,col)
    for x in X:
        l,r=x-w/2,x+w/2;b.quad((l,y,z),(l,y,z-d),(l,y+h,z-d),(l,y+h,z),FP,rc);b.quad((r,y,z-d),(r,y,z),(r,y+h,z),(r,y+h,z-d),FP,rc);b.quad((l,y+h,z-d),(r,y+h,z-d),(r,y+h,z),(l,y+h,z),FP,rc);b.quad((l,y,z),(r,y,z),(r,y,z-d),(l,y,z-d),FP,rc);fill(x)
def n3arches(b,x0,x1,y0,y1,X,w,y,h,z,d=.30,col=None,screen=True): # the same with round heads, X evenly spaced
    col=col or N3
    if b.lod: b.quad((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),FP,col);[n3screen(b,x,y,w,h,z+.08,True) for x in X];return
    p=X[1]-X[0] if len(X)>1 else min(x1-X[0],X[0]-x0)*2;p=min(p,2*(X[0]-x0),2*(x1-X[-1]));y>y0 and b.quad((x0,y0,z),(x1,y0,z),(x1,y,z),(x0,y,z),FP,col)
    e=[x0]+[v for x in X for v in(x-p/2,x+p/2)]+[x1];[v-u>.02 and b.quad((u,y,z),(v,y,z),(v,y1,z),(u,y1,z),FP,col) for u,v in zip(e[::2],e[1::2])]
    for x in X: panel(b,p,y1-y,w,h-w/2,w/2,d,FP,col,x,y,z,back=None,kind='round',n=8,inner=FP,icol=col);b.quad((x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z-d),(x-w/2,y,z-d),FP,col);screen and n3screen(b,x,y,w,h,z-d,True)
def n3eave(b,x0,x1,y,z0,out,rise,z1=None,ends=(1,1)): # red tiles falling outwards, a white moulded edge
    o=z0+out;b.quad((x0,y,o),(x1,y,o),(x1,y+rise,z0),(x0,y+rise,z0),PLASTER,N3T);b.quad((x0,y-.42,o),(x1,y-.42,o),(x1,y,o),(x0,y,o),FP,N3W);b.quad((x0,y-.42,z0),(x1,y-.42,z0),(x1,y-.42,o),(x0,y-.42,o),FP,(.52,.42,.28))
    for x,s in((x0,-1),(x1,1)):
        if ends[s>0]: P=[(x,y-.42,o),(x,y-.42,z0),(x,y+rise,z0),(x,y,o)];b.quad(*(P if s>0 else P[::-1]),FP,N3W)
    if not b.lod: b.box(x1-x0,.13,.16,(x0+x1)/2,y-.10,o+.06,FP,N3W,bottom=True);[b.bar((x,y+.03,o),(x,y+rise+.03,z0),.08,PLASTER,tuple(np.array(N3T)*1.2),3) for x in np.linspace(x0+.1,x1-.1,max(2,int((x1-x0)/.8)))]
def n3bay(b,x0,x1,y0,yc,zp,rows,k=3,low=None,w=1.32,pit=1.95): # a flat bay standing zp before the wall, a white ledge on top. rows: heights of the square screens; low: (foot, height) of tall arched ones under a white band
    xc=(x0+x1)/2;X=[xc+(i-(k-1)/2)*pit for i in range(k)];y=y0
    for x,s in((x0,1),(x1,-1)): P=[(x,y0,0),(x,y0,zp),(x,yc,zp),(x,yc,0)];b.quad(*(P if s>0 else P[::-1]),FP,N3)
    if low: ya=low[0]+low[1]+.75;n3arches(b,x0,x1,y0,ya,X,w+.15,low[0],low[1],zp);b.box(x1-x0+.30,.26,.30,xc,ya-.26,zp-.02,FP,N3W,bottom=True);y=ya
    e=[y]+[(rows[i]+2.0+rows[i+1])/2 for i in range(len(rows)-1)]+[yc];[n3rects(b,x0,x1,e[i],e[i+1],X,w,rows[i],2.0,zp) for i in range(len(rows))]
    b.box(x1-x0+.36,.24,zp+.24,xc,yc,zp/2+.06,FP,N3W,bottom=True)
def n3slots(b,x0,x1,H,col=(.10,.05,.02),z=.012,group=0): # slits through the parapet
    if not b.lod: [b.quad((x-.07,H-1.02,z),(x+.07,H-1.02,z),(x+.07,H-.40,z),(x-.07,H-.40,z),13,col) for i,x in enumerate(np.arange(x0+.3,x1-.2,.50)) if not group or i%group<group-2]
def n3top(b,l,H): b.quad((0,H,0),(l,H,0),(l,H,-.3),(0,H,-.3),FP,N3);b.lod or b.quad((l,H,-.3),(0,H,-.3),(0,H-1.05,-.3),(l,H-1.05,-.3),FP,N3)
def n3stairs(b,x0,x1,H,zp=1.0,rows=(2.9,7.2,11.3,15.2)): # stair tower with one wide screen on each floor
    xc=(x0+x1)/2;w=x1-x0;e=[0]+[y+1.5+1.35 for y in rows[:-1]]+[H]
    for i,y in enumerate(rows): n3rects(b,x0,x1,e[i],e[i+1],[xc-.4],2.3,y,1.45,zp)
    for x,s in((x0,1),(x1,-1)): P=[(x,0,-6.),(x,0,zp),(x,H,zp),(x,H,-6.)];b.quad(*(P if s>0 else P[::-1]),FP,N3)
    b.quad((x0,H,zp),(x1,H,zp),(x1,H,-6.),(x0,H,-6.),FP,N3);b.quad((x1,0,-6.),(x0,0,-6.),(x0,H,-6.),(x1,H,-6.),FP,N3)
def n3facade(b,l,H,m0=0,m1=0): # Academic Block 3: bays with tall screens below, two floors of square ones above
    n3wall(b,m0,l-m1,0,H);n3top(b,l,H);L=l-m0-m1;n3slots(b,m0,l-m1,H,group=8)
    if L<7: L>2 and [n3screen(b,m0+L/2,y,1.2,1.7,.03) for y in(1.6,5.6,9.7,13.4)];return
    k=max(1,int(round(L/10.4)));w=L/k
    for i in range(k): x=m0+(i+.5)*w;n3bay(b,x-w*.37,x+w*.37,0,H-1.25,.55,(9.75,13.15),low=(.55,7.4),pit=min(1.95,w*.215))
def mandana(b,x,y,w,h,z): # white lace painted on brown, set deep in a white frame: a medallion in the middle, halves above and below, quarters in the corners
    b.quad((x-w/2,y,z),(x+w/2,y,z),(x+w/2,y+h,z),(x-w/2,y+h,z),FP,(.33,.150,.040));z+=.012
    if b.lod: r=w*.36;b.tri([[(x-r,y+h/2,z+.05),(x,y+h/2-r*1.15,z+.05),(x+r,y+h/2,z+.05)],[(x-r,y+h/2,z+.05),(x+r,y+h/2,z+.05),(x,y+h/2+r*1.15,z+.05)]],13,(.58,.50,.40));return
    P=[]
    def add(poly,flip=0): # clip to the panel
        g=shapely.Polygon(poly).buffer(0).intersection(shapely.box(x-w/2+.08,y+.08,x+w/2-.08,y+h-.08))
        for p in shapely.get_parts(g):
            if p.geom_type!='Polygon' or p.area<.002: continue
            r=np.array(p.exterior.coords)[:-1];import mapbox_earcut as ec_;T=ec_.triangulate_float64(r,np.array([len(r)],np.uint32)).reshape(-1,3);Q=np.c_[r,np.full(len(r),z)][T];n_=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0])[:,2];Q[n_<0]=Q[n_<0][:,::-1];P.append(Q)
    def petal(cx,cy,a,r0,r1,wd): u=np.array([np.cos(a),np.sin(a)]);v=np.array([-u[1],u[0]]);c=np.array([cx,cy]);add([c+u*r0,c+u*(r0*.45+r1*.55)+v*wd,c+u*r1,c+u*(r0*.45+r1*.55)-v*wd])
    def ros(cx,cy,R): 
        for k in range(16): a=k*np.pi/8;e=1.16 if k%4==0 else .93 if k%2==0 else .80;petal(cx,cy,a,R*.52,R*e,R*.105)
        for k in range(12): petal(cx,cy,(k+.5)*np.pi/6,R*.18,R*.50,R*.085)
        for k in range(8): petal(cx,cy,k*np.pi/4,0,R*.15,R*.05)
        for k in range(8): a=(k+.5)*np.pi/4;c=np.array([cx,cy])+R*.98*np.array([np.cos(a),np.sin(a)]);[petal(c[0],c[1],a+q,0,R*.26,R*.05) for q in(-1.1,-.4,.4,1.1)]
    ros(x,y+h/2,w*.36);ros(x,y,w*.30);ros(x,y+h,w*.30)
    for sx in(-1,1):
        for v in(.27,.73): ros(x+sx*w/2,y+h*v,w*.17)
    b.tri(np.concatenate(P),13,(.66,.62,.55))
def ab3(lods):
    R=clean(ring('1244851612'));c=shapely.Polygon(R).centroid;S=Site('Academic Block 3',c.x,c.y,base(R),2600,185);g=shapely.Polygon(R);H,T=17.4,22.2;S.solid(g,H);A=lambda p:(float(np.dot(p,GU)),float(np.dot(p,GV)));SO=np.array([S.x,S.z])
    TW=[(110.9,-74.3,-1,-1,T,1),(37.2,-73.4,1,-1,H+1.7,0),(108.7,-199.6,-1,1,H+1.7,0),(47.7,-200.,1,1,H+1.7,0)];s_=8.4
    for l in(0,1):
        b=B(l);r=S.loc(R);b.prism(r,H-1.05,H-1.0,CONC,(.52,.48,.42),wall=False);q=orient(R,1)
        for i in range(len(q)):
            a,e=q[i],q[(i+1)%len(q)];d=e-a;L=float(np.hypot(*d))
            if L<.4: continue
            m=A((a+e)/2);n_=A(np.array([-d[1],d[0]])/L);o=a-SO;pa,pe=A(a),A(e);tw=lambda p:s_ if any(np.hypot(p[0]-t[0],p[1]-t[1])<4 for t in TW) else 0
            with b.at(o[0],0,o[1],np.degrees(np.arctan2(-d[1],d[0]))):
                if L>20 and 53<m[0]<86 and -125<m[1]<-116 and n_[1]>.7: # the auditorium's painted side
                    HA=15.6;zf=.9;n3wall(b,0,L,0,H);n3top(b,L,H);w=7.4;X=(L*.20,L*.52);xs=L*.74
                    ee=[0,X[0]-w/2,X[0]+w/2,X[1]-w/2,X[1]+w/2,xs-.75,xs+.75,L*.84];y0,y1=.7,13.2
                    b.quad((0,0,zf),(ee[-1],0,zf),(ee[-1],y0,zf),(0,y0,zf),FP,N3);b.quad((0,y1,zf),(ee[-1],y1,zf),(ee[-1],HA,zf),(0,HA,zf),FP,N3);b.quad((0,HA,zf),(ee[-1],HA,zf),(ee[-1],HA,0),(0,HA,0),FP,N3);b.quad((ee[-1],0,zf),(ee[-1],0,0),(ee[-1],HA,0),(ee[-1],HA,zf),FP,N3);b.quad((0,0,0),(0,0,zf),(0,HA,zf),(0,HA,0),FP,N3)
                    for u,v in zip(ee[::2],ee[1::2]): b.quad((u,y0,zf),(v,y0,zf),(v,y1,zf),(u,y1,zf),FP,N3)
                    for u,v in((ee[1],ee[2]),(ee[3],ee[4]),(ee[5],ee[6])): b.quad((u,y0,zf),(u,y0,.05),(u,y1,.05),(u,y1,zf),FP,N3W);b.quad((v,y0,.05),(v,y0,zf),(v,y1,zf),(v,y1,.05),FP,N3W);b.quad((u,y1,.05),(v,y1,.05),(v,y1,zf),(u,y1,zf),FP,N3W);b.quad((u,y0,zf),(v,y0,zf),(v,y0,.05),(u,y0,.05),FP,N3W)
                    for x in X: mandana(b,x,y0,w,y1-y0,.06)
                    b.quad((ee[5],y0,.06),(ee[6],y0,.06),(ee[6],y1,.06),(ee[5],y1,.06),FP,N3D);l or [b.quad((xs-.28,y,.08),(xs,y-.28,.08),(xs+.28,y,.08),(xs,y+.28,.08),13,N3W) for y in np.arange(1.5,13,1.05)];n3slots(b,.5,ee[-1]-.5,HA,z=zf+.012,group=8)
                elif L>20 and 50<m[0]<57 and -152<m[1]<-120: # its front: three tall arches
                    n3wall(b,0,L,0,H);n3top(b,L,H);xc=L/2;x0,x1=xc-7.8,xc+7.8;zp=1.2;n3slots(b,.5,L-.5,H,group=8)
                    for x,s in((x0,1),(x1,-1)): P=[(x,0,0),(x,0,zp),(x,12.6,zp),(x,12.6,0)];b.quad(*(P if s>0 else P[::-1]),FP,N3)
                    n3arches(b,x0,x1,0,11.2,[xc-4.6,xc,xc+4.6],3.1,.45,9.2,zp,.8);b.box(16.2,.26,.34,xc,11.0,zp,FP,N3W,bottom=True);n3rects(b,x0,x1,11.2,14.6,[xc+(i-2.5)*2.3 for i in range(6)],1.1,11.9,1.8,zp);b.quad((x0,14.6,zp),(x1,14.6,zp),(x1,14.6,0),(x0,14.6,0),FP,N3)
                    for x,s in((x0,1),(x1,-1)): P=[(x,12.6,0),(x,12.6,zp),(x,14.6,zp),(x,14.6,0)];b.quad(*(P if s>0 else P[::-1]),FP,N3)
                    [n3screen(b,x,y,1.2,1.7,.03) for x in(3.4,L-3.4) for y in(1.6,5.6,9.7,13.4)]
                else: n3facade(b,L,H,tw(pa),tw(pe))
        for ta,tb,sa,sb,t_,nm in TW:
            p=GU*(ta+sa*(s_/2-.45))+GV*(tb+sb*(s_/2-.45))-SO
            with b.at(p[0],0,p[1],20.7):
                a=s_/2;b.quad((-a,t_-.9,a),(a,t_-.9,a),(a,t_-.9,-a),(-a,t_-.9,-a),CONC,(.5,.47,.42))
                for k in range(4):
                    with b.at(0,0,0,90*k):
                        with b.at(0,0,a):
                            ys=[1.3,5.5,9.7,13.9];e=[0,4.0,8.2,12.4,t_]
                            for i,y in enumerate(ys):
                                def fill(x,y=y): b.quad((x-2.45,y,-.78),(x+2.45,y,-.78),(x+2.45,y+1.75,-.78),(x-2.45,y+1.75,-.78),GLASS,(.030,.042,.050));[b.box(.08,1.75,.06,x+u,y,-.76,13,N3W,top=False) for u in(-2.4,-1.2,0,1.2,2.4)];b.box(4.9,.09,.08,x,y,-.74,13,N3W);b.box(4.9,.07,.06,x,y+1.68,-.76,13,N3W,bottom=True)
                                if l: b.quad((-a,e[i],0),(a,e[i],0),(a,e[i+1],0),(-a,e[i+1],0),FG,N3);b.quad((-2.3,y,.06),(2.3,y,.06),(2.3,y+1.6,.06),(-2.3,y+1.6,.06),DARK,(.16,.085,.03))
                                else: n3rects(b,-a,a,e[i],e[i+1],[0],4.9,y,1.75,0,.78,fill,None,FG)
                            b.quad((-a,t_,0),(a,t_,0),(a,t_,-.3),(-a,t_,-.3),FP,N3);l or b.quad((a,t_,-.3),(-a,t_,-.3),(-a,t_-.9,-.3),(a,t_-.9,-.3),FP,N3)
                            if not l: [b.quad((x+q_-.09,t_-1.55,.012),(x+q_+.09,t_-1.55,.012),(x+q_+.09,t_-.55,.012),(x+q_-.09,t_-.55,.012),13,(.10,.05,.02)) for x in(-2.2,2.2) for q_ in(-.75,-.25,.25,.75)]
                            if nm and k==0 and not l: M=b.M@np.array([0,0,.06,1.]);N_=b.M[:3,:3]@np.array([0,0,1.]);[board(S.x+M[0],S.y+y,S.z+M[2],N_[0],N_[2],w,1.3,n) for n,y,w in(('ACADEMIC',19.65,6.0),('BLOCK 3',18.45,5.2))]
        with b.at(*(lambda p:(p[0],0,p[1]))(GU*96.6+GV*-133-SO),20.7): # the long rooflight and the stair heads
            b.box(3.2,1.1,84,0,H-1.0,0,CONC,(.55,.54,.50));l or [b.box(3.3,.10,.14,0,H+.1,z,STEEL,(.40,.40,.39)) for z in np.arange(-41,42,2.8)]
        for a_,b_,w,d_ in((80,-172,6,5),(80,-96,6,5)):
            p=GU*a_+GV*b_-SO
            with b.at(p[0],0,p[1],20.7): b.box(w,2.6,d_,0,H-1,0,FP,N3)
        lods.append(b)
    return S
def n3east(b,L,AR): # the Lecture Hall Complex from the football ground, x from the south end
    H=17.4;S0,S1=21.,28.6;P=9.95;D1=S1+4*P;E0,E1=D1+7.3,D1+7.3+17;q=lambda x0,x1,y0,y1,z=0,c=N3,m=22:n3wall(b,x0,x1,y0,y1,z,c,m);sky=(.40,.45,.50);lod=b.lod
    n3top(b,L,H);q(0,S1,0,H);q(S1,D1,8.0,H);q(D1,E0,0,H);q(E0,E1,8.0,H);n3slots(b,0,L,H,sky)
    for i in range(2): n3bay(b,(i+.5)*10.5-3.9,(i+.5)*10.5+3.9,0,H-1.2,.6,(9.6,13.0),low=(.55,7.3),pit=2.1)
    n3stairs(b,S0,S1,H+1.8);b.box(17,1.9,9,S1+2,H-.4,-7.5,FP,N3);n3stairs(b,D1,E0,H+1.8)
    for i in range(4): n3bay(b,S1+(i+.5)*P-3.65,S1+(i+.5)*P+3.65,8.4,H-1.2,.6,(9.2,13.0),k=2 if i==0 else 3,w=1.5,pit=2.12 if i else 3.0)
    # the dining hall: two floors open to the ground behind round columns and flat arches
    z1=AR-.35;zi=-9.;x0,x1=S1+P,D1;pk=(.44,.215,.155)
    n3rects(b,S1,x0,0,4.3,[S1+P/2-1.65,S1+P/2+1.65],3.1,.75,2.9,z1);n3rects(b,S1,x0,4.3,8.0,[S1+P/2-1.65,S1+P/2+1.65],3.1,5.0,2.1,z1)
    b.quad((x0,0,zi),(x0,0,z1),(x0,8,z1),(x0,8,zi),FP,pk);b.quad((x1,0,z1),(x1,0,zi),(x1,8,zi),(x1,8,z1),FP,pk);b.quad((S1,0,0),(S1,0,z1),(S1,8,z1),(S1,8,0),FP,N3)
    q(x0,x1,0,8,zi,(.20,.115,.085));b.quad((x0,.28,z1+.3),(x1,.28,z1+.3),(x1,.28,zi),(x0,.28,zi),MARBLE,(.40,.33,.27));b.quad((x0,7.85,zi),(x1,7.85,zi),(x1,7.85,z1),(x0,7.85,z1),FP,(.20,.165,.13));b.box(x1-x0,.28,.12,(x0+x1)/2,0,z1+.3,FP,(.42,.38,.33))
    b.box(x1-x0,1.15,8.4,(x0+x1)/2,3.05,-4.75,FP,pk,bottom=True);b.box(x1-x0,.06,.06,(x0+x1)/2,5.2,-.62,STEEL,(.06,.05,.045))
    for i in range(3):
        xa=x0+i*P;xc=xa+P/2
        if not lod: panel(b,P,8.0,P-1.05,6.05,1.15,.55,FP,N3,xc,0,z1,back=None,kind='round',n=12,inner=FP,icol=N3)
        else: q(xa,xa+P,6.9,8.0,z1);q(xa,xa+.6,0,6.9,z1);q(xa+P-.6,xa+P,0,6.9,z1)
    for i in range(1,5):
        x=S1+i*P;b.cyl(.50,5.4,x,.2,z1+.12,FP,N3,16 if not lod else 6,cap=False)
        if not lod: b.lathe([(.66,.0),(.66,.22),(.54,.34)],14,FP,N3W,x,z1+.12);b.lathe([(.52,5.4),(.60,5.5),(.60,5.62),(.80,5.85),(.80,6.0)],14,FP,N3W,x,z1+.12);b.box(1.15,1.3,.5,x,6.0,z1+.05,FP,N3);b.box(.55,.55,.06,x,6.4,z1+.32,FP,N3W)
    if not lod:
        for x in np.arange(x0+1.2,x1-.6,1.62): b.quad((x-.30,3.62,-.53),(x,3.36,-.53),(x+.30,3.62,-.53),(x,3.98,-.53),13,(.42,.075,.055));b.quad((x-.62,3.55,-.535),(x,3.42,-.535),(x+.62,3.55,-.535),(x,3.62,-.535),13,(.50,.16,.10))
        for i in range(6):
            x=x0+(i+.5)*(x1-x0)/6;b.cyl(.34,7.6,x,.28,-3.0,FP,(.60,.34,.26),10,cap=False);[(b.box(.55,1.0,.55,x+1.4,y,z,13,(1.,.80,.36),bottom=True)) for y,z in((6.3,-1.8),(1.95,-2.0),(6.3,-5.5))];b.bar((x+1.4,7.3,-1.8),(x+1.4,7.85,-1.8),.05,STEEL,(.1,.1,.1));n3screen(b,x,.6,2.6,2.1,zi+.05)
        C=[(.50,.035,.025),(.62,.15,.02),(.03,.085,.42),(.60,.40,.03)]
        for j,z in enumerate((1.2,-.2)): 
            for i,x in enumerate(np.arange(x0+5.5,x1-1,1.05)): b.box(.44,.46,.42,x,.28,z,13,C[(i//5+j)%4]);i%3==1 and b.box(1.9,.06,.7,x,1.0,z-.7,13,(.55,.50,.42))
        [b.box(.45,.42,.42,x,4.2,-1.4,13,(.58,.34,.03)) for x in np.arange(x0+6,x1-1,1.1)]
        [b.bar((x,4.2,-.62),(x,5.2,-.62),.05,STEEL,(.06,.05,.045)) for x in np.arange(x0+5.2,x1,1.3)]
        for u,v,c in((0,1.0,N3),(1.0,1.2,N3W)): two(b,(x0+5.2,.28+v-1.0,z1-1.0),(x0+.6,4.2+v-1.0,z1-1.0),(x0+.6,4.2+v,z1-1.0),(x0+5.2,.28+v,z1-1.0),FP,c) # the stair to the upper floor
    n3eave(b,S1-.3,D1+.2,8.05,0,AR+.45,1.0)
    # the way in: three round arches in a grooved block, tall screens above it
    zf=AR+1.4;W=E1-E0;xm=(E0+E1)/2;hb=8.3
    for i in range(3):
        x=xm+(i-1)*4.75
        if not lod: panel(b,4.75,hb,3.45,4.35,1.72,1.0,FG,N3,x,0,zf,back=None,kind='round',n=14,inner=FP,icol=N3)
        else: q(x-2.375,x+2.375,0,hb,zf,N3,FG);b.quad((x-1.6,.4,zf+.07),(x+1.6,.4,zf+.07),(x+1.6,5.6,zf+.07),(x-1.6,5.6,zf+.07),DARK,(.10,.06,.04))
    for u,v in((E0,xm-7.125),(xm+7.125,E1)): q(u,v,0,hb,zf,N3,FG)
    b.quad((E0,0,0),(E0,0,zf),(E0,hb,zf),(E0,hb,0),FG,N3);b.quad((E1,0,zf),(E1,0,0),(E1,hb,0),(E1,hb,zf),FG,N3);q(E0,E1,0,hb,-3.5,(.24,.13,.09));b.quad((E0,.45,zf),(E1,.45,zf),(E1,.45,-3.5),(E0,.45,-3.5),MARBLE,(.36,.29,.24));b.quad((E0,hb-1.2,-3.5),(E1,hb-1.2,-3.5),(E1,hb-1.2,zf-.9),(E0,hb-1.2,zf-.9),FP,(.36,.26,.19))
    for u,v in((E0-.1,xm-6.5),(xm-3.0,xm-1.75),(xm+1.75,xm+3.0),(xm+6.5,E1+.1)): b.box(v-u,.72,1.35,(u+v)/2,0,zf-.45,GLASS,N3G)
    if not lod:
        for i in range(3): n3screen(b,xm+(i-1)*4.75,.5,2.7,2.7,-3.4);b.box(3.6,.24,.5,xm+(i-1)*4.75,0,zf+.30,CONC,(.33,.29,.25));b.box(3.6,.42,.3,xm+(i-1)*4.75,0,zf+.05,CONC,(.33,.29,.25))
        b.box(E1-E0,.5,.2,xm,3.9,-1.2,FP,(.50,.25,.18),bottom=True)
        for x in(E0+.75,E1-.75): t=np.linspace(0,np.pi,7);b.quad((x-.42,.75,zf+.02),(x+.42,.75,zf+.02),(x+.42,2.5,zf+.02),(x-.42,2.5,zf+.02),FP,N3D);E_=np.c_[x+np.cos(t)*.42,2.5+np.sin(t)*.42,np.full(7,zf+.02)];b.tri(np.stack([np.repeat(np.array([[x,2.5,zf+.02]]),6,0),E_[:-1],E_[1:]],1),FP,N3D)
    n3eave(b,E0-.7,E1+.7,hb,0,zf+.75,1.15)
    if not lod: M=b.M@np.array([xm,6.95,zf+.07,1.]);N_=b.M[:3,:3]@np.array([0,0,1.]);N3B.append((M,N_))
    for x,s in((xm-5.4,1),(xm+5.4,-1)): PP=[(x,9.2,0),(x,9.2,.6),(x,H-1.2,.6),(x,H-1.2,0)];b.quad(*(PP if s>0 else PP[::-1]),FP,N3)
    n3arches(b,xm-5.4,xm+5.4,9.0,H-1.2,[xm-3.4,xm,xm+3.4],2.0,9.55,5.7,.6);b.box(11.2,.24,.84,xm,H-1.2,.36,FP,N3W,bottom=True);[n3screen(b,x,y,1.45,2.05,.03) for x in(E0+1.5,E1-1.5) for y in(9.5,13.0)]
    n3right(b,E1,L,AR,H,(8.1,8.1,8.1,None),1)
    b.quad((0,0,-2),(0,0,0),(0,H,0),(0,H,-2),FP,N3)
def n3right(b,x0,L,AR,H,ws,last): # arcade, small arched screens over its roof, square ones above
    q=lambda x0,x1,y0,y1,z=0,c=N3,m=22:n3wall(b,x0,x1,y0,y1,z,c,m);lod=b.lod;R=[w for w in ws if w];R+=[L-x0-sum(R)]*(ws[-1] is None);q(x0,L,0,4.7,0,N3D);q(x0,L,8.3,H);x=x0
    for w in R:
        k=3 if w>6.5 else 2;xc=x+w/2;p=2.3;n3arches(b,x,x+w,4.7,8.3,[xc+(i-(k-1)/2)*p for i in range(k)],1.55,4.95,2.3,0);n3bay(b,xc-w*.39,xc+w*.39,9.0,H-1.2,.6,(9.35,13.0),k=k,w=1.45,pit=2.05);x+=w
    n=int(round((L-x0)/2.72));w=(L-x0)/n;zf=AR-.35
    for i in range(n):
        x=x0+(i+.5)*w
        if lod: q(x-w/2,x-w*.38,0,2.9,zf);continue
        panel(b,w,3.6,w-.46,2.05,min(1.1,(w-.46)/2),.42,FP,N3,x,0,zf,back=None,kind='round',n=8,inner=FP,icol=N3);b.box(.56,.16,.56,x-w/2,1.98,zf-.21,FP,N3W,bottom=True);b.quad((x-.72,.5,.03),(x+.72,.5,.03),(x+.72,2.75,.03),(x-.72,2.75,.03),16 if 0 else 13,(.42,.42,.40) if i%3 else (.30,.32,.33));b.quad((x-.02,.5,.04),(x+.02,.5,.04),(x+.02,2.75,.04),(x-.02,2.75,.04),13,(.10,.10,.10))
    lod and q(x0,L,2.9,3.6,zf);b.box(L-x0,.45,AR,(x0+L)/2,0,AR/2-.1,GLASS,N3G);b.quad((x0,.46,AR-.1),(L,.46,AR-.1),(L,.46,0),(x0,.46,0),MARBLE,(.38,.32,.27))
    n3eave(b,x0-.2 if last else x0,L,3.75,0,AR+.45,.95);n3eave(b,x0,L,8.15,0,1.5,.75)
def n3west(b,L,AR): # the side to Academic Block 3, x from the north end: the arcade as far as the stair, then plain bays
    H=17.4;A=46.;n3top(b,L,H);n3slots(b,0,L,H,(.40,.45,.50));n3wall(b,A,L,0,H);n3right(b,0,A,AR,H,(9.2,)*5,0);n3stairs(b,A,A+7.5,H+1.8);m=L-A-7.5;k=int(round(m/10.4));w=m/k
    for i in range(k): x=A+7.5+(i+.5)*w;n3bay(b,x-w*.37,x+w*.37,0,H-1.2,.55,(9.6,13.0),low=(.55,7.3),pit=2.05)
def n3roof(b,xi,D,AR): # lattice painted on the roof, three rooflights, small white domes
    if not b.lod:
        for i in np.arange(-13.5,14,4.5):
            for s in(-1,1):
                for z0 in np.arange(-D+6,-22,27.): b.quad((i-.12,17.25,z0),(i+.12,17.25,z0),(i+.12+s*0,17.25,z0+26),(i-.12,17.25,z0+26),CONC,(.36,.27,.21)) if s>0 else None
        for z in np.arange(-D+6,-20,4.5): b.quad((-14,17.26,z+.12),(14,17.26,z+.12),(14,17.26,z-.12),(-14,17.26,z-.12),CONC,(.36,.27,.21))
    for z in(-33.,-52.,-88.): b.box(11,1.1,9,0,16.9,z,CONC,(.40,.29,.22));b.box(9.6,.25,7.6,0,17.75,z,CONC,(.56,.54,.50))
    for x,z in((-9,-30),(9,-33),(-9,-50),(9,-58),(-9,-76),(9,-78),(-9,-104),(9,-106)): b.box(2.6,.35,2.6,x,17.2,z,FP,N3W);b.lathe([(1.12,17.5),(1.12,17.8)],14,FP,N3W,x,z);dome(b,1.05,17.8,ONION,FP,N3W,x,z,16,.95,lotus=False,fin=False);b.lathe([(.07,19.2),(.12,19.35),(.02,19.8)],6,FP,N3W,x,z)
N3B=[]
