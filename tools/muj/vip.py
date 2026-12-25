# The ceremonial gate on Vinayak Marg. Run inside models.py. Laid out from bearings taken in the panoramas of April 2026: the gate stands square to the portico, not to the street; the reception wing comes forward on the left and looks across the lawn at the drive.
# Local frame: +x to the right seen from the street, +z towards the street, the middle of the gate at 0, 0
VX,VZ,VR=242.8,202.5,21.36;VO=(.62,.325,.058);VT=(.70,.385,.085);VD=(.34,.145,.026);VF=(.62,.37,.24);KERB=(.27,.060,.045);RAMP=(.45,.185,.145);SLAB=(.37,.325,.25);TIP=(.62,.40,.07)
FLAGS=[] # x, z, ground, height of the mast, heading of the cloth: the cloth itself moves (src/ncr/flag.js)
VTREES=[(-9.2,5.0,3.9),(8.9,4.2,3.7)]
def vip_all():
    c,s=np.cos(np.radians(VR)),np.sin(np.radians(VR));wd=lambda a,e:(VX+a*c+e*s,VZ-a*s+e*c);loc=lambda x,z:((x-VX)*c-(z-VZ)*s,(x-VX)*s+(z-VZ)*c)
    marg=shapely.union_all([shapely.LineString([loc(*p) for p in e[8]]).buffer(e[6]/2+.35) for e in E if e[7]=='Vinayak Marg' and shapely.LineString(e[8]).distance(shapely.Point(VX,VZ))<60])
    def tint(col,k): return tuple(np.array(col)*k)
    def niche(b,y,w,h,z,arched): # a carved niche: pale moulding, dark back, the shadow of its head
        a=arch(w,w/2,8,'round')+[0,h-w/2] if arched else np.array([(-w/2,h),(w/2,h)]);R=np.r_[[[-w/2,0]],a,[[w/2,0]]];q=R*[1+.24/w,1]+[0,0];q[:,1]=np.where(R[:,1]>0,R[:,1]+.11,-.11)
        def fan(R,z,col): m=np.array([0,h*.45,z]);P=np.c_[R[:,0],R[:,1],np.full(len(R),z)];b.tri(np.stack([np.repeat(m[None],len(P),0),np.roll(P,-1,0),P],1),PLASTER,col)
        with b.at(0,y,z): fan(q,.018,VF);fan(R,.030,VD);b.quad((-w/2+.09,0,.036),(w/2,0,.036),(w/2,h-(w/2 if arched else .10),.036),(-w/2+.09,h-(w/2 if arched else .10),.036),PLASTER,tint(VO,.72))
    def courses(b,w,y0,y1,z): # the joints of the coursed plaster
        for y in np.arange(y0,y1,.42): b.quad((-w/2,y,z+.008),(w/2,y,z+.008),(w/2,y+.028,z+.008),(-w/2,y+.028,z+.008),PLASTER,tint(VO,.60))
    def pier(b,x,z,y=0,w=1.38,h=4.42,cap=.50,wide=None,n=1): # plinth, shaft with niches, stepped cornice, little white dome
        d=w;w=wide or w
        def lay(o,h_,y_,col=VO,bot=False): b.box(w+o,h_,d+o,x,y_,z,PLASTER,col,bottom=bot)
        lay(.42,.22+max(0,y),0);lay(.34,1.22,y);lay(.18,.12,y+1.22,VT);lay(0,h-1.34,y+1.34)
        for o,h_,y_ in((.14,.13,h-1.02),(.12,.10,h-.62),(.26,.14,h-.52),(.40,.17,h-.17)): lay(o,h_,y+y_,VT if o>.13 else VO,True)
        if cap: lay(-.22,.10,y+h,WHT);chhatri(b,cap,.62,x,y+h+.10,z,8 if not b.lod else 6,PLASTER,(.72,.71,.68),PLASTER,(.74,.73,.70),prof=PERS)
        if b.lod: return
        for r in range(4):
            W_,D_=(w,d) if r%2==0 else (d,w)
            with b.at(x,y,z,90*r):
                courses(b,W_+.34,.34,1.2,D_/2+.17);courses(b,W_,1.55,h-1.05,D_/2)
                for q in ((0,) if W_<2 else (-W_*.24,W_*.24)):
                    with b.at(q): niche(b,1.62,.52,.98,D_/2,True);niche(b,2.78,.46,.52,D_/2,False)
    def rail(b,x0,x1,z=0,y=0,ry=None): # low wall with iron bars, a band with rings, gilt points
        m=(x0+x1)/2;L=x1-x0;b.box(L,.80+y,.36,m,0,z,PLASTER,VO);b.box(L,.09,.48,m,y+.80,z,PLASTER,VT,bottom=True)
        with b.at(0,y): bars(b,x0,x1,z,.89,2.95,.16);band(b,x0,x1,z,1.42);tips(b,x0,x1,z,2.95,.16)
    def band(b,x0,x1,z,y):
        for q in(y,y+.20): b.box(x1-x0,.035,.04,(x0+x1)/2,q,z,STEEL,BLK,bottom=True)
        if b.lod: return
        for x in np.arange(x0+.24,x1-.1,.48):
            a=np.arange(7)*np.pi/3
            for i in range(6):
                P=[(x+np.cos(a[i+k])*r,y+.118+np.sin(a[i+k])*r,z) for k,r in((0,.075),(0,.105),(1,.105),(1,.075))];two(b,*P,STEEL,BLK)
    def tips(b,x0,x1,z,y,g):
        if b.lod: return
        for x in np.arange(x0+g,x1,g): two(b,(x-.032,y+.05,z),(x,y-.02,z),(x+.032,y+.05,z),(x,y+.19,z),PLASTER,TIP)
    def archgate(b,x,y): # free standing stepped arch with its own iron leaves
        with b.at(x,y):
            for q in(1,-1):
                with b.at(0,0,0,0 if q>0 else 180): panel(b,2.62,3.72,1.72,2.46,.86,1.0 if q>0 else 0,PLASTER,VO,0,0,.5,back=None,kind='round',n=12,inner=PLASTER,icol=tint(VO,.86));b.lod or [b.quad((sx*1.085-.225,yy,.508),(sx*1.085+.225,yy,.508),(sx*1.085+.225,yy+.028,.508),(sx*1.085-.225,yy+.028,.508),PLASTER,tint(VO,.6)) for sx in(-1,1) for yy in np.arange(.4,3.0,.42)]
            for sx in(-1,1): b.quad(*[(sx*1.31,yy,zz) for yy,zz in(((0,.5),(0,-.5),(3.72,-.5),(3.72,.5)) if sx>0 else ((0,-.5),(0,.5),(3.72,.5),(3.72,-.5)))],PLASTER,VO);b.box(.36,2.74,1.24,sx*1.46,0,0,PLASTER,VO);b.box(.44,.10,1.34,sx*1.46,2.74,0,PLASTER,VT,bottom=True);b.box(.40,.14,1.12,sx*.99,2.40,0,PLASTER,VT,bottom=True)
            b.box(2.78,.12,1.14,0,3.68,0,PLASTER,VT,bottom=True);b.box(2.10,.30,1.0,0,3.80,0,PLASTER,VO);b.box(2.2,.08,1.1,0,4.08,0,PLASTER,VT,bottom=True)
            bars(b,-.86,.86,-.12,.06,2.5,.145);band(b,-.86,.86,-.12,1.30);b.box(.07,2.75,.07,0,.05,-.12,STEEL,BLK)
            if not b.lod: 
                for i in range(12): a0,a1=i*np.pi/12,(i+1)*np.pi/12;b.bar((np.cos(a0)*.84,2.46+np.sin(a0)*.84,-.12),(np.cos(a1)*.84,2.46+np.sin(a1)*.84,-.12),.05,STEEL,BLK)
                for x_ in np.arange(-.72,.73,.145): two(b,(x_-.016,2.4,-.12),(x_+.016,2.4,-.12),(x_+.016,2.46+np.sqrt(max(0,.70-x_*x_)),-.12),(x_-.016,2.46+np.sqrt(max(0,.70-x_*x_)),-.12),STEEL,BLK)
    def flat(b,g,h,gy,mat,col,edge=None,kerb=.0): # a slab over the ground: cut into small squares so that it follows the slope
        for p in shapely.get_parts(g):
            if p.geom_type!='Polygon' or p.area<.2: continue
            a0,a1,a2,a3=p.bounds;st=6.
            for i in range(int(np.floor(a0/st)),int(np.ceil(a2/st))):
                for j in range(int(np.floor(a1/st)),int(np.ceil(a3/st))):
                    for q in shapely.get_parts(p.intersection(shapely.box(i*st,j*st,(i+1)*st,(j+1)*st))):
                        if q.geom_type!='Polygon' or q.area<.02: continue
                        r=orient(np.array(q.exterior.coords),1);import mapbox_earcut as ec_;T=ec_.triangulate_float64(np.asarray(r,float),np.array([len(r)],np.uint32)).reshape(-1,3);P=np.array([(x,gy(x,z)+h,z) for x,z in r])[T];n_=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])[:,1];P[n_<0]=P[n_<0][:,::-1];b.tri(P,mat,col)
            if edge is not None:
                r=orient(np.array(p.exterior.coords),1);L=shapely.LineString(np.r_[r,r[:1]]);n=max(4,int(L.length/2.5));k=sorted(set([L.project(shapely.Point(q)) for q in r]+[i*L.length/n for i in range(n)]))+[L.length]
                for u,v in zip(k[:-1],k[1:]):
                    if v-u<.05: continue
                    a,e=np.array(L.interpolate(u).coords[0]),np.array(L.interpolate(v).coords[0]);m=(a+e)/2;d=e-a
                    with b.at(m[0],(gy(*a)+gy(*e))/2,m[1],float(np.degrees(np.arctan2(-d[1],d[0])))): b.box(v-u+.04,.12+h+kerb,.17,0,-.12,0,PLASTER,edge)
    def bare(b,x,y,z,h,seed): # small tree without leaves
        r=np.random.default_rng(seed);bk=(.29,.235,.18);f=h*.40;b.lathe([(.12,y-.2),(.085,y+.3),(.07,y+f)],7,PLASTER,bk,x,z)
        def grow_(p,d,l,t,k):
            e=p+d*l;b.bar(p,e,t,PLASTER,bk,4 if k<2 else 3)
            if k>=(4 if not b.lod else 2): return
            for i in range(3 if k<2 else 2): v=d+r.normal(0,.50,3)+[0,.10,0];v/=np.linalg.norm(v);grow_(e if i<2 else p+d*l*.6,v,l*r.uniform(.62,.86),max(.012,t*.62),k+1)
        for i in range(4): a=i*np.pi/2+r.uniform(-.3,.3);v=np.array([np.sin(a)*.75,.75,np.cos(a)*.75]);grow_(np.array([x,y+f-.05,z]),v/np.linalg.norm(v),h*.20,.07,0)
    def bush(b,x,y,z,s_,r): # loose shrub: leaves round a dome
        n=100 if not b.lod else 9;v=r.normal(size=(n,3));v[:,1]=abs(v[:,1]);v/=np.linalg.norm(v,axis=1)[:,None];p=[x,y,z]+v*[s_,s_*.9,s_]*r.uniform(.68,1.05,(n,1));e=r.normal(size=(n,3));e/=np.linalg.norm(e,axis=1)[:,None];g=np.cross(v,e);g/=np.linalg.norm(g,axis=1)[:,None];k=(.082 if not b.lod else .42)*r.uniform(.8,1.4,(n,1))*s_/.55
        T=np.concatenate([np.stack([p-e*k,p-g*k*.55,p+e*k],1),np.stack([p-e*k,p+e*k,p+g*k*.55],1)]);N=np.repeat(np.concatenate([v,v])[:,None],3,1);col=np.array([.120,.165,.022])*r.uniform(.55,1.6,(n,1));col=np.concatenate([col,col]);w_=np.sum(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])*np.concatenate([v,v]),1)<0;T[w_]=T[w_][:,::-1];b.tri(T,PLASTER,col,N);b.lathe([(s_*.66,y-.1),(s_*.64,y+s_*.28),(s_*.42,y+s_*.52),(.02,y+s_*.60)],8,PLASTER,(.035,.055,.012),x,z)
    def f(lods):
        S=Site('VIP Gate',VX,VZ,dem(VX,VZ),1500,190);gy=lambda a,e:dem(*wd(a,e))-S.y;P=shapely.Polygon;box=lambda x,z,w,d,h:S.solid(P([wd(x+u*w/2,z+v*d/2) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]),h)
        RX,RZ,RL,RD_=-13.5,4.35,7.3,6.4;T0=(-14.2,8.75);T1=(13.6,.35);W0=loc(234.9,229.2);W1=loc(239.1,231.8);W2=loc(257.4,191.9)
        lawn=P([(-13.0,1.7),(-5.0,1.7),(-4.6,9.2),(-13.0,8.5)]).buffer(-.35).buffer(.35);bed=P([(4.8,1.75),(12.3,1.75),(16.2,-1.4),(18.5,-5),(24,-5),(14,16),(5.6,9.3),(4.6,8.3)]).difference(marg.buffer(.9)).buffer(-.3).buffer(.3);bed=max(shapely.get_parts(bed),key=lambda g:g.area)
        full=P([(-15.2,9.6),W0,W1,(-3,40),(22,-6),(15,-1),(12.3,1.2),(-13.4,1.2),(-13.4,8.5)]).buffer(0).difference(marg);full=max(shapely.get_parts(full),key=lambda g:g.area)
        ramp=P([(-13.4,.1),(12.3,.1),(12.3,1.75),(4.7,1.75),(4.5,8.3),(5.5,10.6),(-4.4,9.7),(-4.8,1.7),(-13.4,1.7)]).difference(shapely.union_all([marg,lawn.buffer(.05),bed.buffer(.05)]));tac=shapely.LineString([(-13.2,9.2),(-4.4,10.1),(5.6,11.0)]).buffer(.36,cap_style=2).difference(shapely.union_all([marg,bed]));conc=full.difference(shapely.union_all([ramp,lawn,bed,tac]));inn=P([(-7,.1),(-7,-4.6),(7,-4.6),(7,.1)])
        FX,FZ=.7,-20.4
        for l in(0,1):
            b=B(l)
            with b.at(0,0,0,VR):
                flat(b,conc,.05,gy,CONC,SLAB);flat(b,ramp,.08,gy,PLASTER,RAMP);flat(b,inn,.08,gy,PLASTER,RAMP);flat(b,tac,.065,gy,CONC,(.33,.31,.27));flat(b,lawn,.17,gy,GRASS,(.150,.195,.055),KERB,.05);flat(b,bed,.15,gy,GRASS,(.13,.17,.050),KERB,.06)
                for sx in(-1,1): pier(b,sx*4.4,0);archgate(b,sx*8.75,0);rail(b,min(sx*5.05,sx*7.1),max(sx*5.05,sx*7.1));rail(b,min(sx*10.4,sx*(12.4)),max(sx*10.4,sx*12.4))
                pier(b,-13.3,-.35);pier(b,T0[0],T0[1],gy(*T0),1.75,4.5,.52,2.1);pier(b,T1[0],T1[1],0,2.1,4.75,.52,2.5)
                # the reception: two round arches before a deep porch, a floor three steps up
                with b.at(RX,0,RZ,90):
                    H=4.6;D=2.5
                    for sx,aw in((-1,2.72),(1,2.72)): 
                        x=sx*1.72;panel(b,3.44,3.55,aw,2.12,1.22,.48,PLASTER,VO,x,0,0,back=None,kind='round',n=14,inner=PLASTER,icol=tint(VO,.8));b.quad((x-1.72,3.55,0),(x+1.72,3.55,0),(x+1.72,H,0),(x-1.72,H,0),PLASTER,VO)
                        for q in(-1,1): b.box(.20,.15,.62,x+q*(aw/2+.05),2.03,-.22,PLASTER,WHT,bottom=True)
                    for sx in(-1,1): b.quad(*[(sx*(RL/2),yy,zz) for yy,zz in(((0,0),(0,-RD_),(H,-RD_),(H,0)) if sx>0 else ((0,-RD_),(0,0),(H,0),(H,-RD_)))],PLASTER,VO);b.box(.24,H,.02,sx*3.55,0,-.012,PLASTER,VO);b.quad(*[(sx*3.42,yy,zz) for yy,zz in(((0,-D),(0,-.4),(3.6,-.4),(3.6,-D)) if sx>0 else ((0,-.4),(0,-D),(3.6,-D),(3.6,-.4)))],PLASTER,tint(VO,.8))
                    b.quad((RL/2,0,-RD_),(-RL/2,0,-RD_),(-RL/2,H,-RD_),(RL/2,H,-RD_),PLASTER,VO);b.quad((-3.45,0,-D),(3.45,0,-D),(3.45,3.6,-D),(-3.45,3.6,-D),PLASTER,tint(VO,.92));b.quad((-3.45,3.58,-D),(3.45,3.58,-D),(3.45,3.58,-.3),(-3.45,3.58,-.3),PLASTER,(.36,.27,.15))
                    b.quad((-RL/2,H-.25,0),(RL/2,H-.25,0),(RL/2,H-.25,-RD_),(-RL/2,H-.25,-RD_),CONC,(.55,.52,.47));b.box(RL+.16,.10,.34,0,H-.02,-.1,PLASTER,VT,bottom=True);b.box(RL+.16,.10,.34,0,H-.02,-RD_+.1,PLASTER,VT,bottom=True);[b.box(.34,.10,RD_,sx*(RL/2-.1),H-.02,-RD_/2,PLASTER,VT,bottom=True) for sx in(-1,1)]
                    b.box(6.9,.46,D,0,0,-D/2-.02,PLASTER,(.27,.105,.08));[b.box(6.5,.46-.15*(i+1),.34,0,0,.17+.34*i,PLASTER,(.27,.105,.08)) for i in range(2)]
                    b.box(2.5,1.42,.06,-1.75,1.32,-D+.03,PLASTER,(.05,.05,.05),bottom=True);window(b,-2.36,1.38,1.16,1.30,False,(.06,.06,.06)) if 0 else None;b.quad((-2.92,1.40,-D+.075),(-.58,1.40,-D+.075),(-.58,2.66,-D+.075),(-2.92,2.66,-D+.075),GLASS,(.045,.06,.065));b.box(2.7,.07,.42,-1.75,1.22,-D+.2,PLASTER,(.60,.56,.48),bottom=True)
                    b.box(1.12,2.2,.06,.85,.46,-D+.03,PLASTER,(.36,.20,.08),bottom=True);b.box(.42,1.5,.02,.60,.85,-D+.07,GLASS,(.05,.07,.075));b.box(.42,1.5,.02,1.10,.85,-D+.07,GLASS,(.05,.07,.075));b.box(1.3,.92,.55,2.55,.46,-D+.4,PLASTER,(.06,.06,.065))
                    if not l:
                        for x in(-2.9,-2.3,-1.1,1.1,2.3,2.9): b.quad((x-.05,4.05,.012),(x+.05,4.05,.012),(x+.05,4.38,.012),(x-.05,4.38,.012),PLASTER,(.05,.025,.01))
                        stain(b,-RL/2,RL/2,H-.05,.8,.005,VO);b.box(.40,.05,.36,-2.4,.92,-1.5,PLASTER,(.35,.2,.09),bottom=True);[b.box(.04,.5,.04,-2.4+i,.46,-1.5+j,STEEL,(.2,.2,.2)) for i in(-.16,.16) for j in(-.14,.14)] # the guard's stool
                # what joins the street walls: a railing round the open forecourt, and a short one beyond the right tower
                for a,e in(((T0[0]-.2,T0[1]+1),W0),(W0,W1),((T1[0]+1.2,T1[1]-.4),W2)):
                    a,e=np.array(a),np.array(e);d=e-a;L=float(np.hypot(*d));m=(a+e)/2
                    with b.at(m[0],0,m[1],float(np.degrees(np.arctan2(-d[1],d[0])))): rail(b,-L/2,L/2,0,gy(*m))
                pier(b,*W0,gy(*W0),1.38,4.3,.46)
                # bollards with chains round the lawn
                Q=[(-12.4,8.0),(-8.7,8.35),(-5.2,8.7),(-5.25,5.4),(-5.4,2.2),(-9.0,2.1),(-12.5,2.1)]
                for i,(x,z) in enumerate(Q):
                    y=gy(x,z)+.15;b.cyl(.065,1.0,x,y,z,PLASTER,BLK,8);b.cyl(.075,.07,x,y+1.0,z,PLASTER,(.62,.48,.22),8)
                    if i<len(Q)-1 and not l:
                        q=Q[i+1];yq=gy(*q)+.15
                        for hh in(.88,.55):
                            C=[(x+(q[0]-x)*t,y+(yq-y)*t+hh-.30*(1-(2*t-1)**2),z+(q[1]-z)*t) for t in np.linspace(0,1,8)];[b.bar(u,v,.034,PLASTER,(.50,.38,.18),3) for u,v in zip(C[:-1],C[1:])]
                for i,(x,z,h) in enumerate(VTREES): bare(b,x,gy(x,z)+.15,z,h,11+i)
                r=np.random.default_rng(8);g=bed.buffer(-.45)
                e=g.exterior
                for u in np.arange(0,e.length,.74):
                    p=e.interpolate(u)
                    if p.y>1.6+.9 or p.x>12: bush(b,p.x+r.uniform(-.1,.1),gy(p.x,p.y)+.12,p.y+r.uniform(-.1,.1),r.uniform(.34,.52)*(1.35 if p.y>6.5 else 1),r)
                # green board on two posts, turned to the street that comes from the left
                with b.at(12.3,gy(12.3,2.6),2.9,28): [b.bar((sx*.62,-.3,0),(sx*.62,2.75,0),.075,STEEL,(.30,.31,.30),4) for sx in(-1,1)];b.box(1.5,1.55,.05,0,1.28,.05,PLASTER,(.015,.25,.145),bottom=True);l or [b.box(w_,.05,.01,-.1,y_,.08,PLASTER,(.42,.12,.05)) for w_,y_ in((1.0,2.5),(.8,2.2),(.8,1.95),(.8,1.7))]
                # the mast on its round bed behind the gate
                y=gy(FX,FZ);b.cyl(2.6,.42,FX,y-.08,FZ,PLASTER,(.30,.095,.070),28);b.cyl(2.72,.08,FX,y+.32,FZ,PLASTER,(.38,.15,.115),28);b.cyl(2.35,.05,FX,y+.40,FZ,PLASTER,(.10,.075,.045),28);b.cyl(.55,.5,FX,y+.38,FZ,PLASTER,(.66,.65,.62),14);b.cyl(.21,29.2,FX,y+.8,FZ,PLASTER,(.80,.80,.79),12,r1=.095,cap=False)
                t=y+30.0;b.lathe([(.10,t-.1),(.30,t+.02),(.44,t+.12),(.46,t+.20),(.36,t+.34),(.16,t+.46),(.10,t+.56),(.16,t+.66),(.12,t+.78),(.02,t+.95)],12,PLASTER,(.62,.40,.10),FX,FZ)
                for i in range(16): a=i*np.pi/8;bush(b,FX+np.cos(a)*1.7,y+.42,FZ+np.sin(a)*1.7,.42,r)
            lods.append(b)
        for sx in(-1,1): box(sx*4.4,0,1.8,1.8,4.5);box(sx*8.75,0,3.4,1.25,4);box(sx*6.2,0,1.9,.5,2.9);box(sx*11.4,0,2.0,.5,2.9)
        box(-13.3,-.35,1.8,1.8,4.5);box(*T0,2.5,2.2,4.6);box(*T1,2.9,2.5,4.8);box(RX-RD_/2,RZ,RD_,RL,4.6);box(FX,FZ,5.2,5.2,.6)
        for a,e in(((T0[0]-.2,T0[1]+1),W0),(W0,W1),((T1[0]+1.2,T1[1]-.4),W2)): S.solid(P([wd(*q) for q in shapely.LineString([a,e]).buffer(.25,cap_style=2).exterior.coords]),2.9)
        for x,z,h in VTREES: box(x,z,.3,.3,3)
        nx,nz=c,-s;p=wd(RX+.04,RZ-.05);board(p[0],S.y+3.78,p[1],nx,nz,3.7,.52,'RECEPTION')
        GLIST.append([round(float(v),2) for v in(S.x,S.z,S.y,VR,7.04)]+[2]);GATES.append((247.,211.3,22.));q=wd(FX,FZ);FLAGS.append([round(float(v),2) for v in(q[0],q[1],dem(*q),30.0,VR)]);return S
    return {'gate_vip':f}
