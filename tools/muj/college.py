# The Main Gate on Manipal University Road, the Old Mess and Academic Blocks 1 and 2. Run inside models.py after vip.py. Laid out from the satellite picture and panoramas of 2026 and photographs by visitors (2016 to 2026)
# Campus grid: a along U, b along V. JALI is the pierced white screen drawn by the shader, JALF the same standing free
from plants import bush
JALI,JALF=20,21;GU=np.array([.9354,-.3535]);GV=np.array([.3535,.9354]);JW=(.72,.71,.69);CO=(.385,.215,.054);COD=(.26,.125,.034);CREAM_=(.74,.62,.44);TILE_=(.30,.060,.048);TAN=(.50,.41,.33);TAND=(.20,.175,.155)
def jpanel(b,x,y,w,h,z=.03,arched=False,bars_=2): # white frame, screen, cross bars
    if arched:
        t=np.linspace(0,np.pi,(12 if not b.lod else 6)+1);r=w/2;y1=y+h-r;E_=np.c_[x+np.cos(t)*r,y1+np.sin(t)*r,np.full(len(t),z)];c=np.array((x,y1,z));b.tri(np.stack([np.repeat(c[None],len(t)-1,0),E_[:-1],E_[1:]],1),JALI,JW)
        if not b.lod: G=np.c_[x+np.cos(t)*(r+.09),y1+np.sin(t)*(r+.09),np.full(len(t),z-.012)];b.tri(np.stack([np.repeat(c[None]-[0,0,.012],len(t)-1,0),G[:-1],G[1:]],1),13,JW)
    else: y1=y+h
    if not b.lod: b.quad((x-w/2-.09,y-.09,z-.012),(x+w/2+.09,y-.09,z-.012),(x+w/2+.09,y1+(0 if arched else .09),z-.012),(x-w/2-.09,y1+(0 if arched else .09),z-.012),13,JW)
    b.quad((x-w/2,y,z),(x+w/2,y,z),(x+w/2,y1,z),(x-w/2,y1,z),JALI,JW)
    if not b.lod: [b.quad((x-w/2,q-.06,z+.01),(x+w/2,q-.06,z+.01),(x+w/2,q+.06,z+.01),(x-w/2,q+.06,z+.01),13,JW) for q in np.linspace(y,y1,bars_+1)[1:-1 if not arched else None]]
def slots(b,x,H,z=.012): # four slits through the parapet
    if not b.lod: [b.quad((x+q-.07,H-.95,z),(x+q+.07,H-.95,z),(x+q+.07,H-.35,z),(x+q-.07,H-.35,z),PLASTER,(.62,.60,.55) if 0 else (.10,.05,.02)) for q in(-.75,-.25,.25,.75)]
def glasswin(b,x,y,w,h): b.lod or b.quad((x-w/2-.10,y-.10,.02),(x+w/2+.10,y-.10,.02),(x+w/2+.10,y+h+.10,.02),(x-w/2-.10,y+h+.10,.02),PLASTER,COD);window(b,x,y,w,h,False,OCD,wcol=CO)
def facade2(b,l,H,rng): # Academic Block 2: tall arched screens, two floors of narrow ones above, in panels between flat piers under a cream moulding. All set back into the wall
    k=max(1,int(round(l/8.4)));w=l/k;f1,f2,f3=H*.485,H*.625,H*.70;DP=.32
    cell=lambda u,v,y0,y1,q,ww,y,h,fill,m=22:n3rects(b,u,v,y0,y1,[q],ww,y,h,0,DP,fill,CO)
    for i in range(k):
        x=(i+.5)*w;big=i%3==1;n=3 if w>6 else 2 if w>4 else 1;sp=w*.27;Q=[x+(j-(n-1)/2)*sp for j in range(n)];E_=[i*w]+[(p+q)/2 for p,q in zip(Q[:-1],Q[1:])]+[(i+1)*w]
        for j,q in enumerate(Q):
            u,v=E_[j],E_[j+1];B_=big and j==1 and n==3;aw=1.75 if B_ else 1.25;ah=H*.385 if B_ else H*.36
            if b.lod:
                b.quad((u,0,0),(v,0,0),(v,H,0),(u,H,0),FP,CO);jpanel(b,q,.35,aw,ah,arched=True);jpanel(b,q,f1+.35,1.15,H*.135);jpanel(b,q,f3,1.6 if B_ else 1.15,H*.155,arched=B_);continue
            e=min(q-u,v-q);[t1-t0>.01 and b.quad((t0,.35,0),(t1,.35,0),(t1,f1,0),(t0,f1,0),FP,CO) for t0,t1 in((u,q-e),(q+e,v))];b.quad((u,0,0),(v,0,0),(v,.35,0),(u,.35,0),FP,CO)
            panel(b,2*e,f1-.35,aw,ah-aw/2,aw/2,DP,FP,CO,q,.35,0,back=None,kind='round',n=8,inner=FP,icol=CO);b.quad((q-aw/2,.35,0),(q+aw/2,.35,0),(q+aw/2,.35,-DP),(q-aw/2,.35,-DP),FP,CO);jpanel(b,q,.35,aw,ah,-DP,True,3)
            y=f1+.35;g=(i*7+j*3)%11==5;h=H*.125 if g else H*.135;cell(u,v,f1,f3-.35,q,1.15,y,h,(lambda x_:window(b,x_,y,1.15,h,False,OCD)) if 0 else (lambda x_:_back(b,x_,y,1.15,h,DP)) if g else (lambda x_:jpanel(b,x_,y,1.15,h,-DP)))
            if B_: aw=1.6;h=H*.155;b.quad((u,f3-.35,0),(v,f3-.35,0),(v,f3,0),(u,f3,0),FP,CO);panel(b,v-u,H-f3,aw,h-aw/2,aw/2,DP,FP,CO,(u+v)/2,f3,0,back=None,kind='round',n=8,inner=FP,icol=CO);jpanel(b,q,f3,aw,h,-DP,True)
            else: cell(u,v,f3-.35,H,q,1.15,f3,H*.155,lambda x_:jpanel(b,x_,f3,1.15,H*.155,-DP))
        slots(b,x,H)
        if w>5: b.box(1.35,H-.4,.30,i*w if i else .62,0,.05,FP,CO,bottom=False);b.box(w-1.3,.22,.42,x+(.0),H*.90,.16,FP,CREAM_,bottom=True)
        b.lod or stain(b,i*w+.7,(i+1)*w-.7,H*.90,.7,.0,CO)
    b.box(l+.1,.18,.44,l/2,f1-.12,.14,FP,CREAM_,bottom=True);b.box(l+.3,.10,.36,l/2,H-.04,-.08,FP,CREAM_,bottom=True)
def _back(b,x,y,w,h,d): # glass set back in its opening
    with b.at(0,0,-d): window(b,x,y,w,h,False,OCD,wcol=None)
def facade1(b,l,H,rng): # Academic Block 1: screens two storeys tall under a tiled pent roof, one row of wide windows above. All set back into the wall
    k=max(1,int(round(l/3.3)));w=l/k;ah=H*.47;ye=H*.555;DP=.36
    if b.lod or w<=2.4:
        b.quad((0,0,0),(l,0,0),(l,H,0),(0,H,0),FP,CO)
        if w>2.4: [(jpanel(b,(i+.5)*w,.35,min(1.95,w*.6),ah,arched=True),window(b,(i+.5)*w,H*.685,min(2.3,w*.7),1.2,False,OCD)) for i in range(k)]
    else:
        X=[(i+.5)*w for i in range(k)];aw=min(1.95,w*.6);n3arches(b,0,l,0,ye+.4,X,aw,.35,ah,0,DP,CO,False);[jpanel(b,x,.35,aw,ah,-DP,True,3) for x in X];n3rects(b,0,l,ye+.4,H,X,min(2.3,w*.7),H*.685,1.25,0,.30,lambda x:_back(b,x,H*.685,min(2.3,w*.7),1.25,.30),CO)
        [b.box(min(2.3,w*.7)+.3,.07,.12,x,H*.685-.07,.04,FP,COD) for x in X]
    [i%2 or slots(b,(i+.5)*w+w*.5 if k>1 else l/2,H) for i in range(k)]
    if l>3:
        y=H*.555;o=1.55;b.quad((-.0,y,o),(l,y,o),(l,y+.95,0),(0,y+.95,0),PLASTER,TILE_);b.quad((0,y-.24,o),(l,y-.24,o),(l,y,o),(0,y,o),13,JW);b.quad((0,y-.24,0),(l,y-.24,0),(l,y-.24,o),(0,y-.24,o),FP,CREAM_)
        if not b.lod: [b.bar((x,y+.03,o),(x,y+.98,0),.085,PLASTER,tuple(np.array(TILE_)*1.18),3) for x in np.linspace(.15,l-.15,max(2,int(l/1.1)))]
    b.box(l+.3,.10,.36,l/2,H-.04,-.08,FP,CO,bottom=True);b.lod or stain(b,0,l,H-1.05,.7,.0,CO)
def gallery(b,l,H): # the courts: open passages, arches below and in the middle, straight openings under the roof
    k=max(1,int(round(l/4.2)));w=l/k;fh=(H-1.2)/3
    for i in range(k):
        x=(i+.5)*w
        for f in range(3):
            y=f*fh
            if b.lod or w<2.6: b.quad((x-w/2,y,0),(x+w/2,y,0),(x+w/2,y+fh,0),(x-w/2,y+fh,0),FP,CO);b.quad((x-w*.37,y+(1.0 if f else .05),.08),(x+w*.37,y+(1.0 if f else .05),.08),(x+w*.37,y+fh-.7,.08),(x-w*.37,y+fh-.7,.08),DARK,(.05,.03,.02));continue
            if f<2: panel(b,w,fh,w*.76,fh*.52,fh*.30,1.4,FP,CO,x,y,0,back=DARK,kind='round',n=6,inner=FP,icol=COD)
            else: panel(b,w,fh,w*.80,fh*.70,.02,1.4,FP,CO,x,y,0,back=DARK,kind='round',n=4,inner=FP,icol=COD)
            if f: b.box(w*.80,.95,.16,x,y,-.12,FP,CO);b.box(w*.80,.10,.26,x,y+.95,-.12,PLASTER,CREAM_,bottom=True)
        slots(b,x,H)
    b.quad((0,3*fh,0),(l,3*fh,0),(l,H,0),(0,H,0),FP,CO)
def block(name,o,holes,H,fac,towers): # towers: a, b, size along a and b, height above the roof, name on sides (degrees from U), windows
    def f(lods):
        R=clean(ring(o));I=[clean(ring(i),.6) for i in holes];c=shapely.Polygon(R).centroid;S=Site(name,c.x,c.y,base(R),2600,185);g=shapely.Polygon(R,I);S.solid(g,H);rng=np.random.default_rng(3)
        for l in(0,1):
            b=B(l);r=S.loc(R);h=[S.loc(i) for i in I];b.prism(r,H-1.05,H-1.0,CONC,(.56,.53,.48),holes=h,wall=False)
            for sg,Q in [(1,r)]+[(-1,q) for q in h]:
                for L in walls(b,Q,sg): b.quad((L,H,-.3),(0,H,-.3),(0,H-1.05,-.3),(L,H-1.05,-.3),FP,CO) if not l else None;b.quad((0,H,0),(L,H,0),(L,H,-.3),(0,H,-.3),PLASTER,CREAM_);(fac(b,L,H,rng) if sg>0 else gallery(b,L,H))
            solar(b,af.translate(g,-S.x,-S.z),H-1.0,20.7)
            for a,e,sa,se,ht,nm,rows in towers:
                p=S.loc(GU*a+GV*e)
                with b.at(p[0],0,p[1],20.7):
                    T=H+ht;sa<15 and b.box(sa,T,se,0,0,0,FP,CO,top=False);b.quad((-sa/2,T-.9,se/2),(sa/2,T-.9,se/2),(sa/2,T-.9,-se/2),(-sa/2,T-.9,-se/2),CONC,(.5,.47,.42))
                    for q in range(4):
                        s_,d_=(sa,se) if q%2==0 else (se,sa)
                        with b.at(0,0,0,90*q):
                            if s_>15:
                                with b.at(-s_/2,0,d_/2): fac(b,s_,H,rng);b.quad((0,H,0),(s_,H,0),(s_,T,0),(0,T,0),FP,CO)
                            zf=d_/2;b.box(s_+.16,.10,.36,0,T-.04,zf-.12,PLASTER,CREAM_,bottom=True)
                            if not b.lod: b.quad((s_/2,T,zf-.3),(-s_/2,T,zf-.3),(-s_/2,T-.9,zf-.3),(s_/2,T-.9,zf-.3),FP,CO)
                            with b.at(0,0,zf):
                                for x in ((-s_*.25,s_*.25) if s_>5 else (0,)): slots(b,x,T)
                                for y in rows:
                                    b.lod or b.box(min(5.0,s_*.62)+.3,1.25,.06,0,y*H-.1,-.015,FP,COD);[window(b,x,y*H,1.05 if s_>5 else .9,1.0,False,OCD,wcol=None) for x in (np.linspace(-1,1,4)*min(2.0,s_*.24) if s_>5 else (0,))]
            lods.append(b)
        for a,e,sa,se,ht,nm,rows in towers:
            q=GU*a+GV*e;S.solid(shapely.Polygon([q+GU*u*sa/2+GV*v*se/2 for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]),H+ht)
            for k in nm: d=GU*np.cos(np.radians(k))+GV*np.sin(np.radians(k));s_=(sa if k%180 else se);w=q+d*((se if k%180 else sa)/2+.08);board(w[0],S.y+H+ht-2.6,w[1],d[0],d[1],min(s_*.86,7.),1.4,name)
        return S
    return f
def pavil(b,x,z,y,s,h=2.55,r=None): # square kiosk on the terrace: four ochre posts, a deep white eave, a ribbed white dome
    a=s/2;e=a+.75;[b.box(.30,h,.30,x+u*a,y,z+v*a,PLASTER,CO) for u in(-1,1) for v in(-1,1)]
    if not b.lod: [b.box(.44,.16,.44,x+u*a,y+h-.5,z+v*a,PLASTER,CO,bottom=True) for u in(-1,1) for v in(-1,1)]
    for w,h_,y_ in((2*a+.36,.30,h-.26),(2*e,.14,h),(2*a+.9,.16,h+.36),(2*a+.35,.22,h+.50)): b.box(w,h_,w,x,y+y_,z,PLASTER,WHT,bottom=True)
    b.box(2*e,.24,2*e,x,y+h+.14,z,PLASTER,WHT,taper=.5);dome(b,a*.98,y+h+.72,ONION,PLASTER,(.76,.75,.72),x,z,24,.95,lotus=False,fin=False);t=y+h+.72+a*.98*1.35;b.lathe([(.10,t-.1),(.17,t+.08),(.06,t+.2),(.12,t+.32),(.02,t+.75)],8,PLASTER,WHT,x,z)
def jrail(b,p,q,h=1.0,mat=JALF): # pierced balustrade from p to q (x, y, z), stone posts with a ball on top
    p,q=np.array(p,float),np.array(q,float);L=float(np.hypot(q[0]-p[0],q[2]-p[2]));n=max(1,int(round(L/2.7)));up=np.array([0,1.,0])
    for i in range(n+1):
        c=p+(q-p)*i/n;b.lod and i%2 or b.box(.24,h+.16,.24,*c,PLASTER,JW);b.lod or b.lathe([(.06,c[1]+h+.16),(.10,c[1]+h+.22),(.155,c[1]+h+.36),(.13,c[1]+h+.47),(.05,c[1]+h+.55),(.01,c[1]+h+.62)],8,PLASTER,JW,c[0],c[2])
        if i<n:
            e=p+(q-p)*(i+1)/n;two(b,c+up*.14,e+up*.14,e+up*(h-.10),c+up*(h-.10),mat if not b.lod else 13,JW);d=(e-c)/np.linalg.norm(e-c)
            for y in(.08,h-.02): b.bar(c+up*y,e+up*y,.16,PLASTER,JW,4)
BEDS_=(141.2,151.,160.8)
def oldmess(lods):
    A0,A1,B0,B1=130.8,179.2,-41.,62.;AC,BC=(A0+A1)/2,(B0+B1)/2;o=GU*AC+GV*BC;R=clean(ring('1162173991'));S=Site('Old Mess',o[0],o[1],base(R));T=8.2;F0=.32;hx,hz=(A1-A0)/2,(B1-B0)/2;SA,SB,SE=129.6-AC,174.-AC,81.5-BC
    W_=lambda a,e,w,d:shapely.Polygon([o+GU*(a+u*w/2)+GV*(e+v*d/2) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]);S.solid(W_(0,0,2*hx,2*hz),T+1);S.solid(W_((SA+SB)/2,(hz+SE)/2,SB-SA,SE-hz),2);[S.solid(shapely.Point(*(GU*a+GV*120.7)).buffer(3.05,3),.5) for a in BEDS_];LG=(.36,.33,.29)
    for l in(0,1):
        b=B(l)
        with b.at(0,0,0,20.7): # +x is a, +z is b: the steps run down towards +z
            top=lambda x0,x1,z0,z1,y,c,m=CONC:b.quad((x0,y,z1),(x1,y,z1),(x1,y,z0),(x0,y,z0),m,c)
            top(-hx,hx,-hz,hz,T,TAN);b.quad((-hx,F0,hz),(hx,F0,hz),(hx,F0,-hz),(-hx,F0,-hz),MARBLE,(.42,.33,.26));b.quad((-hx+.4,T-.9,-hz+.4),(hx-.4,T-.9,-hz+.4),(hx-.4,T-.9,hz-.4),(-hx+.4,T-.9,hz-.4),PLASTER,(.62,.60,.55))
            for sg in(-1,1): # the long open sides: ochre columns with a white band, shallow arches, the hall behind
                n=18;w=2*hz/n
                with b.at(sg*hx,0,0,90*sg):
                    b.box(2*hz,F0,.9,0,0,.25,PLASTER,(.33,.13,.09));b.box(2*hz,F0*.5,1.4,0,0,.6,PLASTER,(.33,.13,.09))
                    for i in range(n):
                        x=-hz+(i+.5)*w
                        if not l: panel(b,w,T-.35,w-.95,5.15,1.75,.95,PLASTER,CO,x,0,0,back=None,kind='round',n=12,inner=PLASTER,icol=CO);b.quad((x+w/2,4.9,-.95),(x-w/2,4.9,-.95),(x-w/2,T-.35,-.95),(x+w/2,T-.35,-.95),PLASTER,CO) if 0 else None
                        else: b.quad((x-w/2,0,0),(x+w/2,0,0),(x+w/2,T-.35,0),(x-w/2,T-.35,0),PLASTER,CO);b.quad((x-w*.41,F0,.06),(x+w*.41,F0,.06),(x+w*.41,6.4,.06),(x-w*.41,6.4,.06),DARK,(.10,.085,.065))
                    if not l:
                        for i in range(n+1):
                            x=-hz+i*w;b.lathe([(.62,0),(.62,.62),(.50,.70),(.47,.8),(.47,4.62)],14,PLASTER,CO,x,-.40);b.lathe([(.55,4.62),(.58,4.70),(.58,5.0),(.66,5.1),(.66,5.22)],14,PLASTER,WHT,x,-.40)
                        for i in range(n): # tables and the green chairs near the edge, now and then
                            if i%2 or i in(8,): continue
                            x=-hz+(i+.5)*w;b.box(2.6,.06,.8,x,F0+.72,-4.2,PLASTER,(.52,.48,.40),bottom=True);[b.box(.05,.72,.05,x+u,F0,-4.2,STEEL,(.4,.4,.4)) for u in(-1.1,1.1)]
                            for u in(-.9,0,.9):
                                for v in(-1,1): b.box(.44,.05,.42,x+u,F0+.44,-4.2+v*.72,PLASTER,(.03,.36,.27),bottom=True);b.box(.44,.42,.05,x+u,F0+.48,-4.2+v*.94,PLASTER,(.03,.36,.27));b.box(.30,.44,.04,x+u,F0,-4.2+v*.74,STEEL,(.42,.42,.42),top=False)
                    b.box(2*hz+.5,.55,1.1,0,T-.38,.12,PLASTER,(.60,.55,.46),bottom=True);b.box(2*hz+.7,.12,1.3,0,T+.14,.20,PLASTER,CO,bottom=True)
            for sg in(-1,1): # ends of the hall: walls, the one behind the steps is hidden by them
                with b.at(0,0,sg*hz,0 if sg>0 else 180):
                    b.quad((-hx,0,0),(hx,0,0),(hx,T,0),(-hx,T,0),PLASTER,CO)
                    if sg<0: b.box(2*hx+.5,.5,.7,0,T-.35,.1,PLASTER,(.60,.55,.46),bottom=True);[jpanel(b,x,.6,1.9,5.6,arched=True,bars_=3) for x in np.arange(-hx+4,hx-3,4.6)]
            if not l: # the hall: cream columns with wide round heads, the upper floor set back behind a glass rail, inner walls
                b.quad((-hx+.5,F0+.01,-hz+.3),(-hx+.5,T-.9,-hz+.3),(hx-.5,T-.9,-hz+.3),(hx-.5,F0+.01,-hz+.3),PLASTER,(.60,.52,.36));b.quad((-hx+.5,F0+.01,hz-.3),(hx-.5,F0+.01,hz-.3),(hx-.5,T-.9,hz-.3),(-hx+.5,T-.9,hz-.3),PLASTER,(.60,.52,.36))
                for x in(-hx+7.5,-hx+15.5,hx-15.5,hx-7.5):
                    for z in np.arange(-hz+7.5,hz-6,8.8): b.cyl(.42,T-F0-.9,x,F0,z,PLASTER,(.66,.58,.38),12,cap=False);b.lathe([(.44,T-1.55),(1.5,T-1.45),(1.5,T-1.0)],16,PLASTER,(.70,.68,.62),x,z)
                b.box(2*hx-21,.35,2*hz-24,0,4.15,0,PLASTER,(.64,.62,.57),bottom=True)
                for sg in(-1,1): balustrade(b,-hz+12,hz-12,4.5,sg*(hx-10.6),1.0,'z')
            # the terrace: slabs in a grid of dark lines, a platform across the middle
            YP=T+.45;p0,p1=12.4-BC,37.4-BC;b.box(2*hx-3.2,.45,p1-p0,0,T,(p0+p1)/2,PLASTER,CO,top=False);top(-hx+1.6,hx-1.6,p0,p1,YP,TAN)
            def line(x0,z0,x1,z1,y,w=.34): d=np.array([x1-x0,z1-z0]);m=float(np.hypot(*d));d/=m;e=np.array([-d[1],d[0]])*w/2;P=[(x0-e[0],y,z0-e[1]),(x0+e[0],y,z0+e[1]),(x1+e[0],y,z1+e[1]),(x1-e[0],y,z1-e[1])];b.quad(*P,CONC,TAND)
            for z0,z1,y in((-hz+1.6,p0,T+.012),(p0+.1,p1-.1,YP+.012),(p1,hz-.3,T+.012)):
                for x in(-hx+4.2,-hx+11.3,hx-11.3,hx-4.2): line(x,z0,x,z1,y)
                m=max(1,int(round((z1-z0)/8.4)));[line(-hx+1.7,z0+(z1-z0)*q/m,hx-1.7,z0+(z1-z0)*q/m,y) for q in range(1,m)]
            if not l:
                for z0,z1 in((-hz+3,p0-2),(p1+1.4,hz-2)): c_=(z0+z1)/2;r_=min(12.6,(z1-z0)/2);line(-r_,c_-r_,r_,c_+r_,T+.02,.26);line(r_,c_-r_,-r_,c_+r_,T+.02,.26)
            for z,sg in((p0,-1),(p1,1)):
                for x in(-9.5,9.5): [b.box(5.2,.45*(1-(k+1)/4),.36,x,T,z+sg*(.18+.36*k),PLASTER,(.31,.085,.075)) for k in range(3)]
            for x in(135.6-AC,171.3-AC): [pavil(b,x,z-BC,YP,2.0) for z in(13.6,36.2)]
            cx,cz=153.9-AC,23.2-BC;b.box(12.8,.30,11.0,cx,YP,cz,PLASTER,CO);H_=3.5 # the pavilion in the middle
            for x in np.linspace(-5.6,5.6,4):
                for z in(-4.7,0,4.7): (abs(x)>5 or z) and b.box(.42,H_,.42,cx+x,YP+.3,cz+z,PLASTER,CO)
            for q,(s_,d_) in enumerate(((11.6,4.7),(9.8,5.6),(11.6,4.7),(9.8,5.6))):
                with b.at(cx,YP+.3,cz,90*q): n=3 if q%2==0 else 2;w=(11.2 if q%2==0 else 9.4)/n;[panel(b,w,H_,w-.42,2.2,.8,.30,PLASTER,CO,(i-(n-1)/2)*w,0,d_+.2,back=None,kind='mughal',n=8) for i in range(n)]
            y=YP+.3+H_;b.box(14.4,.22,12.6,cx,y,cz,PLASTER,WHT,bottom=True);b.box(14.2,.75,12.4,cx,y+.22,cz,PLASTER,WHT,taper=1.6);b.box(10.4,.35,8.6,cx,y+.97,cz,PLASTER,WHT)
            for u in(-3.9,3.9):
                for v in(-3.,3.): dome(b,1.05,y+1.45,ONION,PLASTER,(.76,.75,.72),cx+u,cz+v,16,.95,lotus=False,fin=False);b.lathe([(1.12,y+1.3),(1.12,y+1.46)],12,PLASTER,WHT,cx+u,cz+v);b.lathe([(.07,y+2.8),(.12,y+2.95),(.03,y+3.1),(.01,y+3.5)],6,PLASTER,WHT,cx+u,cz+v)
            for a_ in(135.7,170.1): x,z=a_-AC,57.1-BC;b.box(3.2,.45,3.2,x,T,z,PLASTER,(.55,.47,.38));b.box(2.0,.5,2.0,x,T+.45,z,PLASTER,(.60,.55,.47))
            e=.35;y=T+.02
            for p,q in(((-hx+e,y,-hz+e),(-hx+e,y,hz-e)),((hx-e,y,-hz+e),(hx-e,y,hz-e)),((-hx+e,y,-hz+e),(hx-e,y,-hz+e))): jrail(b,p,q)
            # the big steps in three flights
            n=54 if not l else 14;run=SE-hz;mx,ww=(SA+SB)/2,SB-SA
            for i in range(n):
                y1=T*(1-i/n);y0=T*(1-(i+1)/n);z0=hz+run*i/n;z1=hz+run*(i+1)/n;b.quad((SA,y0,z0),(SB,y0,z0),(SB,y1,z0),(SA,y1,z0),PLASTER,(.215,.15,.11));l or b.quad((SA,y1-.052,z0+.012),(SB,y1-.052,z0+.012),(SB,y1+.003,z0+.012),(SA,y1+.003,z0+.012),PLASTER,(.66,.55,.45));b.quad((SA,y0,z1),(SB,y0,z1),(SB,y0,z0),(SA,y0,z0),CONC,(.50,.40,.325))
            for x,sg in((SA,-1),(SB,1)): b.tri([[(x,0,hz),(x,0,SE),(x,T,hz)] if sg<0 else [(x,0,SE),(x,0,hz),(x,T,hz)]],PLASTER,CO)
            for x in(SA+.16,143.1-AC,161.4-AC,SB-.16):
                jrail(b,(x,T,hz),(x,.12,SE-.25));m=8 if not l else 3
                b.box(.42,1.5,.42,x,0,SE-.1,PLASTER,JW);b.lathe([(.10,1.5),(.17,1.6),(.27,1.84),(.22,2.0),(.05,2.12)],10,PLASTER,JW,x,SE-.1)
                if x in(SA+.16,SB-.16): b.bar((x,T+.02,hz),(x,.02,SE),.40,PLASTER,CO)
            x0,x1=143.1-AC,161.4-AC;xc=(x0+x1)/2;b.box(13.4,.62,2.4,xc,0,SE+.5,PLASTER,(.42,.36,.30));b.box(13.0,.05,2.0,xc,.60,SE+.5,PLASTER,(.05,.035,.02))
            if not l: r_=np.random.default_rng(6);[bush(b,xc+u,.62,SE+.5+v,.52,r_) for u in np.arange(-6,6.1,1.0) for v in(-.45,.45)]
            # in front of the lawn: palms along a tiled strip and the three round beds of the oval court (satellite picture of 2026)
            gy=lambda a,e:dem(*(GU*a+GV*e))-S.y;r_=np.random.default_rng(11)
            for i,a in enumerate((128.,132.6,137.,141.4,159.,163.6,168.1,172.6,177.)): put(b,a-AC,gy(a,108.),108.-BC,r_.uniform(0,360),4,1,1,3.4+.5*(i*3%4),3)
            for a in BEDS_:
                x,z=a-AC,120.7-BC;y=gy(a,120.7);b.lathe([(3.05,y-.1),(3.05,y+.46),(2.98,y+.50),(2.72,y+.50),(2.68,y+.44),(2.68,y+.30)],36,PLASTER,(.55,.42,.31) if a!=BEDS_[1] else (.42,.39,.35),x,z,smooth=False);b.disc(2.7,x,y+.33,z,CONC,(.150,.085,.045),24);put(b,x,y+.3,z,r_.uniform(0,360),3,1,1,2.7,3)
                if not l: [bush(b,x+q*np.cos(t),y+.32,z+q*np.sin(t),r_.uniform(.30,.44),r_) for q,n_ in((2.1,10),(1.2,5)) for t in np.arange(n_)*2*np.pi/n_+r_.uniform(0,1)]
        lods.append(b)
    return S
# ---- the Main Gate: two rows of piers, the front one by the footpath and the other seven metres behind it across both carriageways. Local x runs along the wall to the right seen from the street, z towards the street, the arch with the name at 0, 0
MGA,MGB=-13.8,123.3;MGO=GU*MGA+GV*MGB;MGR=-69.3;YEL=(.74,.56,.09)
def maingate(lods):
    pier,rail,flat,archgate,tint=(VIPK[k] for k in('pier','rail','flat','archgate','tint'));S=Site('Main Gate',MGO[0],MGO[1],dem(*MGO),1500,240);c,s=np.cos(np.radians(MGR)),np.sin(np.radians(MGR));wd=lambda a,e:(S.x+a*c+e*s,S.z-a*s+e*c);gy=lambda a,e:dem(*wd(a,e))-S.y;P=shapely.Polygon
    box=lambda x,z,w,d,h:S.solid(P([wd(x+u*w/2,z+v*d/2) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]),h);r=np.random.default_rng(12)
    PIERS=[(-21.4,7),(-12.8,7),(-12.8,0),(-4.2,0),(4.2,0),(13,0),(13,7),(21.6,7)];RX,RZ,RL,RD_=-22.2,12.9,10.4,8.6;H=5.1
    for l in(0,1):
        b=B(l)
        with b.at(0,0,0,MGR):
            for x,z in PIERS: pier(b,x,z,gy(x,z),1.42,4.35,.50)
            with b.at(0,gy(0,0),0): archgate(b,0,0)
            b.box(2.9,1.05,.22,0,gy(0,0)+4.18,.1,13,(.80,.80,.78),bottom=True)
            for x0,x1 in((-3.4,-1.65),(1.65,3.4)): rail(b,x0,x1,0,gy(0,0))
            for x in(-12.8,13):
                with b.at(x,0,3.5,90): rail(b,-2.75,2.75,0,gy(x,3.5))
            with b.at(-22.9,0,7): rail(b,-.6,.6,0,gy(-22.9,7))
            # the yellow roof over the way in on foot
            y=gy(-17,3.5);x0,x1,z0,z1=-20.6,-13.7,-.4,7.7
            for x in(x0+.1,x1-.1):
                for z in(z0+.1,(z0+z1)/2,z1-.1): b.box(.10,3.0,.10,x,y,z,STEEL,(.30,.30,.30))
            b.quad((x0,y+3.0,z1),(x1,y+3.0,z1),(x1,y+3.35,(z0+z1)/2),(x0,y+3.35,(z0+z1)/2),13,YEL);b.quad((x0,y+3.35,(z0+z1)/2),(x1,y+3.35,(z0+z1)/2),(x1,y+3.0,z0),(x0,y+3.0,z0),13,YEL);b.quad((x0,y+2.98,z0),(x1,y+2.98,z0),(x1,y+2.98,z1),(x0,y+2.98,z1),PLASTER,tint(YEL,.55))
            for (ax,az),(cx,cz) in(((x0,z1),(x1,z1)),((x1,z0),(x0,z0)),((x1,z1),(x1,z0)),((x0,z0),(x0,z1))):
                m=max(1,int(np.hypot(cx-ax,cz-az)/.42)) if not l else 1
                for i in range(m): u,v=i/m,(i+1)/m;p=lambda t,h:(ax+(cx-ax)*t,y+h,az+(cz-az)*t);two(b,p(u,2.66),p(v,2.66),p(v,3.02),p(u,3.02),13,YEL);l or two(b,p(v,2.66),p(u,2.66),p((u+v)/2,2.54),p((u+v)/2,2.54),13,YEL)
            for x in(-18.4,-16.2): b.box(.30,1.0,1.5,x,y,5.2,STEEL,(.34,.35,.36));b.box(.05,.05,.55,x+.42,y+.8,5.2,STEEL,(.5,.5,.5),bottom=True) # turnstiles
            for x in(-11.4,-5.4,5.5,11.6): b.box(.34,1.05,.34,x,gy(x,2.6),2.6,PLASTER,(.60,.60,.58)) # posts of the barriers
            # reception: three round arches towards the court, a shopfront to the street, the dark screen on its roof
            y0=gy(RX,RZ)
            with b.at(RX,y0,RZ,90): # x now runs towards the gate, z out over the court
                aw=2.45;D=2.4;X=(4.0,1.15,-1.7)
                for x in X: panel(b,2.85,3.5,aw,2.05,1.12,.45,PLASTER,VO,x,0,0,back=None,kind='round',n=14,inner=PLASTER,icol=tint(VO,.8));[b.box(.18,.14,.58,x+q*(aw/2+.05),1.98,-.2,PLASTER,WHT,bottom=True) for q in(-1,1)]
                b.quad((-RL/2,0,0),(-3.125,0,0),(-3.125,3.5,0),(-RL/2,3.5,0),PLASTER,VO);b.quad((-RL/2,3.5,0),(5.43,3.5,0),(5.43,H,0),(-RL/2,H,0),PLASTER,VO);b.quad((5.43,0,0),(5.43,0,-RD_),(5.43,H,-RD_),(5.43,H,0),PLASTER,VO);b.quad((5.43,0,-RD_),(-RL/2,0,-RD_),(-RL/2,H,-RD_),(5.43,H,-RD_),PLASTER,VO)
                b.quad((-3.1,0,-D),(5.4,0,-D),(5.4,3.5,-D),(-3.1,3.5,-D),PLASTER,tint(VO,.9));b.quad((-3.1,3.5,-D),(5.4,3.5,-D),(5.4,3.5,-.3),(-3.1,3.5,-.3),PLASTER,(.62,.58,.5));b.quad((-3.1,0,-.3),(-3.1,0,-D),(-3.1,3.5,-D),(-3.1,3.5,-.3),PLASTER,tint(VO,.8));b.box(8.5,.30,D,1.15,0,-D/2-.05,PLASTER,(.27,.105,.08))
                b.quad((-1.9,1.1,-D+.05),(1.2,1.1,-D+.05),(1.2,2.6,-D+.05),(-1.9,2.6,-D+.05),GLASS,(.045,.06,.065));b.quad((2.3,.3,-D+.05),(4.3,.3,-D+.05),(4.3,2.6,-D+.05),(2.3,2.6,-D+.05),GLASS,(.045,.06,.065))
                b.quad((-RL/2,H-.35,0),(5.43,H-.35,0),(5.43,H-.35,-RD_),(-RL/2,H-.35,-RD_),CONC,(.55,.52,.47));b.box(RL+.5,.10,.34,.1,H-.02,-.1,PLASTER,VT,bottom=True);b.box(RL+.5,.10,.34,.1,H-.02,-RD_+.1,PLASTER,VT,bottom=True);[b.box(.34,.10,RD_,x,H-.02,-RD_/2,PLASTER,VT,bottom=True) for x in(-RL/2+.1,5.33)]
                if not l: 
                    [b.quad((x+q-.06,H-.62,.012),(x+q+.06,H-.62,.012),(x+q+.06,H-.22,.012),(x+q-.06,H-.22,.012),PLASTER,(.05,.025,.01)) for x in(-3.9,-.3,2.6,4.7) for q in(-.36,-.12,.12,.36)]
                    for x,w,h in((-4.35,.95,1.25),(-3.45,.60,.85)): b.quad((x-w/2,1.25,.03),(x+w/2,1.25,.03),(x+w/2,1.25+h,.03),(x-w/2,1.25+h,.03),13,(.68,.67,.62)) # notices
                with b.at(-RL/2,0,-RD_/2,-90): # the side to the street
                    b.quad((-RD_/2,0,0),(RD_/2,0,0),(RD_/2,H,0),(-RD_/2,H,0),PLASTER,VO);b.quad((-3.4,.45,.03),(1.9,.45,.03),(1.9,2.85,.03),(-3.4,2.85,.03),GLASS,(.03,.035,.04));b.box(5.7,.14,.5,-.75,2.9,.2,PLASTER,VT,bottom=True);b.box(5.5,.12,.3,-.75,.36,.1,PLASTER,(.55,.52,.46),bottom=True)
                    for x in(-1.65,.1): b.box(.07,2.4,.05,x,.45,.04,STEEL,(.35,.35,.35))
                    for x,w in((2.55,.7),(3.4,.7)): b.quad((x-w/2,1.3,.03),(x+w/2,1.3,.03),(x+w/2,2.3,.03),(x-w/2,2.3,.03),13,(.70,.69,.65))
                    if not l: [b.quad((x+q-.06,H-.62,.012),(x+q+.06,H-.62,.012),(x+q+.06,H-.22,.012),(x+q-.06,H-.22,.012),PLASTER,(.05,.025,.01)) for x in(-3,0,3) for q in(-.36,-.12,.12,.36)]
            b.box(11,4.3,10,-29.6,gy(-29.6,4),4,PLASTER,tint(VO,.95));b.box(11.3,.12,10.3,-29.6,gy(-29.6,4)+4.3,4,PLASTER,VT)
            n=6;zc=10.6;X=np.linspace(-31.8,-22.8,n+1);Z=zc+1.0*np.cos((X+27.3)/4.5*1.0);y1,y2=y0+6.1,y0+10.4 # the screen, a little curved, on its frame
            for i in range(n): two(b,(X[i],y1,Z[i]),(X[i+1],y1,Z[i+1]),(X[i+1],y2,Z[i+1]),(X[i],y2,Z[i]),STEEL,(.020,.022,.026))
            for i in range(0,n+1,1 if not l else 3): b.bar((X[i],y0+H-.3,Z[i]-.25),(X[i],y2,Z[i]-.25),.10,STEEL,(.10,.10,.11));b.bar((X[i],y0+H-.3,Z[i]-2.2),(X[i],y2-.8,Z[i]-.3),.08,STEEL,(.10,.10,.11))
            for h in np.linspace(y1,y2-.1,4): b.bar((X[0],h,Z[0]-.3),(X[-1],h,Z[-1]-.3),.08,STEEL,(.10,.10,.11))
            # low ochre walls that close the court on both sides
            for p,q in(((21.6,7.9),(21.6,20.2)),((-30.4,17.4),(-32.2,23.6))):
                p,q=np.array(p),np.array(q);d=q-p;L=float(np.hypot(*d));m=(p+q)/2;y=gy(*m)
                with b.at(m[0],y,m[1],float(np.degrees(np.arctan2(-d[1],d[0])))): b.box(L,3.0,.36,0,-.6,0,PLASTER,VO);b.box(L,.12,.50,0,2.36,0,PLASTER,VT,bottom=True);[b.box(.62,3.3,.62,x,-.6,0,PLASTER,VO) or b.box(.74,.12,.74,x,2.7,0,PLASTER,VT,bottom=True) for x in np.arange(-L/2+.3,L/2+.1,max(3.8,(L-.6)/3))]
            # beds with cycads beside the drives, black posts with a yellow cap along the street
            for q in(P([(-12.1,7.9),(-9.6,7.9),(-9.2,17.5),(-11.6,18.8),(-12.4,17.6)]),P([(9.3,7.6),(12.0,7.9),(12.3,17.6),(9.9,18.6),(9.0,16)]),P([(17.6,8.6),(20.9,8.6),(20.9,17.5),(18.6,17.2)])): flat(b,q.buffer(-.4).buffer(.4),.14,gy,PLASTER,(.215,.150,.085),(.52,.50,.46),.05)
            for x,z,h in((-11,9.6,1.0),(-10.6,13.0,1.15),(-10.9,16.2,.95),(10.8,10,1.1),(10.9,14.2,1.0),(19.4,11,1.05),(19.7,15,.9),(-1.8,5.6,1.1),(2.4,7.2,1.0),(-1.6,10.6,1.15),(2.6,12.0,1.0)): put(b,x,gy(x,z)+.12,z,r.uniform(0,360) if not l else 0,5,1.15,1.15,h*.62,4)
            for x,z in((-15.8,16.7),(-12.6,16.7),(-3.4,16.6),(-1.1,16.6),(2.3,16.6),(4.6,16.6),(12.9,16.7),(16.4,16.7)): y=gy(x,z);b.cyl(.075,1.05,x,y,z,PLASTER,BLK,8);b.cyl(.085,.10,x,y+.92,z,PLASTER,(.70,.50,.05),8)
            x,z=-25.6,16.2;y=gy(x,z);b.cyl(.10,11.4,x,y,z,STEEL,(.52,.53,.53),8,r1=.06,cap=False);b.bar((x-.7,y+11.3,z),(x+.7,y+11.3,z),.07,STEEL,(.5,.5,.5));[b.box(.5,.42,.30,x+u,y+11.35,z+.1,STEEL,(.30,.31,.32),bottom=True) for u in(-.6,.6)]
            # the kerb between the tar and the court, black and white stones, and the one round the island with its lawn, low shrubs and the white notice
            def stones(P,close=False):
                L=shapely.LineString(P+P[:1] if close else P);n=int(L.length/(.62 if not l else 5))
                for i in range(n):
                    p,q=np.array(L.interpolate(i/n,normalized=True).coords[0]),np.array(L.interpolate((i+1)/n,normalized=True).coords[0]);m=(p+q)/2;d=q-p
                    with b.at(m[0],gy(*m)-.03,m[1],float(np.degrees(np.arctan2(-d[1],d[0])))): b.box(float(np.hypot(*d))+.01,.20,.20,0,0,0,PLASTER,((.40,.39,.36) if i%2 else (.035,.035,.037)) if not l else (.22,.215,.20))
            stones([(-30.,17.2),(-12.6,17.2)]);stones([(12.4,17.2),(21.4,17.2)]);ISL_=shapely.box(-4.4,1.6,5.6,17.).buffer(-1.2).buffer(1.2,3);stones(list(ISL_.exterior.coords)[:-1],True)
            x,z=.6,15.2;y=gy(x,z);b.box(2.1,1.25,.07,x,y+.75,z,13,(.60,.60,.58),bottom=True);[b.box(.08,.9,.08,x+u,y-.1,z-.02,STEEL,(.35,.35,.35)) for u in(-.8,.8)];l or [b.quad((x-u,y+h_,z+.04),(x+u,y+h_,z+.04),(x+u,y+h_+.10,z+.04),(x-u,y+h_+.10,z+.04),13,(.10,.10,.11)) for h_,u in((1.72,.62),(1.50,.78),(1.28,.70),(1.02,.34))]
            if not l:
                r_=np.random.default_rng(8)
                for x in np.arange(-3.,4.4,.95): [bush(b,x+r_.uniform(-.2,.2),gy(x,z_)+.02,z_+r_.uniform(-.25,.25),r_.uniform(.34,.52),r_) for z_ in(8.4,)]
                for z_ in np.arange(3.2,8,1.05): [bush(b,x+r_.uniform(-.2,.2),gy(x,z_)+.02,z_,r_.uniform(.26,.38),r_) for x in(-3.3,4.5)]
        lods.append(b)
    for x,z in PIERS: box(x,z,1.8,1.8,4.5)
    for sg in(-1,1): box(sg*1.46,0,.6,1.3,4);box(sg*2.6,0,1.7,.5,2.9)
    box(-12.8,3.5,.5,5.4,2.9);box(13,3.5,.5,5.4,2.9);box(-17.3,5.2,2.6,1.4,1.1);box(RX-RD_/2,RZ,RD_,RL,H);box(-29.6,4,11,10,4.3);box(21.6,14,.5,12.4,2.6);box(-31.3,20.5,2.0,6,2.6)
    p=wd(RX+.06,RZ-1.2);board(p[0],S.y+gy(RX,RZ)+3.98,p[1],c,-s,3.4,.50,'RECEPTION');p=wd(0,.24);board(p[0],S.y+gy(0,0)+4.70,p[1],s,c,2.6,.62,'MANIPAL UNIVERSITY JAIPUR')
    S.hide=[[15.7,94.7],[24.6,104.],[36.4,137.7],[43,161.3],[40.3,154.1],[35.8,146.1],[24.8,141.7],[30.5,139.8]] # sheds the old map had where the courts are
    for x,z in((-8.5,0),(8.6,0),(17.3,7)): p=wd(x,z);GLIST.append([round(float(v),2) for v in(p[0],p[1],dem(*p),MGR,7.1)]+[0])
    p=wd(-5,22);GATES.append((p[0],p[1],27.));return S
def library(lods): # Knowledge Centre: rust red fins, thin slabs with round corners, the top floor set in at both ends
    p=shapely.Polygon(ring('1581553392')).buffer(-6).buffer(6,16).simplify(.03);R=np.array(p.exterior.coords)[:-1];c=p.centroid;S=Site('Knowledge Center',c.x,c.y,base(R));q=af.translate(p,-S.x,-S.z);BR=(.30,.075,.030);BD=(.13,.055,.035);FH=4.7;H=3*FH;S.solid(p.simplify(.6),H)
    up=af.scale(q,.88,.93,origin=(0,0)).buffer(-3).buffer(3,16);F=[q,q,af.translate(up,-1.2,.8)]
    for l in(0,1):
        b=B(l)
        for f,g in enumerate(F):
            y=f*FH;core=np.array(g.buffer(-.8,12).simplify(.03).exterior.coords)[:-1];b.prism(core,y,y+FH,GLASS,(.045,.07,.085),top=False)
            for g2,yy in((g.buffer(.75,12).simplify(.03),y+FH-.32),): s_=np.array(g2.exterior.coords)[:-1];b.prism(s_,yy,yy+.34,PLASTER,BD);b.prism(s_,yy-.01,yy,PLASTER,(.16,.08,.05),wall=False)
            L=g.buffer(.30,8).exterior;n=int(L.length/(.62 if not l else 2.4))
            for i in range(n):
                a=L.interpolate(i/n,normalized=True);e=L.interpolate(i/n+.002,normalized=True);k=(i//17+f*3)%9
                if k==4 and f==2: continue # the wide windows upstairs
                t=np.degrees(np.arctan2(-(e.y-a.y),e.x-a.x))
                with b.at(a.x,y+(.02 if f else .0),a.y,t+(15*np.sin(i*.33+f) if not l else 0)): b.box(.09 if not l else .9,FH-.34,.46,0,0,0,PLASTER,tuple(np.array(BR)*(.82+.36*((i*37+f*11)%7)/6)),top=False)
        s_=np.array(F[2].buffer(-5).exterior.coords)[:-1];b.prism(s_,H,H+1.7,PLASTER,(.42,.38,.33))
        lods.append(b)
    return S
def college_all():
    r1=(.30,.58,.84);r2=(.04,.29,.57,.83)
    return {'gate':maingate,'mess':oldmess,'knowledge':library,
    'ab1':block('Academic Block 1','1165313085',['1165313084'],13.8,facade1,[(15.4,87.0,8,8,3.9,(90,),r1),(106.6,86.6,6.4,6.4,2.4,(),(.70,)),(105.2,27.8,21,19.4,1.0,(),())]),
    'ab2':block('Academic Block 2','1165312335',['1165312334'],14.6,facade2,[(199.6,81.4,7.4,7.4,4.5,(90,),r2),(293.8,79.2,6.6,6.6,1.8,(),(.83,))])}
