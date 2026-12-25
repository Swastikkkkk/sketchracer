# The signature buildings of the campus as models: academic blocks, lecture halls, administration with the golden dome, knowledge centre, old mess, gates and boundary walls.
# Outlines, positions and streets are OpenStreetMap's, heights are measured where the 2023 height map has the building. Shapes and colours follow published photographs and what is seen from the road; nothing is copied from a picture.
# python3 models.py publicdir [id ...] (run in the data folder, after finish.py)
import sys,os,json,numpy as np,shapely,shapely.affinity as af
H_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H_,H_+'/../ncr'];import lmkit as K;from lmkit import *;from osm import *;from campus import *
import pickle
Nn,NT,W,Wd,REL=read();P_=sys.argv[1];OUT=P_+'/lm/';os.makedirs(OUT,exist_ok=True);d_=np.load('dem.npz');DH=d_['H'];X0=float(d_['x0'])
def dem(x,z): u=(x-X0)/64;v=(z-X0)/64;i,j=int(u),int(v);a,b=u-i,v-j;return float((DH[j,i]*(1-a)+DH[j,i+1]*a)*(1-b)+(DH[j+1,i]*(1-a)+DH[j+1,i+1]*a)*b)
ring=lambda id:np.array([Nn[n] for n in Wd[id][2]])[:-1]
OCH=(.55,.245,.05);OCD=(.40,.135,.035);OCL=(.60,.31,.09);CRM=(.66,.55,.43);CRD=(.50,.39,.28);WHT=(.70,.67,.60);PINK=(.50,.22,.15);STONE=(.30,.225,.15);BLK=(.025,.025,.028);STEP=(.30,.115,.08);WIN=(.03,.045,.055)
def clean(r,t=1.2): p=shapely.Polygon(r).buffer(0);p=max(shapely.get_parts(p),key=lambda g:g.area);p=p.buffer(-t,join_style=2).buffer(2*t,join_style=2).buffer(-t,join_style=2).simplify(.8);p=max(shapely.get_parts(p),key=lambda g:g.area);return np.array(p.exterior.coords)[:-1]
def walls(b,R,sg=1): # frames along a ring: x along the wall, z outwards. sg -1 for a courtyard
    r=orient(R,1) if sg>0 else orient(R,1)[::-1]
    for i in range(len(r)):
        a,c=r[i],r[(i+1)%len(r)];e=c-a;l=float(np.hypot(*e))
        if l<.4: continue
        with b.at(a[0],0,a[1],np.degrees(np.arctan2(-e[1],e[0]))): yield l
def stain(b,x0,x1,y,h,z,col): z+=.02;T=[(0,1,2),(0,2,3)];P=np.array([(x0,y-h,z),(x1,y-h,z),(x1,y,z),(x0,y,z)],float);col is None or b.tri(P[T,:],np.array([18,18,17,17])[T],col) # kinds 17 to 18: dirty water run down the wall from a ledge at y; col is the wall's own colour
def window(b,x,y,w,h,shade=True,frame=OCL,g=WIN,wcol=None):
    q=.03 if not b.lod else .10
    if not b.lod: b.quad((x-w/2-.14,y-.14,q),(x+w/2+.14,y-.14,q),(x+w/2+.14,y+h+.14,q),(x-w/2-.14,y+h+.14,q),PLASTER,frame);q=.06
    P=np.array([(x-w/2,y,q),(x+w/2,y,q),(x+w/2,y+h,q),(x-w/2,y+h,q)],float);o=b.M@np.array([x,y,q,1.]);r=(np.sin(o[0]*12.9898+o[1]*78.233+o[2]*37.719)*43758.5453)%1;U=np.array([(0,0,0),(1,0,0),(1,1,0),(0,1,0)],float);U[:,2]=.49*r+(.5 if frame[2]>.3 else 0);T=[(0,1,2),(0,2,3)];b.tri(P[T,:],16,U[T,:]**2) # kind 16: the shader draws the window, colour holds the place in it and a number of its own (above a half: cream surrounds)
    b.lod or stain(b,x-w/2-.16,x+w/2+.16,y-.14,1.05,q-.045,wcol)
    if shade and not b.lod: b.box(w+.5,.12,.55,x,y+h+.18,.27,PLASTER,frame,bottom=True)
def academic(b,O,holes,H,fl,gf=4.7,name=None,tower=None,col=OCH,trim=OCD,bay=4.6,arcade=True):
    fh=(H-1.1-gf)/max(1,fl-1);b.prism(O,H-1.05,H-1.0,CONC,(.42,.38,.31),holes=holes,wall=False)
    for sg,R in [(1,O)]+[(-1,h) for h in holes]:
        for l in walls(b,R,sg):
            n=max(1,int(round(l/bay)));w=l/n
            b.quad((0,gf,0),(l,gf,0),(l,H,0),(0,H,0),PLASTER,col);b.quad((l,H,-.3),(0,H,-.3),(0,H-1.05,-.3),(l,H-1.05,-.3),PLASTER,col) if not b.lod else None;b.quad((0,H,0),(l,H,0),(l,H,-.3),(0,H,-.3),PLASTER,trim)
            for i in range(n):
                x=(i+.5)*w
                if arcade and l>7 and not b.lod: panel(b,w,gf,min(3.1,w*.7),2.35,min(1.35,w*.32),1.5,PLASTER,col,x,0,0,back=DARK,kind='round',n=8,inner=PLASTER,icol=trim)
                else:
                    b.quad((x-w/2,0,0),(x+w/2,0,0),(x+w/2,gf,0),(x-w/2,gf,0),PLASTER,col)
                    if arcade and w>2.5: b.quad((x-w*.33,.05,.10),(x+w*.33,.05,.10),(x+w*.33,gf-1.3,.10),(x-w*.33,gf-1.3,.10),DARK)
                if w>2.2:
                    for f in range(fl-1):
                        y=gf+f*fh+1.0;hh=min(1.75,fh-1.55)
                        if w>3.6: window(b,x-.95,y,1.25,hh,wcol=col);window(b,x+.95,y,1.25,hh,wcol=col)
                        else: window(b,x,y,1.3,hh,wcol=col)
            if not b.lod:
                b.box(l+.3,.34,.36,l/2,gf-.05,.10,PLASTER,trim,bottom=True);b.box(l+.2,.26,.30,l/2,H-1.35,.08,PLASTER,trim,bottom=True);stain(b,0,l,H-1.35,1.1,-.005,col)
                m=int(l/1.7)
                for i in range(m): x=(i+.5)*l/m;b.quad((x-.2,H-.8,.03),(x+.2,H-.8,.03),(x+.2,H-.25,.03),(x-.2,H-.25,.03),DARK,(.10,.05,.02))
    if tower is not None: # taller stair block on the corner with the name
        (tx,tz),s,ht=tower
        with b.at(tx,0,tz,-ANG0):
            b.box(s,H+ht,s,0,0,0,PLASTER,col);b.box(s+.5,.4,s+.5,0,H+ht-.5,0,PLASTER,trim,bottom=True)
            for r in range(4):
                with b.at(0,0,0,90*r):
                    if not b.lod: panel(b,s*.62,4.9,3.0,2.6,1.5,.9,PLASTER,trim,0,0,s/2+.12,back=DARK,kind='round',n=8)
                    for f in range(fl): window(b,0,gf+f*fh*.92+1.2,2.6,.9,False)
ANG0=-20.7 # campus grid
def solar(b,G,y,ang): # rows of panels, tilted to the south
    if b.lod: return
    G=G.buffer(-2.2)
    for part in shapely.get_parts(G):
        q=af.rotate(part,ang,origin=(0,0));a,c,e,f=q.bounds;v=c+1.5
        while v<f-1.5:
            for g in shapely.get_parts(q.intersection(shapely.LineString([(a,v),(e,v)]))):
                if g.length<3: continue
                xa,_,xb,_=g.bounds;p=af.rotate(shapely.LineString([(xa,v-1),(xb,v-1),(xb,v+1),(xa,v+1)]),-ang,origin=(0,0)).coords;b.quad((p[3][0],y+.25,p[3][1]),(p[2][0],y+.25,p[2][1]),(p[1][0],y+.85,p[1][1]),(p[0][0],y+.85,p[0][1]),STEEL,(.035,.05,.085))
            v+=3.1
def cut(g): # solids: a block with courtyards as pieces without holes
    from shapely.ops import split;st=[g];o=[]
    while st:
        p=st.pop()
        if p.geom_type!='Polygon': st+=list(shapely.get_parts(p));continue
        if p.interiors: c=shapely.Polygon(p.interiors[0]).centroid;st+=list(shapely.get_parts(split(p,shapely.LineString([(c.x-300*.935,c.y+300*.354),(c.x+300*.935,c.y-300*.354)]))))
        elif p.area>1: o.append(p)
    return o
class Site: # a model stands at x, z; its own coordinates are metres from there
    def __init__(s,name,x,z,y=None,far=2600,near=230): s.name=name;s.x=round(float(x),1);s.z=round(float(z),1);s.y=round(dem(x,z) if y is None else y,2);s.far=far;s.near=near;s.solids=[];s.tops=[]
    def loc(s,r): return np.asarray(r,float)-[s.x,s.z]
    def solid(s,g,h):
        for p in cut(g if hasattr(g,'geom_type') else shapely.Polygon(g)): s.solids.append([[round(float(v),1) for v in q] for q in p.simplify(.3).exterior.coords[:-1]]);s.tops.append(h)
base=lambda R:float(np.percentile([dem(*p) for p in R],75))
BOARDS=[];FENCE=[]
def board(x,y,z,nx,nz,w,h,name): BOARDS.append([round(float(v),2) for v in (x,y,z,nx,nz,w,h)]+[name])
def ab(name,o,holes,H,fl,tower,sun=None):
    def f(lods):
        R=clean(ring(o));I=[clean(ring(i),.6) for i in holes];c=shapely.Polygon(R).centroid;S=Site(name,c.x,c.y,base(R));g=shapely.Polygon(R,I);S.solid(g,H)
        for l in(0,1):
            b=B(l);academic(b,S.loc(R),[S.loc(i) for i in I],H,fl,tower=(tuple(S.loc(tower[0])),tower[1],4.6) if tower else None)
            if sun is not None: solar(b,af.translate(g,-S.x,-S.z),H-1.0,sun)
            lods.append(b)
        if tower:
            (tx,tz),s,_=tower;S.solid(af.rotate(shapely.box(tx-s/2,tz-s/2,tx+s/2,tz+s/2),ANG0),H+4)
            for k in tower[2]: nx,nz=np.cos(np.radians(ANG0+k)),np.sin(np.radians(ANG0+k));board(tx+nx*(s/2+.18),S.y+H+2.9,tz+nz*(s/2+.18),nx,nz,s*.82,1.25,name)
        return S
    return f
def inward(R,p,m): c=np.array(shapely.Polygon(R).centroid.coords[0]);d=c-p;u=np.array([np.cos(np.radians(ANG0)),np.sin(np.radians(ANG0))]);v=np.array([-u[1],u[0]]);return np.array(p)+u*np.sign(d@u)*m+v*np.sign(d@v)*m
def lhc(lods): # after photographs from the cricket ground: two brick towers with stacked balconies, a great curved balcony between them under a yellow top floor, tiled eaves and arcades
    P0,P1=np.array((51.4,-229.9)),np.array((91.1,-243.6));P2=np.array((119.5,-110.5));m=(P0+P1)/2;ax=P2-m;D=float(np.hypot(*ax));nn=-ax/D;W=21.0;S=Site('Lecture Hall Complex',m[0],m[1],base(clean(ring('1359652183'))),2600,260);ry=float(np.degrees(np.arctan2(*nn)));cs=np.cos(np.radians(ry)),np.sin(np.radians(ry));wd=lambda a,e:(S.x+a*cs[0]+e*cs[1],S.z-a*cs[1]+e*cs[0])
    YL,YD,BR,BD,WT,TL=(.60,.285,.045),(.46,.205,.030),(.335,.070,.048),(.17,.032,.024),(.74,.71,.64),(.36,.085,.055);HB_,ZT,XT,AR=17.4,-3.2,10.2,2.9 # wall height, front of the towers, inner side of the towers, depth of the arcades
    def lat(b,x,y,w,h,z,arch_=False,cell=.62): # white pierced screen on a dark opening
        b.quad((x-w/2,y,z),(x+w/2,y,z),(x+w/2,y+h,z),(x-w/2,y+h,z),DARK,(.045,.030,.022))
        if arch_: t=np.linspace(0,np.pi,9);E=np.c_[x+np.cos(t)*w/2,y+h+np.sin(t)*w/2,np.full(9,z)];b.tri([[E[k],E[k+1],(x,y+h,z)] for k in range(8)],DARK,(.045,.030,.022))
        if b.lod: b.quad((x-w/2,y,z+.02),(x+w/2,y,z+.02),(x+w/2,y+h,z+.02),(x-w/2,y+h,z+.02),13,(.40,.37,.33));return
        z2=z+.035;q=lambda x0,y0,x1,y1:b.quad((x0,y0,z2),(x1,y0,z2),(x1,y1,z2),(x0,y1,z2),13,WT)
        for u in(x-w/2,x+w/2-.09): q(u,y,u+.09,y+h)
        for v in(y,y+h-.09): q(x-w/2,v,x+w/2,v+.09)
        k,r=max(1,round(w/cell)),max(1,round(h/cell));cw,ch=w/k,h/r
        for i in range(1,k): q(x-w/2+i*cw-.03,y,x-w/2+i*cw+.03,y+h)
        for i in range(1,r): q(x-w/2,y+i*ch-.03,x+w/2,y+i*ch+.03)
        for i in range(k):
            for v in range(r):
                x0,y0=x-w/2+i*cw,y+v*ch;x1,y1=x0+cw,y0+ch;t=.05
                b.quad((x0,y0,z2),(x0+t,y0,z2),(x1,y1,z2),(x1-t,y1,z2),13,WT);b.quad((x1-t,y0,z2),(x1,y0,z2),(x0+t,y1,z2),(x0,y1,z2),13,WT)
        if arch_:
            t=np.linspace(0,np.pi,9)
            for a in t: c,d=np.cos(a),np.sin(a);px,py=-d*.03,c*.03;b.quad((x-px,y+h-py,z2),(x+px,y+h+py,z2),(x+c*w/2+px,y+h+d*w/2+py,z2),(x+c*w/2-px,y+h+d*w/2-py,z2),13,WT) if a<np.pi*.999 or 1 else 0
            for r0 in(.5,1.): E=np.c_[x+np.cos(t)*w/2*r0,y+h+np.sin(t)*w/2*r0];F=np.c_[x+np.cos(t)*(w/2*r0-.08),y+h+np.sin(t)*(w/2*r0-.08)];[b.quad((*F[k],z2),(*E[k],z2),(*E[k+1],z2),(*F[k+1],z2),13,WT) for k in range(8)]
    def balcony(b,x0,x1,y,z,bul,h=1.05,drop=1.0,n=14,post=2): # curved yellow balcony with pierced panels
        n=n if not b.lod else 6;t=np.linspace(0,1,n+1);X=x0+(x1-x0)*t;Z=z+bul*np.sin(np.pi*t)**.75;P=np.c_[X,Z];cx_=(x0+x1)/2
        for i in range(n):
            a,c=P[i],P[i+1];a2,c2=np.array((cx_+(a[0]-cx_)*.92,z+(a[1]-z)*.35)),np.array((cx_+(c[0]-cx_)*.92,z+(c[1]-z)*.35));e=c-a;L=np.hypot(*e);o=np.array((-e[1],e[0]))/L;o=o if o[1]>0 else -o
            f=lambda v,yy,k=0:(v[0]+o[0]*k,yy,v[1]+o[1]*k)
            b.quad(f(a2,y-drop),f(c2,y-drop),f(c,y-.12),f(a,y-.12),13,YD);b.quad(f(a,y-.12,.10),f(c,y-.12,.10),f(c,y+.16,.10),f(a,y+.16,.10),13,YL);b.quad(f(a,y+.16,.10),f(c,y+.16,.10),f(c,y+.16),f(a,y+.16),13,YL);b.quad(f(a,y+h-.16,.08),f(c,y+h-.16,.08),f(c,y+h,.08),f(a,y+h,.08),13,YL);b.quad(f(a,y+h,.08),f(c,y+h,.08),f(c,y+h,-.16),f(a,y+h,-.16),13,YL);b.quad(f(c,y+.05,-.12),f(a,y+.05,-.12),f(a,y+h,-.12),f(c,y+h,-.12),13,YL)
            if i%post==0: b.quad(f(a,y+.16,.03),f(a+e*.22,y+.16,.03),f(a+e*.22,y+h-.16,.03),f(a,y+h-.16,.03),13,YL);u0=.22
            else: u0=0
            A_,C_=a+e*u0,c;b.quad(f(A_,y+.16),f(C_,y+.16),f(C_,y+h-.16),f(A_,y+h-.16),DARK if not b.lod else 13,(.10,.06,.03) if not b.lod else (.45,.40,.33))
            if not b.lod:
                k=max(1,int(L*(1-u0)/.45))
                for q in range(k):
                    g0,g1=A_+(C_-A_)*q/k,A_+(C_-A_)*(q+1)/k;d_=(g1-g0)*.13;y0,y1=y+.16,y+h-.16
                    b.quad(f(g0,y0,.02),f(g0+d_,y0,.02),f(g1,y1,.02),f(g1-d_,y1,.02),13,WT);b.quad(f(g1-d_,y0,.02),f(g1,y0,.02),f(g0+d_,y1,.02),f(g0,y1,.02),13,WT);b.quad(f(g0,y0,.02),f(g0+d_*.7,y0,.02),f(g0+d_*.7,y1,.02),f(g0,y1,.02),13,WT)
                    ym=(y0+y1)/2;b.quad(f(g0,ym-.03,.02),f(g1,ym-.03,.02),f(g1,ym+.03,.02),f(g0,ym+.03,.02),13,WT)
        return P
    def eave(b,x0,x1,y,z0,out,rise,fas=.42): # tiled pent roof along x, falling outwards from the wall at z0, white fascia
        b.quad((x0,y,z0+out),(x1,y,z0+out),(x1,y+rise,z0),(x0,y+rise,z0),PLASTER,TL);b.quad((x0,y-fas,z0+out),(x1,y-fas,z0+out),(x1,y,z0+out),(x0,y,z0+out),13,WT);b.quad((x0,y-fas,z0),(x1,y-fas,z0),(x1,y-fas,z0+out),(x0,y-fas,z0+out),13,(.55,.50,.42))
        if not b.lod: [b.bar((x0+(x1-x0)*q/int((x1-x0)/.62),y+.03,z0+out),(x0+(x1-x0)*q/int((x1-x0)/.62),y+rise+.03,z0),.07,PLASTER,tuple(np.array(TL)*1.12),3) for q in range(int((x1-x0)/.62)+1)];b.box(x1-x0,.10,.12,(x0+x1)/2,y-.05,z0+out+.03,13,WT,bottom=True)
    def side(b,L): # the long yellow walls: x along the wall from 0 to L, arcade in front of it
        k=int(round(L/4.4));w=L/k;kk=int(round(L/2.35));ww=L/kk
        b.quad((0,4.3,0),(L,4.3,0),(L,HB_-.6,0),(0,HB_-.6,0),PLASTER,YL);b.quad((0,0,-.02),(L,0,-.02),(L,4.4,-.02),(0,4.4,-.02),PLASTER,YD)
        for i in range(kk):
            x=(i+.5)*ww
            if b.lod: b.quad((x-ww*.5,0,AR-.4),(x-ww*.36,0,AR-.4),(x-ww*.36,3.4,AR-.4),(x-ww*.5,3.4,AR-.4),PLASTER,YL);i or b.quad((0,3.4,AR-.4),(L,3.4,AR-.4),(L,4.2,AR-.4),(0,4.2,AR-.4),PLASTER,YL)
            else: panel(b,ww,4.2,ww*.70,2.55,ww*.35,.45,PLASTER,YL,x,0,AR-.4,back=None,kind='round',n=8,inner=PLASTER,icol=YD);b.box(ww*.32,.14,.55,x-ww/2,2.5,AR-.62,13,WT,bottom=True)
        eave(b,0,L,4.45,0,AR+.35,1.25)
        for i in range(k):
            x=(i+.5)*w
            for d in(-1.0,0,1.0):
                lat(b,x+d,6.25,.52,1.75,.05,True,.52)
                if not b.lod:
                    for y in(10.5,13.4): window(b,x+d,y,.62,1.85,False,YD,wcol=YL)
                else:
                    for y in(10.5,13.4): b.quad((x+d-.31,y,.08),(x+d+.31,y,.08),(x+d+.31,y+1.85,.08),(x+d-.31,y+1.85,.08),GLASS,WIN)
        eave(b,0,L,9.15,0,1.35,.75,.34)
        for i in range(k+1): b.box(.9,HB_-.9-9.9,.42,min(max(i*w,.45),L-.45),9.9,.16,PLASTER,YL)
        b.box(L,.30,.75,L/2,HB_-1.0,.25,13,WT,bottom=True);b.box(L,.75,.3,L/2,HB_-.7,.02,PLASTER,YL);b.box(L,.14,.44,L/2,HB_+.05,.02,13,WT,bottom=True)
        if not b.lod: [b.quad((x-.12,HB_-.55,.18),(x+.12,HB_-.55,.18),(x+.12,HB_-.08,.18),(x-.12,HB_-.08,.18),DARK,(.16,.07,.02)) for x in np.arange(.5,L,.95)]
        c=L/2 # the stair bay in the middle, with three tall arches and the name over them
        b.box(9.4,HB_+1.8,1.5,c,0,.2,PLASTER,YL);b.box(9.8,.32,1.9,c,HB_+1.5,.2,13,WT,bottom=True);[lat(b,c+d,9.9,1.25,4.9,.97,True,.62) for d in(-2.5,0,2.5)];b.quad((c-2.0,0,.98),(c+2.0,0,.98),(c+2.0,3.3,.98),(c-2.0,3.3,.98),DARK)
    zb=-15.0;LB=D-15.0-AR;xi=W-AR
    for l in(0,1):
        b=B(l)
        with b.at(0,0,0,ry): # x across the front, +z towards the ground
            # long body
            with b.at(-xi,0,-D+AR,-90): side(b,LB)
            with b.at(xi,0,zb,90): side(b,LB)
            with b.at(xi,0,-D+AR,180):
                b.quad((0,0,0),(2*xi,0,0),(2*xi,HB_,0),(0,HB_,0),PLASTER,YL)
                for i in range(9): [window(b,(i+.5)*2*xi/9,y,1.3,1.9,False,YD) for y in(1.2,5.6,9.6,13.2)]
            b.quad((-xi,HB_-.2,zb),(xi,HB_-.2,zb),(xi,HB_-.2,-D+AR),(-xi,HB_-.2,-D+AR),CONC,(.42,.38,.31))
            # brick towers
            for sg in(-1,1):
                xa,xb=(XT,W-.9) if sg>0 else (-W+.9,-XT);xm=(xa+xb)/2;w=xb-xa;b.box(w,HB_,ZT-zb,xm,0,(ZT+zb)/2,15,BR,top=False)
                yy=6.0;lat(b,xm,5.9,3.7,2.9,ZT+.04,cell=.92);P=balcony(b,xm-2.15,xm+2.15,9.55,ZT,1.15);lat(b,xm,10.75,3.7,1.75,ZT+.04,cell=.92);balcony(b,xm-2.15,xm+2.15,13.15,ZT,1.15);lat(b,xm,13.2,3.5,1.35,ZT+.04,True,.88)
                for y in(9.6,13.2): b.quad((xm-2.1,y,ZT),(xm+2.1,y,ZT),(xm+1.2,y,ZT+1.05),(xm-1.2,y,ZT+1.05),PLASTER,(.4,.3,.2))
                xs=W-.9;pp=[(sg*xs,-6.2,1.0),(sg*xs,-11.0,.42)]
                for px,pz,pw in pp: # tall slits on the outer flank
                    with b.at(px,0,pz,90*sg): lat(b,0,6.0,pw,8.6 if pw>.9 else 3.4,.05,True,.5);pw<.9 and lat(b,0,12.0,pw,2.6,.05,True,.5)
                # arcade round the foot
                ww=w/3
                for i in range(3):
                    x=xa+(i+.5)*ww
                    if not l: panel(b,ww,4.35,ww*.80,2.45,ww*.38,.55,PLASTER,YL,x,0,-.35,back=None,kind='round',n=12,inner=PLASTER,icol=YD);b.box(ww*.22,.16,.75,x-ww/2,2.4,-.62,13,WT,bottom=True)
                    else: b.box(ww*.2,4.35,.5,x-ww/2,0,-.6,PLASTER,YL)
                eave(b,xa-.4 if sg>0 else xa-.8,xb+.8 if sg>0 else xb+.4,4.55,ZT,3.35,1.25);b.box(w,.45,3.2,xm,0,ZT+1.6,CONC,(.36,.30,.24));l or stairs(b,2.9,.45,1.0,xm,0,.02,CONC,(.30,.26,.21),3)
                with b.at(sg*xs,0,zb if sg>0 else ZT,90*sg):
                    LL=ZT-zb # the wall frame runs towards -x here
                    eave(b,-LL,0,4.55,0,AR-.6,1.25)
                    for i in range(4):
                        x=-(i+.5)*LL/4
                        if not l: panel(b,LL/4,4.35,LL/4*.74,2.5,LL/8*.74,.45,PLASTER,YL,x,0,AR-.95,back=None,kind='round',n=8,inner=PLASTER,icol=YD)
            # between the towers: a deep brick hall open to the ground, columns, the great balcony, a shaded gallery and the yellow top floor
            b.quad((-XT,0,-9.5),(XT,0,-9.5),(XT,9,-9.5),(-XT,9,-9.5),15,BD);b.quad((-XT,9.0,ZT-.2),(XT,9.0,ZT-.2),(XT,9.0,-9.5),(-XT,9.0,-9.5),PLASTER,(.20,.09,.05));b.quad((XT,8.95,ZT),(-XT,8.95,ZT),(-XT,8.95,-9.5),(XT,8.95,-9.5),PLASTER,(.26,.12,.06));b.box(2*XT,.30,9.5+ZT+2.5,0,0,(-9.5+ZT+2.5)/2+0,CONC,(.33,.25,.19))
            for x in(-4.6,4.6): b.cyl(.55,8.9,x,.3,ZT-1.0,15,BR,16 if not l else 8)
            if not l:
                for i in range(5): xx=-8+i*4;b.quad((xx-1.3,.35,-9.42),(xx+1.3,.35,-9.42),(xx+1.3,3.4,-9.42),(xx-1.3,3.4,-9.42),DARK,(.05,.02,.016));b.box(2.8,.18,.12,xx,3.45,-9.4,13,YD,bottom=True)
                stairs(b,2*XT-.6,.30,.8,0,0,ZT+2.5,CONC,(.30,.24,.19),2)
            Pn=balcony(b,-XT+.02,XT-.02,9.55,ZT,3.3,1.15,1.35,34,2);b.box(2*XT,.55,.3,0,9.0,ZT-.1,13,YL,bottom=True)
            TC=[(.36,.070,.055),(.52,.44,.33),(.055,.055,.06),(.50,.28,.07),(.58,.53,.44)];NX,NZ=(16,7) if not l else (4,2);zf0=-8.2
            for i in range(NX): # the terrace floor of coloured triangles
                for v in range(NZ):
                    x0,x1=-XT+2*XT*i/NX,-XT+2*XT*(i+1)/NX;zo=lambda x:ZT+3.2*np.sin(np.pi*(x+XT)/(2*XT))**.75;z_=lambda x,q:zf0+(zo(x)-zf0)*q/NZ;A_,B_,C_,D_=(x0,9.62,z_(x0,v)),(x1,9.62,z_(x1,v)),(x1,9.62,z_(x1,v+1)),(x0,9.62,z_(x0,v+1));k=(i*3+v*5)%5
                    if (i+v)%2: b.tri([[A_,D_,C_]],13,TC[k]);b.tri([[A_,C_,B_]],13,TC[(k+2)%5])
                    else: b.tri([[A_,D_,B_]],13,TC[k]);b.tri([[B_,D_,C_]],13,TC[(k+3)%5])
            b.quad((-XT,9.6,zf0),(XT,9.6,zf0),(XT,13,zf0),(-XT,13,zf0),15,BD)
            if not l: [panel(b,2.4,3.1,1.5,1.7,.75,.3,13,BR,-8.4+i*2.8,9.62,zf0+.3,back=DARK,kind='round',n=8) for i in range(7)]
            for x in(-5.1,5.1): b.box(.6,3.2,.6,x,9.6,ZT-.6,15,BR)
            yt=12.9;b.box(2*XT,HB_-yt,-zf0+ZT-.3,0,yt,(zf0+ZT-.3)/2,PLASTER,YL,top=False,bottom=True);b.box(2*XT,.3,.5,0,yt-.05,ZT-.1,13,WT,bottom=True)
            for i in range(10):
                x=-XT+(i+.5)*2*XT/10;lat(b,x,yt+.95,.95,1.55,ZT-.27,True,.48);l or b.box(1.3,.14,.3,x,yt+.78,ZT-.2,13,WT,bottom=True)
            # hipped tiles over the front, white boards and brackets
            o=1.9;ya,yb=HB_-.1,HB_+2.0;X0,X1,Z1,Z0=-W+.9-o,W-.9+o,ZT+o,zb-.4;i0=5.6;A_=[(X0,ya,Z1),(X1,ya,Z1),(X1,ya,Z0),(X0,ya,Z0)];Bp=[(X0+i0,yb,Z1-i0),(X1-i0,yb,Z1-i0),(X1-i0,yb,Z0+.8),(X0+i0,yb,Z0+.8)]
            for q in range(4): b.quad(A_[q],A_[(q+1)%4],Bp[(q+1)%4],Bp[q],PLASTER,TL)
            b.quad(*[tuple(np.array(v)-[0,.45,0]) for v in A_[::-1]],13,(.60,.55,.47))
            for q in range(4): p_,r_=np.array(A_[q]),np.array(A_[(q+1)%4]);b.quad(p_-[0,.45,0],r_-[0,.45,0],r_,p_,13,WT)
            b.box(X1-X0-2*i0+.6,1.3,Z1-i0-Z0-.8,0,yb-.35,(Z1-i0+Z0+.8)/2,PLASTER,YL);b.box(X1-X0-2*i0+1.0,.22,Z1-i0-Z0-.4,0,yb+.9,(Z1-i0+Z0+.8)/2,13,WT,bottom=True)
            if not l:
                for q in np.arange(X0+.3,X1,.62): b.bar((q,ya+.03,Z1),(min(max(q,X0+i0),X1-i0),yb+.03 if X0+i0<=q<=X1-i0 else ya+(yb-ya)*(min(q-X0,X1-q)/i0)+.03,Z1-min(i0,q-X0,X1-q)) if X0+i0<=q<=X1-i0 else (q,ya+(yb-ya)*(min(q-X0,X1-q)/i0)+.03,Z1-min(q-X0,X1-q)),.07,PLASTER,tuple(np.array(TL)*1.12),3)
                for x in[v*sg for sg in(-1,1) for v in(XT+.5,XT+1.0,W-1.6,W-2.1)]: # paired brackets
                    for k in range(4): a0,a1=k/4*np.pi/2,(k+1)/4*np.pi/2;b.bar((x,HB_-2.0+np.sin(a0)*1.5,ZT+.1+(1-np.cos(a0))*1.5),(x,HB_-2.0+np.sin(a1)*1.5,ZT+.1+(1-np.cos(a1))*1.5),.14,13,WT)
        lods.append(b)
    S.solid(shapely.Polygon([wd(a,e) for a,e in((-xi,zb+.2),(xi,zb+.2),(xi,-D+AR),(-xi,-D+AR))]),HB_)
    for sg in(-1,1): S.solid(shapely.Polygon([wd(sg*a,e) for a,e in((XT,zb),(W-.9,zb),(W-.9,ZT),(XT,ZT))]),HB_)
    S.solid(shapely.Polygon([wd(a,e) for a,e in((-XT,zb),(XT,zb),(XT,-9.4),(-XT,-9.4))]),HB_)
    for sg in(1,-1): q=wd(sg*(xi+1.05),zb-LB/2);board(q[0],S.y+16.2,q[1],cs[0]*sg,-cs[1]*sg,8.6,.95,'Lecture Hall Complex')
    return S
def admin(lods):
    R=ring('1158522861');n=np.array([.364,.931]);t=np.array([.931,-.364]);po=np.array([223.5,140.5]);C=po-n*34;S=Site('Administrative Block',C[0],C[1],base(R));H=17.5;g=shapely.Polygon(R).simplify(.6)
    drum=shapely.Point(*C).buffer(17.5,16);body=shapely.union_all([g,drum]);body=max(shapely.get_parts(body),key=lambda q:q.area);front=shapely.Polygon([po+t*13.2-n*13,po-t*13.2-n*13,po-t*13.2-n*2,po+t*13.2-n*2]);body=max(shapely.get_parts(body.difference(shapely.Polygon([po+t*14-n*11.5,po-t*14-n*11.5,po-t*14+n*4,po+t*14+n*4]))),key=lambda q:q.area);S.solid(body.simplify(.8),H);st=shapely.Polygon([po+t*13.4-n*11.4,po-t*13.4-n*11.4,po-t*13.4+n*7,po+t*13.4+n*7]);S.solid(st,2.2);S.tops[S.tops.index(H)]=H
    r=S.loc(np.array(body.simplify(.35).exterior.coords)[:-1]);ry=float(np.degrees(np.arctan2(n[0],n[1])));fh=(H-1.6-1.2)/3
    for l in(0,1):
        b=B(l);b.prism(r,H-1.0,H-.95,CONC,(.46,.42,.35),wall=False)
        CR1,CR2,CR3=(1.0,.725,.44),(.90,.63,.37),(1.0,.86,.64)
        def oculus(x,y,rr):
            a=np.arange(17)/16*2*np.pi;o=np.c_[x+np.cos(a)*(rr+.2),y+np.sin(a)*(rr+.2),np.full(17,.10)];q=np.c_[x+np.cos(a)*rr,y+np.sin(a)*rr,np.full(17,.12)];c=np.array((x,y,.12))
            for k in range(16): b.tri([[q[k],q[k+1],c]],GLASS,WIN);b.quad(o[k],o[k+1],q[k+1],q[k],PLASTER,CR3)
        for L in walls(b,r):
            b.quad((L,H,-.3),(0,H,-.3),(0,H-1,-.3),(L,H-1,-.3),PLASTER,CR1);b.quad((0,H,0),(L,H,0),(L,H,-.3),(0,H,-.3),PLASTER,CR2)
            if L<2.4: b.quad((0,0,0),(L,0,0),(L,H,0),(0,H,0),PLASTER,CR1);continue
            end=8.6 if L>34 else 0;mid=L-2*end;k=max(1,int(round(mid/4.3)));w=mid/k
            for x0,x1 in ((0,end),(L-end,L)) if end else (): # flat corner pavilions in coursed stone, square windows three over three
                b.quad((x0,0,.25),(x1,0,.25),(x1,H,.25),(x0,H,.25),PLASTER,CR1);b.quad((x0,0,0),(x0,0,.25),(x0,H,.25),(x0,H,0),PLASTER,CR1);b.quad((x1,0,.25),(x1,0,0),(x1,H,0),(x1,H,.25),PLASTER,CR1)
                with b.at(0,0,.25):
                    for q in(-2.2,2.2):
                        for y in(1.6,5.9,9.2,12.3): window(b,(x0+x1)/2+q,y,1.35,1.75,False,CR3,wcol=CR1)
                    if not b.lod: [b.quad((x0,y,.012),(x1,y,.012),(x1,y+.05,.012),(x0,y+.05,.012),PLASTER,(.56,.43,.295)) for y in np.arange(.7,H-2.6,.62)]
            if L<9: b.quad((end,0,0),(L-end,0,0),(L-end,H,0),(end,H,0),PLASTER,CR1)
            else: b.quad((end,5.2,0),(L-end,5.2,0),(L-end,H,0),(end,H,0),PLASTER,CR1)
            for i in range(k):
                x=end+(i+.5)*w
                if L>=9: # arches below, tall round columns above, a round window under the entablature of every bay
                    if not b.lod: panel(b,w,5.2,min(2.3,w*.55),2.6,min(1.15,w*.27),1.1,PLASTER,CR2,x,0,0,back=DARK,kind='round',n=8,inner=PLASTER,icol=CR2)
                    else: b.quad((x-w/2,0,0),(x+w/2,0,0),(x+w/2,5.2,0),(x-w/2,5.2,0),PLASTER,CR2);b.quad((x-w*.27,.05,.10),(x+w*.27,.05,.10),(x+w*.27,3.4,.10),(x-w*.27,3.4,.10),DARK)
                    window(b,x,6.1,1.45,2.05,False,CR3,wcol=CR1);window(b,x,9.3,1.45,1.95,False,CR3,wcol=CR1)
                    if not b.lod:
                        b.tri([[(x-1.05,11.5,.30),(x+1.05,11.5,.30),(x,12.05,.30)]],PLASTER,CR3);b.quad((x-1.05,11.5,.02),(x-1.05,11.5,.30),(x,12.05,.30),(x,12.05,.02),PLASTER,CR3);b.quad((x,12.05,.02),(x,12.05,.30),(x+1.05,11.5,.30),(x+1.05,11.5,.02),PLASTER,CR3);b.quad((x-1.05,11.5,.02),(x+1.05,11.5,.02),(x+1.05,11.5,.30),(x-1.05,11.5,.30),PLASTER,CR2)
                    oculus(x,13.15,.62)
                else:
                    for y in(1.6,6.0,9.6): window(b,x,y,min(1.5,w*.5),1.9,False,CR3)
            if L>=9:
                for i in range(k+1):
                    x=end+i*w
                    if end==0 and i in(0,k): x+=.5 if i==0 else -.5
                    b.box(1.15,.45,.95,x,5.2,.30,PLASTER,CR3);b.lathe([(.50,5.65),(.46,5.85),(.44,9.5),(.39,13.9),(.54,14.15),(.56,14.3)],14 if not b.lod else 7,PLASTER,CR3,x,.36)
            z1=.30 if L>=9 else 0
            b.box(L+.4,1.35,.62+z1,L/2,14.3,.14+z1/2,PLASTER,CR1,bottom=True);b.box(L+1.3,.32,1.15+z1,L/2,15.65,.32+z1/2,PLASTER,CR3,bottom=True);b.box(L+.9,.16,.85+z1,L/2,15.97,.22+z1/2,PLASTER,CR3,bottom=True)
            if not b.lod: b.box(L+.3,.28,.40,L/2,5.02,.14,PLASTER,CR3,bottom=True);b.box(L+.3,.9,.30,L/2,0,.10,PLASTER,CR2);[b.box(.20,.22,.34,(q+.5)*L/int(L/.8),15.42,.62+z1/2,PLASTER,CR3,bottom=True) for q in range(int(L/.8))];b.box(L+.3,.20,.42,L/2,H-.16,-.05,PLASTER,CR3,bottom=True)
        with b.at(0,0,0,ry): # +z now looks out through the portico
            zf=34.
            for x in np.linspace(-11,11,6): b.box(2.1,.55,2.1,x,2.2,zf-1.2,PLASTER,CR3);b.lathe([(.98,2.75),(1.0,2.95),(.86,3.1),(.84,8),(.72,13.9),(.80,14.1),(1.02,14.45),(1.05,14.6)],20 if not b.lod else 10,PLASTER,CR3,x,zf-1.2);b.box(2.1,.4,2.1,x,14.6,zf-1.2,PLASTER,CR3,bottom=True)
            b.box(26.6,2.3,13,0,15.0,zf-6.4,PLASTER,CR1,bottom=True);b.box(28.2,.45,14.6,0,17.3,zf-6.4,PLASTER,CR3,bottom=True);b.box(27.4,.35,13.8,0,17.75,zf-6.4,PLASTER,CR3);b.box(26.4,2.2,12.6,0,0,zf-6.2,PLASTER,CR2);b.lod or [b.box(.34,.34,.4,-13.2+q*.75,16.95,zf+.32,PLASTER,CR3,bottom=True) for q in range(36)]
            for x in(-9,-4.5,4.5,9): [b.quad((x-.8,y,zf-11.3),(x+.8,y,zf-11.3),(x+.8,y+2.6,zf-11.3),(x-.8,y+2.6,zf-11.3),GLASS,WIN) for y in(3.4,7.6,11.6)]
            b.box(5,6.5,.5,0,2.2,zf-11.6,PLASTER,CR3);b.lod or (b.quad((-1.5,9.6,zf-11.2),(1.5,9.6,zf-11.2),(1.5,13.4,zf-11.2),(-1.5,13.4,zf-11.2),PLASTER,(.10,.045,.02)),b.lathe([(.01,0),(.62,.02)],16,GOLD,(.6,.4,.1),0,zf-11.1));b.quad((-1.7,2.2,zf-11.3),(1.7,2.2,zf-11.3),(1.7,7.4,zf-11.3),(-1.7,7.4,zf-11.3),DARK)
            stairs(b,26,2.2,7,0,0,zf-.1,PLASTER,STEP,14 if not b.lod else 5)
        b.lathe([(11.2,H-1),(11.2,18.6),(10.9,18.7),(9.7,18.7),(9.7,25.6),(10.4,26.1),(10.4,26.7),(8.9,26.8),(8.9,30.2),(9.4,30.6),(9.4,31.1),(8.2,31.2)],36,PLASTER,(1.0,.83,.58),smooth=False);b.lathe([(12.6,H-.4),(12.9,18.2),(12.9,18.75),(12.3,18.8),(9.6,18.8)],36,PLASTER,CR3)
        if not b.lod:
            for i in range(18):
                with b.at(0,0,0,i*20):
                    b.quad((-.65,20.2,9.76),(.65,20.2,9.76),(.65,23.6,9.76),(-.65,23.6,9.76),GLASS,WIN);b.lathe([(.36,18.8),(.32,19.1),(.29,24.6),(.40,25.0),(.42,25.5)],8,PLASTER,CR3,1.28,9.86);b.lathe([(.36,18.8),(.32,19.1),(.29,24.6),(.40,25.0),(.42,25.5)],8,PLASTER,CR3,-1.28,9.86);b.box(1.6,.16,.22,0,23.7,9.8,PLASTER,CR3,bottom=True);b.box(1.6,.16,.25,0,20.0,9.8,PLASTER,CR3,bottom=True);b.box(1.25,.13,.2,0,29.45,8.98,PLASTER,CR3,bottom=True);b.quad((-.5,27.5,8.95),(.5,27.5,8.95),(.5,29.4,8.95),(-.5,29.4,8.95),GLASS,WIN)
        dome(b,8.0,31.1,HEMI,GOLD,(.85,.36,.05),n=48,h=.95,stripe=(4,(.74,.68,.58)),fin=False,lotus=False);b.lathe([(2.0,38.4),(2.1,38.9),(1.1,39.2),(.9,40.2),(1.3,40.7),(.45,41.4),(.62,41.9),(.30,42.4),(.10,43.2),(.03,45.0)],14,PLASTER,CR3)
        lods.append(b)
    p=po+n*48+t*11;return S
def knowledge(lods):
    p=shapely.Polygon(ring('1581553392')).buffer(-6).buffer(6,16).simplify(.25);R=np.array(p.exterior.coords)[:-1];c=p.centroid;S=Site('Knowledge Center',c.x,c.y,base(R));S.solid(p,15);q=af.translate(p,-S.x,-S.z);BR=(.17,.085,.05);lv=[0,4.6,9.2,13.8]
    for l in(0,1):
        b=B(l);core=np.array(q.buffer(-1.2).exterior.coords)[:-1];b.prism(core,0,13.8,GLASS,(.07,.12,.16),top=False)
        for y in lv[1:]: o=.9 if y<13 else 2.0;s=np.array(q.buffer(o).simplify(.3).exterior.coords)[:-1];b.prism(s,y,y+.55,PLASTER,BR);b.prism(s,y-.02,y,PLASTER,(.36,.30,.24),wall=False)
        b.prism(np.array(q.buffer(-6).exterior.coords)[:-1],14.3,16.4,PLASTER,(.42,.38,.33))
        L=q.buffer(.35).exterior;n=int(L.length/(.9 if not l else 3.2))
        for i in range(n):
            a=L.interpolate(i/n,normalized=True);e=L.interpolate(i/n+.002,normalized=True);k=i%23
            for f in(1,2): 
                if (i//9+f)%4!=0: 
                    with b.at(a.x,lv[f]+.55,a.y,np.degrees(np.arctan2(-(e.y-a.y),e.x-a.x))): b.box(.16 if not l else .5,4.05,.42,0,0,0,STEEL,BR,top=False)
        lods.append(b)
    board(*(np.array([297.0,S.y+5.0,46.0])),-.35,.93,.1,.1,'') if 0 else None;return S
def mess(lods):
    R=clean(ring('1162173991'));c=shapely.Polygon(R).centroid;S=Site('Old Mess',c.x,c.y,base(R));H=10.6;S.solid(shapely.Polygon(R),H);v=np.array([.3535,.9354]);a,e=np.array([145,13.]),np.array([191,-6.]);m=(a+e)/2-v*1.5;st=shapely.Polygon([a-v*3,e-v*3,e+v*17,a+v*17]);S.solid(st,2)
    for l in(0,1):
        b=B(l);r=S.loc(R);academic(b,r,[],H,2,gf=5.0);b.prism(np.array(shapely.Polygon(r).buffer(-.5).exterior.coords)[:-1],H-1.0,H-.9,CONC,(.50,.42,.32),wall=False)
        p=S.loc(m)
        with b.at(p[0],0,p[1],-ANG0): stairs(b,46,H-1,17,0,0,1.0,CONC,(.44,.36,.27),17);[b.box(.5,1.1+(H-1)*(1-i/6),17/6,x,0,1+17*(i+.5)/6,PLASTER,OCH) for x in(-23.2,23.2,0) for i in range(6)]
        lods.append(b)
    nn=v;x,z=(a+e)/2;return S
def pillar(b,x,z,h,s=1.5,col=OCH,cap=True): # the gate piers with their little white domes
    b.box(s*1.25,.7,s*1.25,x,0,z,PLASTER,col);b.box(s,h,s,x,0,z,PLASTER,col);b.box(s*1.3,.28,s*1.3,x,h,z,PLASTER,OCL,bottom=True)
    if not b.lod:
        for r in range(4):
            with b.at(x,0,z,90*r): panel(b,s*.7,1.9,s*.38,1.1,.3,.015,PLASTER,OCD,0,h*.45,s/2+.022,back=PLASTER,bcol=(.26,.082,.022),n=6)
    if cap: chhatri(b,s*.42,1.0,x,h+.28,z,8 if not b.lod else 6,PLASTER,WHT,PLASTER,WHT)
def archway(b,x,z,w=3.2,h=3.9,col=OCH): b.box(w+1.2,.35,1.2,x,h,z,PLASTER,OCD,bottom=True);[panel(q,w+1.0,h,w*.62,2.1,.95,1.0,PLASTER,col,0,0,.5,back=None,kind='round',n=8) for _ in(0,) for q in(b,)] if 0 else None;[b.box(.8,h,1.0,x+s*(w/2),0,z,PLASTER,col) for s in(-1,1)];b.box(w,h-3.0,1.0,x,3.0,z,PLASTER,col,bottom=True)
def bars(b,x0,x1,z,y0,y1,gap=.17,spear=False): # iron railings
    b.box(x1-x0,.06,.05,(x0+x1)/2,y1-.18,z,STEEL,BLK,bottom=True);b.box(x1-x0,.06,.05,(x0+x1)/2,y0+.12,z,STEEL,BLK,bottom=True)
    if b.lod: return
    def bar(x,y1,w=.018):
        for s in(1,-1): b.quad((x-s*w,y0,z+s*.01),(x+s*w,y0,z+s*.01),(x+s*w,y1,z+s*.01),(x-s*w,y1,z+s*.01),STEEL,BLK);spear and b.quad((x,y1-.03,z+s*.013),(x+s*.034,y1+.03,z+s*.013),(x,y1+.13,z+s*.013),(x-s*.034,y1+.03,z+s*.013),STEEL,BLK)
    for x in np.arange(x0+gap,x1,gap): bar(x,y1);spear and y1-y0>1.2 and bar(x-gap/2,y0+.62,.013)
    if spear and y1-y0>1.2: b.box(x1-x0,.04,.04,(x0+x1)/2,y0+.52,z,STEEL,BLK,bottom=True)
def pole(b,x,z,h,flag): 
    b.cyl(.09,h,x,0,z,STEEL,(.6,.6,.6),6)
    if flag:
        for i,c in enumerate(((.02,.18,.03),(.7,.7,.68),(.70,.22,.02))):
            for q in(1,-1): P=[(x+.1,h-2.6+i*.8,z),(x+3.5,h-2.9+i*.8,z+.35),(x+3.5,h-2.1+i*.8,z+.35),(x+.1,h-1.8+i*.8,z)];b.quad(*(P if q>0 else P[::-1]),PLASTER,c)
GLIST=[];WALK=[]
def gate(name,x,z,ry,opens,flag=None,reception=None,ghs=False): # opens: the clear widths between piers, along the wall. +z looks to the road
    def f(lods):
        S=Site(name,x,z,dem(x,z),1500,260);c,s=np.cos(np.radians(ry)),np.sin(np.radians(ry));wd=lambda a,e:(S.x+a*c+e*s,S.z-a*s+e*c);tot=sum(opens)+1.5*len(opens)
        for l in(0,1):
            b=B(l)
            with b.at(0,0,0,ry):
                a=-tot/2;pillar(b,a,0,4.4)
                for w in opens: a+=w+1.5;pillar(b,a,0,4.4)
                for sg in(-1,1):
                    q=sg*(tot/2+3.1);archway(b,q,0);pillar(b,q+sg*3.0,0,3.4,1.3,cap=False);S_=1
                if flag: pole(b,*flag,22,True)
                q0=-(tot/2+3.1);b.box(4.6,1.5,1.3,q0,4.25,0,13,(.78,.77,.75)) # the white block with the name on the arch
                if ghs: b.box(1.5,1.7,1.5,tot/2,4.7,0,13,(.02,.05,.22));b.box(2.6,2.5,2.6,tot/2+3.4,0,-3.4,PLASTER,OCH);b.box(3.0,.2,3.0,tot/2+3.4,2.5,-3.4,PLASTER,OCD,bottom=True);b.box(1.5,1.0,.06,tot/2+3.4,1.05,-2.08,GLASS,(.05,.07,.08),bottom=True)
                if reception:
                    rx,rz,rw,rd=reception
                    with b.at(rx,0,rz):
                        b.box(rw,5.2,rd-1.25,0,0,-.625,PLASTER,OCH);b.box(rw,.8,1.25,0,4.4,rd/2-.625,PLASTER,OCH);b.quad((-rw/2,0,rd/2),(-rw/2,4.4,rd/2),(-rw/2,4.4,rd/2-1.25),(-rw/2,0,rd/2-1.25),PLASTER,OCH);b.quad((rw/2,0,rd/2),(rw/2,0,rd/2-1.25),(rw/2,4.4,rd/2-1.25),(rw/2,4.4,rd/2),PLASTER,OCH);b.box(rw+.6,.3,rd+.6,0,4.7,0,PLASTER,OCD,bottom=True);[panel(b,4.0,4.4,2.9,2.0,1.2,1.2,PLASTER,OCH,-rw/2+2+i*4,0,rd/2+.03,back=DARK,kind='round',n=8) for i in range(int(rw//4))]
                        b.box(9.5,4.2,.5,-rw*.18,5.6,-1,STEEL,BLK,bottom=True)
            lods.append(b)
        a=-tot/2;pts=[a]
        for w in opens: a+=w+1.5;pts.append(a)
        for a in pts: S.solid(shapely.Polygon([wd(a+u,v) for u,v in((-.8,-.8),(.8,-.8),(.8,.8),(-.8,.8))]),4.5)
        for sg in(-1,1): q=sg*(tot/2+3.1);S.solid(shapely.Polygon([wd(q+u,v) for u,v in((-3.6,-.5),(3.6,-.5),(3.6,.5),(-3.6,.5))]),3.6)
        if reception: rx,rz,rw,rd=reception;S.solid(shapely.Polygon([wd(rx+u,rz+v) for u,v in((-rw/2,-rd/2),(rw/2,-rd/2),(rw/2,rd/2),(-rw/2,rd/2))]),5.2);nx,nz=s,c;p=wd(rx+rw*.12,rz+rd/2+.1);board(p[0],S.y+4.35,p[1],nx,nz,5.5,.55,'Reception')
        p=wd(-(tot/2+3.1),.68);board(p[0],S.y+5.0,p[1],s,c,4.3,1.1,'MANIPAL UNIVERSITY JAIPUR');ghs and (lambda q:board(q[0],S.y+5.55,q[1],s,c,1.3,.9,'GHS'))(wd(tot/2,.78));GLIST.append([round(float(v),2) for v in(S.x,S.z,S.y,ry,opens[0]+.02)]+[int(ghs)]);GATES.append((S.x,S.z,tot/2+7));reception and GATES.append((*wd(reception[0],2),reception[2]/2+2));return S
    return f
GATES=[]
E=pickle.load(open('roads.pkl','rb'))[0]
def front(x,z,w,b0,b1): # the ground before a hangout, w to each side and from b0 to b1 towards its street
    e=min((shapely.LineString(e[8]) for e in E if e[2] in(3,4,5,6)),key=lambda l:l.distance(shapely.Point(x,z)));q=e.interpolate(e.project(shapely.Point(x,z)));v=np.array([q.x-x,q.y-z]);v/=np.hypot(*v);t=np.array([v[1],-v[0]]);o=np.array([x,z]);return shapely.Polygon([o+t*a+v*b for a,b in((-w,b0),(w,b0),(w,b1),(-w,b1))])
def cleared(zones): # no tree grows in front of the shops or inside their yards
    import gzip,struct;N='dem ground text nv hh type bn bx bz dx dz rc rf rw rn rk rd ra rb gx gz gh tx tz th px pz lt ln lx lz'.split();Z=shapely.union_all(zones).difference(shapely.union_all([shapely.Point(p[:2]).buffer(1.5) for p in NEEMS]));shapely.prepare(Z);c=0
    for k in json.load(open(P_+'/tiles.json')):
        ix,iz=map(int,k.split('_'));f=f'{P_}/{k}.bin';b=gzip.decompress(open(f,'rb').read());o=8;D={}
        for n in N: l=struct.unpack_from('<I',b,o)[0];D[n]=b[o+4:o+4+l];o+=4+l
        x,z=[np.frombuffer(D[n],'<i2') for n in('tx','tz')];q=~shapely.contains_xy(Z,ix*1024+512+x/10,iz*1024+512+z/10)
        v=f'{P_}/v/{k}.bin';g=gzip.decompress(open(v,'rb').read());m=struct.unpack_from('<I',g)[0];u=[np.frombuffer(g,'u1',m,8196+i*m) for i in range(5)];vz=np.cumsum(u[0].astype(int)*256+u[1]);vx=u[2].astype(int)*256+u[3];w=~shapely.contains_xy(Z,ix*1024+vx/2+.25,iz*1024+vz/2+.25) # the list the game draws from
        if not w.all(): c+=int((~w).sum());dz=np.diff(vz[w],prepend=0).astype(np.uint16);vx=vx[w];open(v,'wb').write(gzip.compress(struct.pack('<I',int(w.sum()))+g[4:8196]+b''.join(i.astype('u1').tobytes() for i in(dz>>8,dz&255,vx>>8,vx&255,u[4][w])),7,mtime=0))
        if q.all(): continue
        c+=int((~q).sum());D['tx']=x[q].tobytes();D['tz']=z[q].tobytes();D['th']=np.frombuffer(D['th'],'u1')[q].tobytes();open(f,'wb').write(gzip.compress(b[:8]+b''.join(struct.pack('<I',len(D[n]))+D[n] for n in N),9,mtime=0))
    print('trees taken out before the hangouts',c)
def boundary(): # wall lines round both halves of the campus, a little inside the road, open where a street goes through
    rd=shapely.union_all([shapely.LineString(e[8]).buffer(e[6]/2+4.8) for e in E if e[2] in(4,5,6) and shapely.LineString(e[8]).length>3]);th=shapely.union_all([shapely.LineString(e[8]).buffer(e[6]/2+1.0,cap_style=1) for e in E if e[2]<=11 and not(e[2]==4)]);gt=shapely.union_all([shapely.Point(x,z).buffer(r) for x,z,r in GATES]);bl=shapely.union_all([shapely.Polygon(ring(i)) for i in MODELS]+[front(x,z,9.5,-7,14) for n,k,x,z,r in hot(E) if k=='mm']+[shapely.Polygon([(118,372),(150,436),(150,412),(152,408),(140,384),(146,372)])]);O=[] # the last: the open forecourt at the bus stand
    for id,kind in((CAMPUSAREA[0],'stone'),(CAMPUSAREA[1],'fence')):
        g=shapely.Polygon(ring(id)).buffer(0).difference(rd);g=max(shapely.get_parts(g),key=lambda q:q.area).simplify(.7)
        for q in shapely.get_parts(g.exterior.difference(shapely.union_all([th,gt,bl]))): 
            if q.length>4: O.append((q,kind))
    return O
OLD=19 # plaster of the boundary: cracked, patched and streaked in the shader
def farwall(): # the stone wall on the east side of Vinayak Marg from the junction to a little past the wire gate opposite the academic blocks, as in the panoramas. Higher and on a grey plinth ('farh') but for the stretch along the car park at the VIP gate ('farl')
    e=next(e for e in E if e[7]=='Vinayak Marg' and shapely.LineString(e[8]).distance(shapely.Point(156,410))<3);l=shapely.LineString(e[8]);l=max((l.offset_curve(d) for d in(e[6]/2+3.6,-e[6]/2-3.6)),key=lambda q:q.distance(shapely.Point(134,405)));l=shapely.clip_by_rect(l,100,-12,400,421);l=max(shapely.get_parts(l),key=lambda q:q.length)
    c=shapely.union_all([shapely.LineString(q[8]).buffer(q[6]/2+1.2) for q in E if q[2]<=11]+[shapely.Polygon([Nn[k] for k in n]).buffer(1.5) for _,t,n in W if 'building' in t and len(n)>3]);c=c.union(WIREGATE.buffer(1.9));return [(q.simplify(.25),k) for k,a,z in(('farl',-20,8),('farh',8,166),('farl',166,318),('farh',318,430)) for w in shapely.get_parts(l.difference(c)) for q in shapely.get_parts(shapely.clip_by_rect(w,0,a,900,z)) if q.length>3]
WIREGATE=shapely.Point(356.2,8.6)
def wall(pieces,i,cell=(1e9,1e9)):
    def f(lods):
        c=shapely.union_all([p for p,_ in pieces]).centroid;S=Site('Campus wall',c.x,c.y,0,1100,170)
        for l in(0,1):
            b=B(l)
            for p,kind in pieces:
                xy=np.array(p.coords)
                for a,e in zip(xy[:-1],xy[1:]):
                    L=float(np.hypot(*(e-a)))
                    if L<.8: continue
                    if l==0: FENCE.append([round(float(v),1) for v in(*a,*e)])
                    n=max(1,int(round(L/4.6)));w=L/n;u=(e-a)/L;ry=np.degrees(np.arctan2(-u[1],u[0]));k=kind if kind!='stone' or not(a[0]>100 and 110<a[1]<240) else 'show'
                    for j in range(n):
                        q=a+u*(j+.5)*w;y=dem(*q)
                        with b.at(q[0]-S.x,y,q[1]-S.z,ry):
                            if k=='stone': b.box(w,3.0,.42,0,-.7,0,12,tuple(np.random.default_rng(int(abs(q[0])*53+abs(q[1])*29)).random(3)**2));b.box(w,.13,.54,0,2.3,0,CONC,(.42,.385,.33),bottom=True);b.box(.62,3.62,.62,w/2,-.7,0,OLD,PINK);chips(b,w/2,2.92,q);b.box(.74,.10,.74,w/2,2.92,0,CONC,(.33,.30,.26),bottom=True);bars(b,-w/2+.31,w/2-.31,0,2.43,2.86,.15) # colour of the stones: where in the pattern this panel starts, and its tone
                            elif k[:3]=='far':
                                hi=k=='farh';T_=2.42 if hi else 1.62;y1=T_+.56;r=np.random.default_rng(int(abs(q[0])*53+abs(q[1])*29));b.box(w,T_+.7,.42,0,-.7,0,12,tuple(r.random(3)**2));b.box(w,.11,.54,0,T_,0,CONC,(.40,.37,.32),bottom=True);bars(b,-w/2+.31,w/2-.31,0,T_+.13,T_+.52,.30,spear=not b.lod)
                                if hi: b.box(w,1.48,.74,0,-.7,0,OLD,(.36,.335,.29))
                                if j%6==4: # two pillars at a joint in the wall, not quite alike
                                    for s_,d in((-.31,0),(.31,-r.uniform(.05,.35))): b.box(.56,y1+.7+d,.62,w/2+s_,-.7,0,OLD,PINK);b.box(.64,.08,.72,w/2+s_,y1+d,0,CONC,(.33,.30,.26),bottom=True);chips(b,w/2+s_,y1+d,q+s_,.56)
                                else: b.box(.62,y1+.7,.62,w/2,-.7,0,OLD,PINK);b.box(.74,.09,.74,w/2,y1,0,CONC,(.33,.30,.26),bottom=True);chips(b,w/2,y1,q)
                            elif k=='show': b.box(w,1.5,.5,0,-.7,0,OLD,OCH);pillar(b,w/2,0,3.0,1.0,cap=False) if j%2 else None;b.box(1.0,.75,1.0,w/2,-.7,0,PLASTER,OCH) if j%2 else None;bars(b,-w/2,w/2,0,.8,2.7)
                            else: b.box(w,1.35,.42,0,-.7,0,OLD,OCL);b.box(.34,3.2,.34,w/2,-.7,0,STEEL,BLK);b.box(.40,.07,.40,w/2,2.5,0,STEEL,BLK,bottom=True);bars(b,-w/2,w/2,0,.65,2.35,spear=True)
            for x,z,nx,nz,west,young in PITS: # saplings in their guards of wire
                if young and int(x//220)==cell[0] and int(z//220)==cell[1]:
                    with b.at(x-S.x,dem(x,z)+.12,z-S.z,x*31%90):
                        n=6 if b.lod else 12;A=[(np.cos(t)*.40,np.sin(t)*.40) for t in np.arange(n)*2*np.pi/n]
                        for i in range(n):
                            (a0,b0),(a1,b1)=A[i],A[(i+1)%n];b.lod or b.bar((a0,0,b0),(a0,1.55,b0),.012,STEEL,(.05,.11,.07),3)
                            for y in((.75,1.5) if b.lod else (.06,.42,.78,1.14,1.5)): b.bar((a0,y,b0),(a1,y,b1),.012,STEEL,(.05,.11,.07),3)
            lods.append(b)
        return S
    return f
def chips(b,x,top,q,s=.62): # corners knocked off the pillars, down to the brick
    if b.lod: return
    r=np.random.default_rng(int(abs(q[0])*17+abs(q[1])*43))
    for sx in(-1,1):
        for sz in(-1,1):
            if r.random()>.30: continue
            h=r.uniform(.12,.55);y=top-h-.02 if r.random()<.4 else r.uniform(.8,max(.9,top-h-.1));n=5;Y=np.linspace(0,h,n+1);d=np.r_[.004,r.uniform(.035,.13,n-1),.004];e=s/2+.006
            for ax in(0,1):
                P=[((x+sx*(e-k*(1-ax)),y+v,sz*(.316-k*ax)) if 1 else 0) for v,k in zip(Y,d)];C=[(x+sx*e,y+v,sz*.316) for v in Y]
                for i in range(n):
                    T=[[C[i],P[i],P[i+1]],[C[i],P[i+1],C[i+1]]];T=np.array(T,float);m=np.cross(T[0][1]-T[0][0],T[0][2]-T[0][0]);o=np.array([0,0,sz]) if ax==0 else np.array([sx,0,0]);b.tri(T if m@o>0 else T[:,::-1],15,(.25,.09,.05))
def wiregate(lods): # the opening towards the open plot: two leaves of wire net on a pale frame, both standing open
    x,z=355.2,8.8;S=Site('Wire gate',x,z,dem(x,z),420,90)
    for l in(0,1):
        b=B(l)
        with b.at(0,0,0,-69.0):
            for s in(-1,1):
                b.box(.55,2.35,.62,s*2.0,-.3,0,OLD,PINK);b.box(.64,.08,.72,s*2.0,2.05,0,CONC,(.33,.30,.26),bottom=True);chips(b,s*2.0,2.05,(x+s,z))
                with b.at(s*1.7,0,-.1,s*78):
                    for y in(.12,1.0,1.85): b.box(1.6,.045,.045,s*-.8,y,0,STEEL,(.42,.43,.42),bottom=True)
                    for u in(0,-1.6): b.box(.05,1.8,.05,s*u,.1,0,STEEL,(.42,.43,.42))
                    if not l: [b.bar((s*-u,.12,0),(s*-u,1.88,0),.006,STEEL,(.30,.31,.30),3) for u in np.arange(.13,1.55,.13)]
        lods.append(b)
    for s in(-1,1): c,d=np.cos(np.radians(-69)),np.sin(np.radians(-69));S.solid(shapely.box(x+s*2*c-.3,z-s*2*d-.3,x+s*2*c+.3,z-s*2*d+.3),2)
    return S
def blocks(lods): # police barricades where the streets leave the map
    S=Site('Barricades',0,0,0,2400,300);C=shapely.Point(0,0).buffer(1708,128).exterior;Q=[]
    for e in E:
        if e[2]>8: continue
        ln=shapely.LineString(e[8]);x=ln.intersection(C)
        for p in shapely.get_parts(x):
            if p.geom_type!='Point': continue
            s=ln.project(p);a,c=ln.interpolate(max(0,s-2)),ln.interpolate(s+2);t=np.array([c.x-a.x,c.y-a.y]);t/=np.hypot(*t);n=np.array([p.x,p.y])/1708.;t=t if t@n>0 else -t;Q.append((p.x,p.y,t,e[6]))
    for l in(0,1):
        b=B(l)
        for x,z,t,w in Q:
            k=max(1,int(round((w+1.5)/2.3)));u=np.array([-t[1],t[0]])
            for i in range(k):
                q=np.array([x,z])+u*(i-(k-1)/2)*2.3+t*(.25*(i%2))
                with b.at(q[0],dem(*q),q[1],np.degrees(np.arctan2(t[0],t[1]))):
                    [b.box(2.1,.26,.05,0,y,0,PLASTER,((.62,.04,.03) if (j+i)%2 else (.68,.44,.02)),bottom=True) for j,y in enumerate((.35,.68,1.01))];[b.box(.07,1.3,.07,sx,0,0,STEEL,(.5,.36,.03)) for sx in(-1,1)];l or [b.box(.06,.06,1.0,sx,.03,0,STEEL,(.3,.3,.3)) for sx in(-1,1)]
            if l==0: h=u*(k*2.3/2+.2);FENCE.append([round(float(v),1) for v in(x-h[0],z-h[1],x+h[0],z+h[1])])
        lods.append(b)
    print('streets closed at the edge',len(Q));return S
TIN=(.20,.23,.25);TARP=[(.03,.10,.36),(.02,.20,.10),(.30,.06,.28),(.42,.26,.03)];WOOD=(.16,.08,.035)
# ---- furniture and street things for the hangouts; every one stands on y 0 of the frame it is called in
RD,YL,WH,GN,SKIN=(.55,.03,.025),(.80,.50,.02),(.74,.73,.70),(.02,.16,.05),(.42,.22,.10);BEAD=(1.,.62,.12);TURQ=(.02,.36,.38);ORG=(.80,.20,.015)
def two(b,p,q,r,s,mat,col=None,back=None): b.quad(p,q,r,s,mat,col);b.quad(s,r,q,p,mat,col if back is None else back)
def chair(b,x,z,ry=0,col=RD,y=0): # moulded plastic, looks to +z
    if b.lod: return
    with b.at(x,y,z,ry):
        b.box(.44,.04,.42,0,.42,0,PLASTER,col,bottom=True);two(b,(-.21,.46,-.20),(.21,.46,-.20),(.19,.86,-.28),(-.19,.86,-.28),PLASTER,col)
        for sx in(-1,1):
            for sz in(-1,1): b.bar((sx*.24,-.08,sz*.23),(sx*.19,.43,sz*.18),.045,PLASTER,col,3)
            b.box(.045,.03,.40,sx*.22,.63,0,PLASTER,col,bottom=True);b.bar((sx*.22,.44,.18),(sx*.22,.64,.18),.04,PLASTER,col,3)
def table(b,x,z,col=WH,y=0,r=None,ry=0,h=.72):
    with b.at(x,y,z,ry):
        if r: b.cyl(r,.04,0,h,0,PLASTER,col,12);b.disc(r*.98,0,h-.001,0,PLASTER,col,10);b.cyl(.03,h+.1,0,-.1,0,STEEL,BLK,5,cap=False);b.cyl(r*.55,.03,0,.0,0,STEEL,BLK,10)
        else: b.box(.8,.04,.8,0,h,0,PLASTER,col,bottom=True);b.lod or [b.bar((sx*.34,-.08,sz*.34),(sx*.32,h,sz*.32),.05,PLASTER,col,3) for sx in(-1,1) for sz in(-1,1)]
        if not b.lod: b.cyl(.035,.10,.12,h+.04,.05,PLASTER,(.62,.35,.12),6);b.cyl(.035,.19,-.1,h+.04,-.12,GLASS,(.10,.03,.01),6,r1=.02)
def seats(b,x,z,cols,y=0,r=None,n=4,top=WH,rng=np.random.default_rng(5)):
    table(b,x,z,top,y,r)
    for i in range(n): a=i*2*np.pi/n+rng.uniform(-.25,.25);d=rng.uniform(.66,.86);chair(b,x+np.sin(a)*d,z+np.cos(a)*d,np.degrees(a)+180+rng.uniform(-16,16),cols[i%len(cols)],y)
GLS=[(.10,.035,.006),(.02,.09,.03),(.34,.12,.01),(.46,.45,.42),(.05,.10,.30),(.38,.02,.02),(.55,.36,.05),(.015,.015,.015)];LAB=[(.72,.68,.55),(.6,.04,.03),(.7,.45,.03),(.03,.06,.25),(.5,.5,.5)]
def bottles(b,x0,x1,y,z,rng,gap=.105): # a row, brand beside brand
    if b.lod: return
    k=0;x=x0
    while x<x1:
        if k<=0: k=int(rng.integers(3,9));c=GLS[rng.integers(8)];l=LAB[rng.integers(5)];h=rng.uniform(.8,1.12);r=.034 if rng.random()<.7 else .042;cap=LAB[rng.integers(5)]
        for (r0,y0),(r1,y1),q in(((r,0),(r,.06*h),c),((r*1.03,.06*h),(r*1.03,.14*h),l),((r,.14*h),(r*.36,.215*h),c),((r*.38,.215*h),(r*.36,.29*h),cap)): b.lathe([(r0,y+y0),(r1,y+y1)],5,PLASTER,q,x,z,smooth=False)
        x+=gap*(r/.036);k-=1
def shutter(b,x,y,w,h,z,col): # rolled steel shutter in its channels
    n=2 if b.lod else int(h/.11);e=0 if b.lod else .025;Y=np.linspace(0,h,2*n+1);P=np.array([[(s*w/2,y+v,z+e*(i%2)) for s in(-1,1)] for i,v in enumerate(Y)]);b.grid(P,STEEL,col)
    if not b.lod: [b.box(.07,h,.08,x_,y,z+.02,STEEL,(.10,.10,.11)) for x_ in(-w/2,w/2)];b.box(w*.96,.09,.05,0,y+.02,z+.03,STEEL,np.array(col)*.6);b.box(.16,.05,.05,0,y+.35,z+.04,STEEL,(.5,.5,.5))
def shut(b,x,y,w,h,z,col):
    with b.at(x,0,0): shutter(b,0,y,w,h,z,col)
def tank(b,x,y,z,s=1,col=(.02,.02,.022)): # the black water tank on every roof
    [b.box(.14,.3,1.2*s,x+u*s,y,z,PLASTER,(.34,.15,.09)) for u in(-.35,.35)];b.lathe([(r*s,y+.3+v*s) for r,v in((.5,0),(.52,.1),(.5,.2),(.52,.3),(.5,.4),(.52,.5),(.5,.6),(.52,.7),(.48,.86),(.22,1.0),(.2,1.0),(.2,1.08),(.01,1.1))],14,PLASTER,col,x,z)
def ac(b,x,y,z): # outdoor unit, fan to +z
    b.box(.85,.6,.32,x,y,z,PLASTER,(.62,.62,.58),bottom=True)
    if not b.lod: 
        with b.at(x-.12,y+.3,z+.165): a=np.arange(13)/12*2*np.pi;C=np.stack([.23*np.cos(a),.23*np.sin(a),0*a],1);b.tri(np.stack([np.zeros((12,3)),C[:-1],C[1:]],1),STEEL,(.05,.05,.05));[b.box(.46*np.cos(np.arcsin(v/.23)),.012,.01,0,v,.012,PLASTER,(.5,.5,.48)) for v in np.linspace(-.18,.18,6)]
def rope(b,p,q,sag=.5,step=.42,bead=BEAD,r=.045): # string lights from p to q
    p,q=np.array(p,float),np.array(q,float);L=np.linalg.norm(q-p);n=max(3,int(L/step)) if not b.lod else 4;t=np.linspace(0,1,n+1);C=p+(q-p)*t[:,None]-np.c_[0*t,4*sag*t*(1-t),0*t]
    if b.lod: return
    for u,v in zip(C[:-1],C[1:]): b.bar(u,v,.016,PLASTER,(.02,.02,.02),3)
    beads(b,C[1:-1]-[0,.06,0],r,bead)
def beads(b,C,r=.03,col=BEAD): # octahedra
    if b.lod or not len(C): return
    d=np.array([(1,0,0),(0,0,1),(-1,0,0),(0,0,-1)],float)*r;T=[]
    for i in range(4):
        u,v=d[i],d[(i+1)%4]
        for s in(1,-1): t=np.array([0,s*r*1.2,0]);T.append(np.stack([C+u,C+t,C+v] if s<0 else [C+v,C+t,C+u],1))
    b.tri(np.concatenate(T),PLASTER,col)
def tree(b,x,z,h,rng,lit=True,y=0,spread=1.0): # crown of loose leaves round a few boughs, trunk wound with little lamps
    with b.at(x,y,z,rng.uniform(0,360)):
        r=.05+h*.018;f=h*.42;b.lathe([(r*1.5,-.3),(r*1.1,.25),(r*.9,f*.6),(r*.8,f)],8,PLASTER,(.17,.11,.07));K=6 if not b.lod else 4
        for i in range(K):
            a=i*2*np.pi/K+rng.uniform(-.3,.3);d=h*.24*spread*rng.uniform(.75,1.15) if i else 0;c=np.array([np.sin(a)*d,h*(.66 if i else .82)+rng.uniform(-.06,.08)*h,np.cos(a)*d]);b.bar((0,f*.92,0),c,r*.8,PLASTER,(.15,.10,.06),5);lit and beads(b,np.array([0,f*.92,0])+(c-[0,f*.92,0])*np.linspace(.25,1.25,7)[:,None]+rng.normal(0,.09,(7,3)),.04);R=h*.19*rng.uniform(.9,1.2)
            n=88 if not b.lod else 12;v=rng.normal(size=(n,3));v/=np.linalg.norm(v,axis=1)[:,None];v[:,1]*=.75;p=c+v*R*rng.uniform(.45,1.08,(n,1));s=(.175 if not b.lod else .75)*rng.uniform(.8,1.4,(n,1));e=rng.normal(size=(n,3));e-=v*np.sum(e*v,1)[:,None]*.6;e/=np.linalg.norm(e,axis=1)[:,None];g=np.cross(v,e);g/=np.linalg.norm(g,axis=1)[:,None]
            q=[p-e*s,p-g*s*.48,p+e*s,p+g*s*.48];T=np.concatenate([np.stack([q[0],q[1],q[2]],1),np.stack([q[0],q[2],q[3]],1)]);N=np.repeat(np.concatenate([v,v])[:,None],3,1);col=np.array([.045,.105,.022])*rng.uniform(.6,1.5,(n,1))+[.01,0,0];col=np.concatenate([col,col]);b.tri(T,PLASTER,col,N);b.tri(T[:,::-1],PLASTER,col,N)
        if lit: m=int(f*26);t=np.linspace(0,1,m);a=t*f*13;beads(b,np.stack([np.sin(a)*r*1.12,.15+t*(f-.1),np.cos(a)*r*1.12],1),.026)
def pot(b,x,z,rng,y=0,s=1,col=(.36,.12,.055)):
    b.lathe([(.17*s,y-.1),(.17*s,y),(.24*s,y+.36*s),(.27*s,y+.36*s),(.27*s,y+.42*s),(.2*s,y+.42*s)],9,PLASTER,col,x,z);b.disc(.21*s,x,y+.40*s,z,PLASTER,(.06,.035,.02),8)
    n=26 if not b.lod else 6;a=rng.uniform(0,6.28,n);l=rng.uniform(.3,.75,n)*s;u=np.stack([np.sin(a)*l*.55,l*.9,np.cos(a)*l*.55],1);w=np.stack([np.cos(a),0*a,-np.sin(a)],1)*.05*s;o=np.array([x,y+.4*s,z]);T=np.stack([o+u*.25-w,o+u*.6+w*1.6,o+u*[1.25,.95,1.25]],1);c=np.array([.03,.13,.025])*rng.uniform(.7,1.7,(n,1));b.tri(T,PLASTER,c);b.tri(T[:,::-1],PLASTER,c)
def bike(b,x,z,ry,col,y=0): # a commuter motorcycle on its stand, front to +z
    if b.lod: return
    with b.at(x,y,z,ry):
        for zz in(-.64,.64):
            a=np.arange(15)/14*2*np.pi;ringp=lambda r,w:np.stack([0*a+w,.3+r*np.cos(a),zz+r*np.sin(a)],1);b.grid(np.stack([ringp(.30,-.045),ringp(.30,.045)]),PLASTER,(.015,.015,.015))
            for w,f in((-.045,True),(.045,False)): b.grid(np.stack([ringp(.30,w),ringp(.225,w)]),PLASTER,(.02,.02,.02),flip=not f);b.grid(np.stack([ringp(.30,w),ringp(.225,w)]),PLASTER,(.02,.02,.02),flip=f)
            for i in range(5): t=i*np.pi/5;b.bar((0,.3-.23*np.cos(t),zz-.23*np.sin(t)),(0,.3+.23*np.cos(t),zz+.23*np.sin(t)),.022,STEEL,(.5,.5,.5),3)
        b.box(.24,.26,.36,0,.24,.04,STEEL,(.16,.16,.17),bottom=True);b.box(.24,.20,.46,0,.70,.17,PLASTER,col,bottom=True,taper=.05);b.box(.25,.09,.72,0,.72,-.40,PLASTER,(.02,.02,.02),bottom=True,taper=.03);b.box(.16,.16,.44,0,.56,-.42,PLASTER,col,bottom=True);b.bar((0,.72,-.7),(0,.62,-.98),.12,PLASTER,(.03,.03,.03));b.box(.12,.07,.04,0,.72,-.80,PLASTER,(.6,.02,.02),bottom=True)
        for s in(-1,1): b.bar((s*.07,.3,.64),(s*.07,.88,.42),.04,STEEL,(.5,.5,.5));b.bar((s*.02,.93,.42),(s*.36,.98,.30),.03,STEEL,(.03,.03,.03));b.bar((s*.3,.97,.33),(s*.34,1.16,.33),.015,STEEL,(.03,.03,.03),3);b.box(.11,.07,.02,s*.35,1.14,.33,PLASTER,(.04,.04,.04),bottom=True);b.bar((s*.08,.3,-.64),(s*.08,.72,-.42),.03,STEEL,(.4,.4,.4))
        b.box(.17,.17,.12,0,.80,.50,STEEL,(.62,.62,.58),bottom=True);b.bar((.14,.26,.2),(.15,.34,-.78),.07,STEEL,(.5,.5,.5),5);b.box(.10,.04,.5,0,.61,.66,PLASTER,col,bottom=True);b.bar((-.05,.28,0),(-.26,-.05,-.05),.03,STEEL,(.1,.1,.1),3)
def crate(b,x,y,z,col,ry=0):
    with b.at(x,y,z,ry):
        b.box(.40,.24,.30,0,0,0,PLASTER,col)
        if not b.lod: b.lathe([(.001,.241),(.001,.242)],3,PLASTER,col);[b.cyl(.028,.05,-.14+.093*i,.24,-.09+.09*j,PLASTER,(.05,.03,.01),5) for i in range(4) for j in range(3)]
def packets(b,x,y0,y1,z,rng): # strips of crisp packets hung up over a counter
    if b.lod: return
    for y in np.arange(y0,y1,.21): c=[RD,YL,(.03,.12,.5),GN,(.6,.2,.02),(.35,.05,.35)][rng.integers(6)];e=rng.uniform(-.03,.03);two(b,(x-.075,y,z+e),(x+.075,y,z-e),(x+.075,y+.18,z-e),(x-.075,y+.18,z+e),PLASTER,c)
def cooler(b,x,z,col=RD,y=0): # upright fridge with a glass door
    b.box(.72,1.95,.66,x,y,z,PLASTER,col);b.quad((x-.30,y+.25,z+.335),(x+.30,y+.25,z+.335),(x+.30,y+1.55,z+.335),(x-.30,y+1.55,z+.335),PLASTER,(.10,.13,.15))
    if not b.lod: [b.box(.028+.03,.16,.02,x-.24+i*.08,y+.32+j*.3,z+.345,PLASTER,GLS[(i//2+j)%8],bottom=True) for i in range(7) for j in range(4)];b.box(.03,.6,.05,x+.32,y+.7,z+.36,STEEL,(.6,.6,.6),bottom=True)
def gas(b,x,z,y=0): b.lathe([(.15,y),(.16,y+.06),(.16,y+.46),(.09,y+.56),(.05,y+.58),(.05,y+.66)],10,PLASTER,RD,x,z)
def slab(b,w,d,h,x,z,cols,step=.5): # a strip of coloured paving stones
    b.box(w,h,d,x,0,z,PLASTER,cols[0])
    if b.lod: return
    nx,nz=int(round(w/step)),int(round(d/step));sx,sz=w/nx,d/nz;g=.012;I,J=np.meshgrid(np.arange(nx),np.arange(nz),indexing='ij');I,J=I.ravel(),J.ravel();X=x-w/2+I*sx;Z=z-d/2+J*sz;Y=np.full(len(X),h+.012);A,B_,C,D=[np.stack([X+u,Y,Z+v],1) for u,v in((g,sz-g),(sx-g,sz-g),(sx-g,g),(g,g))];c=np.array(cols)[(I+J)%len(cols)]*np.random.default_rng(2).uniform(.82,1.12,(len(X),1));b.tri(np.concatenate([np.stack([A,B_,C],1),np.stack([A,C,D],1)]),PLASTER,np.concatenate([c,c]))
def glazing(b,x0,x1,y0,y1,z,n,col=BLK,g=(.03,.04,.045),t=.06,mid=None): # panes between slim bars
    b.quad((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),GLASS,g)
    if b.lod: return
    [b.box(t,y1-y0,.07,x,y0,z+.03,STEEL,col) for x in np.linspace(x0,x1,n+1)];[b.box(x1-x0,t,.07,(x0+x1)/2,y-t/2,z+.03,STEEL,col,bottom=True) for y in [y0+t/2,y1-t/2]+([mid] if mid else [])]
def balustrade(b,x0,x1,y,z,h=1.0,ax='x'): # glass railing with a steel handrail
    p=(lambda u,v,o=0:(u,v,z+o)) if ax=='x' else (lambda u,v,o=0:(z+o,v,u));n=max(1,int(round((x1-x0)/1.25)));X=np.linspace(x0,x1,n+1)
    for u,v in zip(X[:-1],X[1:]): two(b,p(u+.04,y+.08),p(v-.04,y+.08),p(v-.04,y+h-.06),p(u+.04,y+h-.06),GLASS,(.17,.27,.28))
    b.bar(p(x0,y+h),p(x1,y+h),.055,STEEL,(.62,.62,.62),6);[b.bar(p(u,y),p(u,y+h),.045,STEEL,(.62,.62,.62),4) for u in X]
def letterD(b,x,y,z,h,t,col): # a plain capital D, standing off the wall
    a=np.linspace(-np.pi/2,np.pi/2,3+(0 if b.lod else 14));w=h*.82;o=lambda k:np.r_[[(0+k,k)],np.c_[w*.42+(w*.58-k)*np.cos(a),h/2+(h/2-k)*np.sin(a)],[(0+k,h-k)]];O,I=o(0),o(h*.21);f=lambda P,zz:np.c_[x+P[:,0],y+P[:,1],np.full(len(P),zz)]
    O=np.r_[O,O[:1]];I=np.r_[I,I[:1]];b.grid(np.stack([f(I,z+t),f(O,z+t)]),PLASTER,col,flip=True);b.grid(np.stack([f(O,z),f(O,z+t)]),PLASTER,np.array(col)*.6,flip=True);b.grid(np.stack([f(I,z),f(I,z+t)]),PLASTER,np.array(col)*.6)
def hotspot(n,kind,x,z,r):
    def f(lods):
        e=min((shapely.LineString(e[8]) for e in E if e[2] in(3,4,5,6)),key=lambda l:l.distance(shapely.Point(x,z)));q=e.interpolate(e.project(shapely.Point(x,z)));ry=float(np.degrees(np.arctan2(q.x-x,q.y-z)));S=Site(n,x,z,dem(x,z),700,150);c,s=np.cos(np.radians(ry)),np.sin(np.radians(ry));wd=lambda a,b:(S.x+a*c+b*s,S.z-a*s+b*c);nx,nz=s,c;gy=lambda a,b:dem(*wd(a,b))-S.y
        def solid(w,d,a=0,b=0,h=3): S.solid(shapely.Polygon([wd(a+u,b+v) for u,v in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]),h)
        def sign(txt,a,b,y,w,h): p=wd(a,b);board(p[0],S.y+y,p[1],nx,nz,w,h,txt)
        def stall(b,w=6.4,d=3.6,a=0,tarp=0):
            with b.at(a,0,0):
                for px in(-w/2,0,w/2):
                    for pz,h in((-d/2,2.35),(d/2,2.75)): b.cyl(.045,h,px,0,pz,STEEL,WOOD,5)
                for i in range(int(w/.8)+1): # sheets of tin, none quite level with the next, with their waves
                    px=-w/2-.3+i*.8;y=.03*(i%2);col=np.array(TIN if i%3 else (.30,.17,.09))*rng.uniform(.8,1.15);m=1 if b.lod else 8;U=np.linspace(0,.86,m+1);e_=np.array([.018*(j%2) for j in range(m+1)]);lo=np.c_[px+U,2.32+y+e_,np.full(m+1,-d/2-.4)];hi=np.c_[px+U,2.82+y+e_,np.full(m+1,d/2+.9)];b.grid(np.stack([hi,lo]),STEEL,col);b.grid(np.stack([hi-[0,.02,0],lo-[0,.02,0]]),STEEL,(.10,.10,.10),flip=True)
                b.box(w,2.2,.05,0,.1,-d/2,PLASTER,TARP[tarp],bottom=True);b.box(.05,1.9,d*.9,-w/2,.3,0,PLASTER,TARP[(tarp+1)%4],bottom=True);b.box(w*.62,.92,.7,-w*.12,0,d/2-.5,PLASTER,(.34,.30,.25));b.box(w*.66,.05,.8,-w*.12,.92,d/2-.5,PLASTER,(.45,.42,.38))
                if b.lod: return
                b.box(w*.62,.22,.01,-w*.12,.55,d/2-.145,PLASTER,RD);[b.box(w*.55,.03,.28,-w*.1,h,-d/2+.2,PLASTER,WOOD,bottom=True) for h in(1.0,1.4,1.8)];[bottles(b,-w*.36,w*.16,h+.03,-d/2+.2,rng,.13) for h in(1.0,1.4)]
                for i in range(9): b.cyl(.085,.24,-w*.40+i*.27,.97,d/2-.35,PLASTER,[(.55,.06,.05),(.62,.40,.06),(.55,.50,.42),(.10,.30,.10)][i%4],8);b.cyl(.09,.05,-w*.40+i*.27,1.21,d/2-.35,PLASTER,(.5,.04,.04),8)
                [packets(b,-w*.44+i*.3,1.65,2.45,d/2+.05,rng) for i in range(int(w*.6/.3))]
                b.cyl(.17,.22,w*.13,.97,d/2-.6,STEEL,(.5,.5,.5),10);b.lathe([(.10,.97),(.13,1.05),(.10,1.15),(.03,1.18)],10,STEEL,(.55,.55,.55),w*.19-.6,d/2-.4);b.box(.5,.75,.5,w*.32,0,d/2-.5,STEEL,(.12,.12,.12));b.cyl(.2,.26,w*.32,.75,d/2-.5,STEEL,(.55,.55,.55),10);gas(b,w*.40,d/2-.9);cooler(b,w*.40,-d/2+.45)
                for i in range(3): px=-w*.36+i*2.2;b.box(1.6,.07,.36,px,.42,d/2+1.9,PLASTER,WOOD,bottom=True);[b.box(.07,.42,.3,px+u,0,d/2+1.9,PLASTER,WOOD) for u in(-.65,.65)]
                for i in range(5): px,pz=rng.uniform(-w/2,w/2),d/2+rng.uniform(2.7,3.4);chair(b,px,pz,rng.uniform(120,240),[(.55,.03,.03),(.03,.12,.45)][i%2],gy(a+px,pz))
                rope(b,(-w/2,2.7,d/2+.7),(w/2,2.7,d/2+.7),.22,.35)
        for l in(0,1):
            b=B(l);rng=np.random.default_rng(int(abs(x*7+z)));P=lambda col:(PLASTER,col)
            with b.at(0,0,0,ry):
                if kind=='thadi': stall(b,6.4,3.6,0,0);b.box(4.2,.75,.06,0,2.95,2.75,PLASTER,(.55,.04,.03),bottom=True);bike(b,4.1,1.4,20,RD,gy(4.1,1.4))
            lods.append(b)
        if kind=='thadi': solid(6.6,3.8,0,0,2.6);sign('Baba Ki Thadi',0,2.8,3.32,3.9,.6)
        return S
    return f
import shapely.ops
def ground_things():
    from grounds import CR,plots,BASKET,TENNIS,VOLLEY,BADM,TURF,BOXES,U,V
    from matplotlib.textpath import TextPath;from matplotlib.font_manager import FontProperties
    WHT2=(.80,.79,.76);RED2=(.62,.012,.016)
    def solidtext(b,P,d,col): # a flat outline (x right, y up) as a block of depth d, front at +d/2
        for g in shapely.get_parts(P):
            rings=[np.array(g.exterior.coords)[:-1]]+[np.array(i.coords)[:-1] for i in g.interiors];pts=np.concatenate(rings);T=K.ec.triangulate_float64(pts,np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1,3);A=np.c_[pts,np.full(len(pts),d/2)][T];n=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0])[:,2];A[n<0]=A[n<0][:,::-1];b.tri(A,13,col);B2=A[:,::-1].copy();B2[...,2]=-d/2;b.tri(B2,13,col)
            for k,r in enumerate(rings):
                s=np.sum(r[:,0]*np.roll(r[:,1],-1)-np.roll(r[:,0],-1)*r[:,1]);r=r if (s>0)==(k==0) else r[::-1]
                for p,q in zip(r,np.roll(r,-1,0)): b.quad((p[0],p[1],-d/2),(q[0],q[1],-d/2),(q[0],q[1],d/2),(p[0],p[1],d/2),13,tuple(np.array(col)*.93))
    def text(s,size): # glyphs with their holes, letter by letter
        O=[];x=0
        for ch in s:
            p=[np.array(q) for q in TextPath((0,0),ch,size=size,prop=FontProperties(fname='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf')).to_polygons()];p=sorted([shapely.Polygon(q).buffer(0) for q in p if len(q)>3],key=lambda g:-g.area);g=p[0]
            for h in p[1:]: g=g.difference(h) if g.contains(h.representative_point()) else g.union(h)
            g=g.buffer(size*.016,join_style=2);a,_,c,_=g.bounds;O.append(af.translate(g,x-a,0));x+=c-a+size*.075
        return O,x-size*.075
    def tuft(b,p,n,s_,r,col): # a sprig of two leaves sticking out of the clipped surface
        t=np.cross(n,(r.normal(),r.normal(),r.normal()));t/=np.linalg.norm(t)+1e-6;q=np.array(p)+np.array(n)*s_*r.uniform(.7,1.3)+t*s_*.4;a,c=np.array(p)-t*s_*.55,np.array(p)+t*s_*.55;c2=tuple(np.array(col)*r.uniform(.8,1.7));b.tri([[a,c,q],[c,a,q]],13,c2)
    def shrub(b,x,y,z,s_,c,l,r): # three or four uneven lumps grown into each other, sprigs all over, some in flower
        col=[(.070,.150,.028),(.085,.165,.040),(.055,.125,.030)][c%3];nl=4 if s_>.65 else 3
        for k in range(nl):
            a=k*2.2+c;o=0 if k==0 else s_*.62;R=s_*(1 if k==0 else r.uniform(.55,.78));X,Z=x+np.cos(a)*o,z+np.sin(a)*o;m,nr=(9,5) if not l else (5,3);G=np.zeros((nr+1,m+1,3))
            for i in range(nr+1):
                e=-.25+(np.pi/2+.25)*i/nr;ro,hh=np.cos(e)*R,(np.sin(e)*.95+.32)*R
                for j in range(m+1): t=j%m/m*2*np.pi+c;w=1+(.13*np.sin(t*3+i*1.7+k)+.09*np.sin(t*5+i*2.9+c)) if 0<i<nr else 1;G[i,j]=(X+np.cos(t)*ro*w,y+max(-.08,hh*(2-w)),Z+np.sin(t)*ro*w)
            Nn_=G-np.array((X,y+.15*R,Z));Nn_/=np.linalg.norm(Nn_,axis=2,keepdims=True)+1e-6;b.grid(G,14,col,N=Nn_,flip=True)
            if l: continue
            for q in range(int(26*R/.7)):
                t,e=r.uniform(0,6.28),np.arcsin(r.uniform(.0,1));n=np.array((np.cos(e)*np.cos(t),np.sin(e),np.cos(e)*np.sin(t)));p=(X+n[0]*R*.96,y+(n[1]*.95+.32)*R*.98,Z+n[2]*R*.96);tuft(b,p,n,.10,r,col)
                if c>4 and q%2: [tuft(b,p+n*.05+r.normal(0,.035,3),n,.055,r,[(.42,.03,.17),(.42,.40,.35)][c-5]) for _ in range(3)]
    def hedge(b,P,y,w,h,l,cx=0,cz=0): # a lumpy extrusion along a line
        g=shapely.LineString(P);n=max(2,int(g.length/(.5 if not l else 2.2)));q=np.array([g.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]);closed=np.hypot(*(P[0]-P[-1]))<.01;d=np.gradient(q,axis=0)
        if closed: d[0]=d[-1]=q[1]-q[-2]
        d/=np.hypot(d[:,0],d[:,1])[:,None];nx=np.c_[-d[:,1],d[:,0]];pr=[(-w,0),(-w*1.04,h*.55),(-w*.82,h*.95),(0,h*1.04),(w*.82,h*.95),(w*1.04,h*.55),(w,0)] if not l else [(-w,0),(-w*.9,h),(w*.9,h),(w,0)];r=np.random.default_rng(int(abs(P[0][0])*10)+3)
        G=np.zeros((len(pr),n+1,3))
        for i,(a,t) in enumerate(pr): j=r.uniform(-.05,.05,(n+1,2)) if not l else np.zeros((n+1,2));j[-1]=j[0];p=q+nx*(a+j[:,:1]);G[i]=np.c_[p[:,0],[y(*o)+t*(1+1.2*k)-(.08 if t==0 else 0) for o,k in zip(p,j[:,1])],p[:,1]]
        b.grid(G,14,(.085,.165,.034),flip=True);
        if not l and g.length<60:
            for i in range(int(g.length*5)):
                k=int(r.integers(0,n));f=r.random();u=int(r.integers(1,len(pr)-1));p=G[u,k]*(1-f)+G[u,k+1]*f;sd=pr[u][0]/w;nn_=np.array((nx[k,0]*sd*.8,.25+.75*(1-abs(sd)),nx[k,1]*sd*.8));tuft(b,p,nn_/np.linalg.norm(nn_),.075,r,(.085,.165,.034))
        A,C=G[len(pr)//2 if not l else 1,0],G[len(pr)//2 if not l else 1,-1]
        if not closed:
            for k,sg in((0,1),(-1,-1)):
                for i in range(1,len(pr)-1): t=[G[0,k],G[i,k],G[i+1,k]];b.tri([t if sg>0 else t[::-1]],14,(.08,.16,.034));b.tri([t[::-1] if sg>0 else t],14,(.08,.16,.034))
    def palm(b,x,y,z,h,l,r): # ringed trunk, a crown of arching feathered fronds
        lean=r.uniform(-.25,.25,2);m=7 if not l else 3
        for i in range(m): a,c=i/m,(i+1)/m;b.bar((x+lean[0]*a*a,y+h*a-.2,z+lean[1]*a*a),(x+lean[0]*c*c,y+h*c-.2+.05,z+lean[1]*c*c),.17-.05*a,CONC,(.27,.21,.15),8 if not l else 5)
        tx,ty,tz=x+lean[0],y+h-.15,z+lean[1];F=17 if not l else 9
        for f in range(F):
            an=f*2.39996+r.uniform(-.2,.2);up=1.15-1.35*(f/F)+r.uniform(-.1,.1);L=r.uniform(2.1,2.7)*(.8+.05*h);n=8 if not l else 4;P=[];e=up;p=np.array([tx,ty,tz]);u=np.array([np.cos(an),0,np.sin(an)]);s_=np.array([-np.sin(an),0,np.cos(an)])
            for i in range(n+1): P.append(p.copy());p=p+(u*np.cos(e)+np.array([0,1,0])*np.sin(e))*L/n;e-=.26*8/n*(.7+.6*i/n)
            for i in range(n):
                w0,w1=[.52*np.sin(np.pi*min(1,(.10+.9*q/n)))**.6*(L/2.6) if q<n else .03 for q in(i,i+1)];dr=np.array([0,-.32,0]);k=1 if l else 3
                for sg in(-1,1):
                    for j in range(k): # leaflets with gaps
                        t0,t1=j/k,(j+(1 if l else .62))/k;A=P[i]*(1-t0)+P[i+1]*t0;C=P[i]*(1-t1)+P[i+1]*t1;wa=w0*(1-t0)+w1*t0;tip=(P[i+1]-P[i])*(.9 if not l else .2);D=A+(s_*sg+dr)*wa+tip;E_=C+(s_*sg+dr)*wa*.96+tip*.9;col=(.060+.02*(f%3),.115+.02*(f%3),.022) if f<F*.8 else (.17,.135,.05)
                        b.quad(A,C,E_,D,13,col);b.quad(D,E_,C,A,13,col)
    def green(lods): # hedges and palms, in one piece
        from grounds import hedges,palms;S=Site('Gardens',90,88,dem(90,88),420,110)
        for l in(0,1):
            b=B(l);r=np.random.default_rng(8)
            for P in hedges(Nn,Wd)[:3]: hedge(b,P-[S.x,S.z],lambda x,z:dem(S.x+x,S.z+z)-S.y,.34,.62,l)
            for x,z,h in palms(Nn,Wd): palm(b,x-S.x,dem(x,z)-S.y,z-S.z,h,l,r)
            lods.append(b)
        S.solids+=[[[round(x-S.x+a,1),round(z-S.z+c,1)] for a,c in((-.2,-.2),(.2,-.2),(.2,.2),(-.2,.2))] for x,z,h in palms(Nn,Wd)];S.tops+=[3]*len(palms(Nn,Wd));return S
    def sign(lods): # white letters taller than a man on a dark plinth, the dome behind them
        x,z=106.0,107.4;n=np.array([-.80,-.60]);ry=float(np.degrees(np.arctan2(n[0],n[1])));S=Site('I Love Manipal',x,z,dem(x,z),900,240);t=np.linspace(0,2*np.pi,49)[:-1];heart=shapely.Polygon(np.c_[16*np.sin(t)**3,13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t)]/29.5)
        size=2.62;I,wi=text('I',size);M,wm=text('MANIPAL',size);hw=1.95;tot=wi+hw+wm+.62;x0=-tot/2
        for l in(0,1):
            b=B(l)
            with b.at(0,0,0,ry):
                b.box(tot+1.9,.34,2.5,0,-.14,.25,13,(.030,.030,.033));b.box(tot+1.5,.22,1.9,0,.20,.12,13,(.036,.036,.040));b.box(tot+1.1,.18,1.2,0,.42,0,13,(.042,.042,.046))
                for g in I: solidtext(b,af.translate(g,x0,.60),.42,WHT2)
                solidtext(b,af.translate(af.scale(heart,hw,hw*1.04,origin=(0,0)),x0+wi+.31+hw/2,.60+1.02),.46,RED2)
                for g in M: solidtext(b,af.translate(g,x0+wi+.62+hw,.60),.42,WHT2)
                if not l:
                    rng=np.random.default_rng(4)
                    n_=620;px,pz=rng.uniform(-tot/2-1.4,tot/2+.8,n_),rng.uniform(-2.6,-1.0,n_);b.box(tot+2.3,.24,1.65,-.3,0,-1.8,14,(.055,.115,.024));k=np.sin(px*1.7)+rng.normal(0,.35,n_);heads(b,np.c_[px,rng.uniform(.24,.32,n_),pz],rng.uniform(.055,.085,n_),np.where((k>.3)[:,None],(.78,.235,.010),np.where((k>-.5)[:,None],(.82,.47,.022),(.62,.05,.20))),rng)
                    for i in range(200): tuft(b,(rng.uniform(-tot/2-1.4,tot/2+.8),.24,rng.uniform(-2.6,-1.)),(rng.normal(0,.3),1.,rng.normal(0,.3)),.07,rng,(.060,.130,.026))
            lods.append(b)
        c,s=np.cos(np.radians(ry)),np.sin(np.radians(ry));wd=lambda a,e:(S.x+a*c+e*s,S.z-a*s+e*c);S.solid(shapely.Polygon([wd(a,e) for a,e in((-tot/2-.7,-.9),(tot/2+.7,-.9),(tot/2+.7,.9),(-tot/2-.7,.9))]),2.6);GATES.append((x,z,9));return S
    def cricket(lods): # rope, stumps, sight screens, scoreboard, players' shelters
        cx,cz,R=CR;S=Site('Cricket Ground',cx,cz,dem(cx,cz),900,260);at=lambda x,z:dem(cx+x,cz+z)-S.y
        def solid(x,z,w,d,ry,h): c,s=np.cos(np.radians(ry)),np.sin(np.radians(ry));S.solid(shapely.Polygon([(cx+x+a*c+e*s,cz+z-a*s+e*c) for a,e in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]),h)
        for l in(0,1):
            b=B(l);m=160 if not l else 40;a=np.arange(m)/m*2*np.pi;P=[(np.sin(t)*70,at(np.sin(t)*70,np.cos(t)*70)+.07,np.cos(t)*70) for t in a]
            pass
            for sg in(-1,1):
                y=at(0,sg*10.06)
                if not l:
                    for q in(-.115,0,.115): b.cyl(.022,.72,q,y+.02,sg*10.06,PLASTER,(.70,.52,.27),6)
                    b.box(.25,.02,.03,0,y+.74,sg*10.06,PLASTER,(.62,.44,.22))
                if sg>0: continue
                z=sg*75.2;y=at(0,z)
                with b.at(0,y,z,180 if sg>0 else 0): # sight screen on wheels
                    b.box(9.5,4.4,.10,0,.55,0,PLASTER,(.80,.80,.78),bottom=True)
                    if not l: [b.box(.09,5.0,.09,q,0,-.12,STEEL,(.30,.31,.32)) for q in(-4.5,-1.5,1.5,4.5)];[b.bar((q,3.6,-.15),(q,.1,-1.9),.045,STEEL,(.30,.31,.32)) for q in(-4.5,-1.5,1.5,4.5)];b.box(9.2,.08,.08,0,.12,-1.9,STEEL,(.3,.31,.32))
            from grounds import hedges
            for P in hedges(Nn,Wd)[8:]: hedge(b,P-[cx,cz],lambda x,z:dem(cx+x,cz+z)-S.y,.30,.55,l)
            y=at(74.8,6)
            with b.at(74.8,y,6,-94): # the black scoreboard
                b.box(7.6,4.3,.35,0,1.5,0,STEEL,(.018,.019,.022),bottom=True);[b.box(.18,1.6,.18,q,0,0,STEEL,(.3,.3,.3)) for q in(-3,3)]
                if not l:
                    for r in range(4): b.box(6.4,.03,.02,0,2.2+r*.86,.19,PLASTER,(.35,.35,.33)); 
                    for r in range(4): [b.box(.34,.5,.02,1.2+q*.62,2.36+r*.86,.19,PLASTER,(.62,.45,.08) if r else (.65,.06,.04)) for q in range(3)];[b.box(.9+.3*(r%2),.18,.02,-2.2,2.52+r*.86,.19,PLASTER,(.62,.62,.58))]
            lods.append(b)
        solid(0,-75.2,9.6,.6,0,4.8);solid(74.8,6,7.7,.6,-94,5);return S
    def courts(part): # hoops, nets, posts with lamps, and the wire round the turf
        def f(lods):
            L=[p for p in plots(Nn,W,Wd) if p[7] in(BASKET,TENNIS,VOLLEY,BADM,TURF,BOXES) and part==(0 if p[1]<-200 else 1 if p[1]<20 else 2 if p[1]<300 else 3)];cx,cz=np.mean([p[0] for p in L]),np.mean([p[1] for p in L]);S=Site('Courts',cx,cz,dem(cx,cz),700,190);MET=(.62,.63,.64)
            for l in(0,1):
                b=B(l)
                for x,z,c,s,w,h,r,ty in L:
                    y=dem(x,z)-S.y;ry=float(np.degrees(np.arctan2(-s,c)));host=r>.25;cs=np.cos(np.radians(ry)),np.sin(np.radians(ry));wd=lambda a,e:(x+a*cs[0]+e*cs[1],z-a*cs[1]+e*cs[0])
                    with b.at(x-S.x,y,z-S.z,ry):
                        if ty==BASKET:
                            pc=(.70,.70,.69) if host else (.05,.12,.32)
                            for sg in(-1,1):
                                zz=sg*(h-.15);b.cyl(.09,3.3,0,0,zz,13,pc,8);b.box(.12,.12,1.4,0,3.1,zz-sg*.7,13,pc,bottom=True);b.box(1.8,1.05,.05,0,2.9,zz-sg*1.4,13,(.80,.80,.79),bottom=True)
                                if not l:
                                    for q in(0,.42): b.box(.6,.05,.02,0,3.05+q,zz-sg*1.44,13,(.6,.05,.03))
                                    for q in(-.29,.29): b.box(.05,.45,.02,q,3.05,zz-sg*1.44,13,(.6,.05,.03))
                                    b.lathe([(.23,3.05),(.25,3.065),(.23,3.08)],14,13,(.72,.14,.02),0,zz-sg*1.72)
                                    for q in range(10): a=q*.6283;b.bar((np.cos(a)*.23,3.05,zz-sg*1.72+np.sin(a)*.23),(np.cos(a+.5)*.13,2.62,zz-sg*1.72+np.sin(a+.5)*.13),.012,13,(.75,.75,.74),3)
                                S.solid(shapely.Point(*wd(0,zz)).buffer(.2,2),3)
                            if host and not l: # red benches along the side, as at the hostel court
                                for q in(-6,0,6): b.box(.42,.05,1.7,w+.9,.44,q,13,(.42,.05,.04),bottom=True);b.box(.05,.42,1.7,w+1.12,.50,q,13,(.42,.05,.04),bottom=True);[b.box(.38,.44,.06,w+.9,0,q+u,13,(.75,.75,.73)) for u in(-.7,.7)]
                        elif ty in(TENNIS,VOLLEY,BADM):
                            H,y0,ww={TENNIS:(1.0,0,min(w-.3,5.8)),VOLLEY:(2.4,1.4,w+.3),BADM:(1.55,.79,min(w,3.4))}[ty];[b.cyl(.035,H+.04,q*ww,0,0,13,(.10,.11,.11),6) for q in(-1,1)];b.box(2*ww,.06,.02,0,H-.05,0,13,(.78,.78,.76),bottom=True)
                            if not l: [b.box(2*ww,.010,.010,0,y0+.1+q*.11,0,STEEL,(.07,.05,.04)) for q in range(int((H-y0)/.11))];[b.box(.010,H-y0,.010,-ww+q*.22,y0,0,STEEL,(.07,.05,.04)) for q in range(int(2*ww/.22))]
                        if ty in(TURF,BOXES,TENNIS): # high wire on posts
                            F=5.0 if ty!=TENNIS else 3.2;o=.35 if ty!=TENNIS else 1.2;n1=max(2,round(2*w/4));n2=max(2,round(2*h/4));P=[(-w-o+(2*w+2*o)*i/n1,sg*(h+o)) for i in range(n1+1) for sg in(-1,1)]+[(sg*(w+o),-h-o+(2*h+2*o)*i/n2) for i in range(1,n2) for sg in(-1,1)]
                            for u,v in P: b.cyl(.04,F,u,0,v,STEEL,(.07,.17,.12),6 if not l else 4)
                            for yy in(.05,F/2,F-.03):
                                for sg in(-1,1): b.box(2*w+2*o,.045,.045,0,yy,sg*(h+o),STEEL,(.07,.17,.12));b.box(.045,.045,2*h+2*o,sg*(w+o),yy,0,STEEL,(.07,.17,.12))
                            if not l:
                                G=.42
                                for sg in(-1,1):
                                    for k in range(int(F/G)): b.box(2*w+2*o,.011,.011,0,k*G,sg*(h+o),STEEL,(.05,.10,.075));b.box(.011,.011,2*h+2*o,sg*(w+o),k*G,0,STEEL,(.05,.10,.075))
                                    for k in range(int((2*w+2*o)/G)): b.box(.011,F,.011,-w-o+k*G,0,sg*(h+o),STEEL,(.05,.10,.075))
                                    for k in range(int((2*h+2*o)/G)): b.box(.011,F,.011,sg*(w+o),0,-h-o+k*G,STEEL,(.05,.10,.075))
                            for a,e,d1,d2 in((0,h+o,2*w+2*o,.2),(0,-h-o,2*w+2*o,.2),(w+o,0,.2,2*h+2*o),(-w-o,0,.2,2*h+2*o)): S.solid(shapely.Polygon([wd(a+i*d1/2,e+j*d2/2) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]),F)
                            if ty==TURF:
                                for sg in(-1,1): zz=sg*(h-.7);[b.cyl(.05,2.1,q,0,zz,13,(.8,.8,.8),6) for q in(-1.6,1.6)];b.box(3.3,.1,.1,0,2.05,zz,13,(.8,.8,.8),bottom=True)
                        if ty in(BASKET,TURF,TENNIS,BOXES) and not(ty==BASKET and not host): # lamp masts at two corners
                            for u,v in((w+.6,h+.6),(-w-.6,-h-.6)): b.cyl(.07,8.5,u,0,v,STEEL,(.45,.46,.46),8 if not l else 5);b.box(.9,.1,.5,u-np.sign(u)*.3,8.4,v,STEEL,(.16,.17,.18),bottom=True);b.box(.8,.02,.4,u-np.sign(u)*.3,8.38,v,GLASS,(.8,.8,.75),bottom=True)
                lods.append(b)
            return S
        return f
    HB=[(i,t,np.array([Nn[q] for q in n])) for i,t,n in W if 'building' in t and t.get('building') not in('roof','shed')]
    HB+=[(i,{},np.array(ring(i))) for i in MODELS if i not in{h[0] for h in HB}]
    def shops(lods): # fronts of the shops and cafes in the hostel blocks. Which wall each has is the nearest one to its place on the map
        F=[('CAFE DIALOG',-81,123,(.09,.045,.03),(.70,.55,.35)),('DEV SWEETS AND SNACKS',-166,169,(.55,.04,.05),(.85,.70,.10)),('KEBAB NATION',-41,183,(.07,.07,.075),(.75,.12,.04)),('LETS GO LIVE',-129,203,(.62,.33,.03),(.75,.75,.72)),('McCAIN',-295,-40,(.65,.45,.03),(.05,.05,.05)),('DOHFUL',-190,130,(.60,.22,.03),(.8,.8,.78)),('NEW SHOP',-141,104.6,(.05,.15,.36),(.8,.8,.78)),('CRAZY CHEF',-110,104,(.45,.045,.045),(.8,.8,.78))]
        S=Site('Hostel shops',-170,120,dem(-170,120),500,120);used=[];rng=np.random.default_rng(12);place=[]
        for n,x,z,c1,c2 in F:
            best=None
            for i,t,P in HB:
                if np.hypot(P[:,0]-x,P[:,1]-z).min()>70: continue
                g=shapely.Polygon(P).buffer(0)
                for p,q in zip(P[:-1],P[1:]):
                    Ln=np.hypot(*(q-p))
                    if Ln<7.6: continue
                    for k in np.arange(3.8,Ln-3.79,1.9):
                        m=p+(q-p)*k/Ln;nn=np.array([(q-p)[1],-(q-p)[0]])/Ln
                        if g.contains(shapely.Point(*(m+nn*.6))): nn=-nn
                        e=np.hypot(*(m-(x,z)))
                        if any(np.hypot(*(m-u))<8.2 for u in used) or(best and e>best[0]): continue
                        fr=shapely.LineString([m+nn*1.,m+nn*7])
                        if any(shapely.Polygon(Q).buffer(0).intersects(fr) for _,_,Q in HB if np.hypot(Q[:,0]-m[0],Q[:,1]-m[1]).min()<60) or RDS.distance(shapely.Point(*(m+nn*2.5)))<1.5: continue
                        best=(e,m,nn)
            if best: used.append(best[1]);place.append((n,best[1],best[2],c1,c2));print('shop',n,best[1].round(1),round(best[0],1))
            else: print('no wall for',n)
        for l in(0,1):
            b=B(l)
            for n,m,nn,c1,c2 in place:
                ry=float(np.degrees(np.arctan2(*nn)));y=dem(*(m+nn*1.5))-S.y
                with b.at(m[0]-S.x,y,m[1]-S.z,ry):
                    b.box(7.4,3.7,.36,0,-.4,.18,13,tuple(np.array(c1)*.85));b.box(7.5,.85,.30,0,2.75,.45,13,c1,bottom=True);b.box(7.6,.14,1.1,0,-.10,.75,CONC,(.42,.40,.37))
                    glazing(b,-3.4,1.6,.08,2.62,.40,5);b.box(1.5,2.5,.05,2.6,.06,.39,GLASS,(.05,.06,.07))
                    if l: continue
                    b.box(.05,.5,.05,2.0,.9,.46,STEEL,(.7,.7,.7));[b.box(.9,.6,.02,-2.6+q*1.7,1.0,.43,13,[(.62,.08,.06),(.70,.50,.06),(.08,.30,.42)][(q+len(n))%3]) for q in range(3)];ac(b,3.1,3.65,.3)
                    b.quad((-3.7,2.72,.55),(3.7,2.72,.55),(3.7,2.35,1.9),(-3.7,2.35,1.9),13,c1);b.quad((-3.7,2.35,1.9),(3.7,2.35,1.9),(3.7,2.72,.55),(-3.7,2.72,.55),13,tuple(np.array(c1)*.5));[b.box(.62,.01,1.38,-3.0+q*1.23,2.55,1.22,13,(.78,.77,.73)) for q in()]
                    for q in(-2.3,.6): table(b,q,3.3,r=.38);[chair(b,q+np.sin(a)*.75,3.3+np.cos(a)*.75,float(np.degrees(a))+180,[(.55,.03,.03),(.72,.72,.70),(.03,.12,.40)][(k+len(n))%3]) for k,a in enumerate((.6,2.7,4.7))]
                    pot(b,3.55,.95,rng);pot(b,-3.6,.95,rng)
            lods.append(b)
        for n,m,nn,c1,c2 in place: p=m+nn*.62;board(p[0],dem(*(m+nn*1.5))+3.17,p[1],nn[0],nn[1],6.6,.62,n)
        S.solids+=[];return S
    RDS=shapely.union_all([shapely.LineString(e[8]).buffer(e[6]/2) for e in E if e[2]<=9])
    def rbench(b): # the bench of the hostels: red slats on three pale concrete frames, seat to +z
        PC=(.60,.55,.46);RD=(.40,.045,.032)
        for q in(-.86,0,.86): b.box(.085,.40,.46,q,0,.02,PLASTER,PC,taper=.012);b.bar((q,.36,-.20),(q,.96,-.36),.105,PLASTER,PC,6 if not b.lod else 4)
        for k in range(3): b.box(1.86,.035,.125,0,.40,-.10+k*.155,13,RD,bottom=True);b.box(1.86,.125,.035,0,.50+k*.155,-.205-k*.042,13,RD,bottom=True)
    def b7yard(lods): # the yard of block B7: the low south wing with panels painted on its bays and the caged turf on its roof, two half courts with one hoop each, red benches. Off the satellite picture and a short public film of 2022
        from grounds import B7O;S=Site('B7 Courts',B7O[0],B7O[1],dem(*B7O),700,150);CO=(.66,.17,.085);RE=(.50,.075,.055);WH=(.66,.64,.59);X=20.6;W_=33.2;Z=12.4;D=17.8;c,s_=.9354,-.3535;loc=lambda a,b:(a*c-b*s_,a*s_+b*c);Y=min(dem(B7O[0]+loc(a,b)[0],B7O[1]+loc(a,b)[1]) for a in(4,20,36) for b in(13,29))-S.y
        for l in(0,1):
            b=B(l)
            with b.at(0,0,0,float(np.degrees(np.arctan2(.3535,.9354)))):
                b.box(W_,8.4,D,X,Y-.5,Z+D/2,PLASTER,CO,top=False);b.box(W_,.02,D,X,7.44,Z+D/2,13,(.016,.050,.022))
                n=8;bw=W_/n;G_=[(.035,.10,.26),(.42,.055,.045),(.03,.17,.085),(.45,.24,.03)]
                for sd in(0,1): # north side to the courts, south side behind
                    with b.at(X,0,Z if sd==0 else Z+D,180 if sd==0 else 0):
                        for i in range(n+1): b.box(.62,3.55,.34,-W_/2+i*bw+(.31 if i==0 else -.31 if i==n else 0),0,.17,PLASTER,RE);l or [b.box(.05,3.45,.36,-W_/2+i*bw+(.31 if i==0 else -.31 if i==n else 0)+q,.05,.17,PLASTER,WH) for q in(-.31,.31)]
                        b.box(W_+.2,.50,.62,0,3.55,.31,PLASTER,CO,bottom=True);b.box(W_+.24,.06,.66,0,4.05,.33,PLASTER,WH);b.box(W_+.3,.14,.80,0,6.35,.40,PLASTER,CO,bottom=True);b.box(W_+.1,.07,.16,0,7.88,.03,PLASTER,WH);b.box(W_+.1,.45,.10,0,7.44,.0,PLASTER,CO)
                        for i in range(n):
                            x=-W_/2+(i+.5)*bw;b.box(bw-.75,1.75,.05,x,4.38,.03,GLASS,(.035,.045,.05));l or [b.box(.05,1.75,.09,x+q,4.38,.05,13,(.03,.03,.032)) for q in np.linspace(-(bw-.8)/2,(bw-.8)/2,5)];l or b.box(bw-.75,.05,.09,x,5.25,.05,13,(.03,.03,.032))
                            if sd==0: # a painted panel in every bay: plain sport shapes of our own
                                g=G_[i%4];h=G_[(i+1)%4];b.box(bw-1.0,2.75,.04,x,.35,.03,13,g);L=(bw-1.0)/2
                                if not l:
                                    b.quad((x-L,.35,.056),(x-L+1.1,.35,.056),(x+L,2.4,.056),(x+L,3.1,.056),13,tuple(np.array(h)*.9));o=np.array([x+(-.45 if i%2 else .4),2.05,.062]);a=np.arange(25)/24*2*np.pi;C=o+np.stack([.55*np.cos(a),.55*np.sin(a),0*a],1);b.tri(np.stack([np.repeat(o[None],24,0),C[:-1],C[1:]],1),13,(.62,.24,.05));b.box(1.10,.03,.004,o[0],o[1]-.015,.066,13,(.04,.03,.03));b.box(.03,1.10,.004,o[0],o[1]-.55,.066,13,(.04,.03,.03));[b.box(.10,.9+.25*k,.01,x-.9+k*.32,.45,.06,13,WH) for k in range(3)]
                for u,sg in((X-W_/2,-1),(X+W_/2,1)): b.box(.10,.45,D,u,7.44,Z+D/2,PLASTER,CO);b.box(.16,.07,D,u,7.88,Z+D/2,PLASTER,WH)
                F=4.6;x0,x1,z0,z1=X-W_/2+.25,X+W_/2-.25,Z+.25,Z+D-.25;GR=(.05,.13,.09) # the cage
                for i in range(9):
                    for z in(z0,z1): b.cyl(.04,F,x0+(x1-x0)*i/8,7.44,z,STEEL,GR,6 if not l else 4)
                for i in range(1,4):
                    for x in(x0,x1): b.cyl(.04,F,x,7.44,z0+(z1-z0)*i/4,STEEL,GR,6 if not l else 4)
                for yy in(.6,F/2,F-.03):
                    for z in(z0,z1): b.box(x1-x0,.045,.045,X,7.44+yy,z,STEEL,GR)
                    for x in(x0,x1): b.box(.045,.045,z1-z0,x,7.44+yy,Z+D/2,STEEL,GR)
                if not l:
                    for k in range(1,int(F/.42)): [b.box(x1-x0,.011,.011,X,7.44+k*.42,z,STEEL,(.04,.09,.065)) for z in(z0,z1)];[b.box(.011,.011,z1-z0,x,7.44+k*.42,Z+D/2,STEEL,(.04,.09,.065)) for x in(x0,x1)]
                    for k in range(1,int((x1-x0)/.42)): [b.box(.011,F,.011,x0+k*.42,7.44,z,STEEL,(.04,.09,.065)) for z in(z0,z1)]
                    for k in range(1,int((z1-z0)/.42)): [b.box(.011,F,.011,x,7.44,z0+k*.42,STEEL,(.04,.09,.065)) for x in(x0,x1)]
                for x in(x0+.5,x1-.5): b.box(.7,.12,.35,x,7.44+F+.1,z0,STEEL,(.10,.10,.11),bottom=True)
                for q in(1.9,20.5): # hoops
                    zb=1.35+6.35;y=dem(B7O[0]+loc(q,zb+.9)[0],B7O[1]+loc(q,zb+.9)[1])-S.y;PG=(.30,.31,.33)
                    with b.at(q,y,zb):
                        b.box(.16,3.2,.16,0,0,.95,13,PG);b.box(.12,.12,2.0,0,3.10,-.10,13,PG,bottom=True);b.bar((0,2.3,.95),(0,3.1,-.2),.08,13,PG,4);b.box(1.8,1.05,.045,0,2.9,-1.2,13,(.76,.76,.74),bottom=True)
                        if not l:
                            for u in(0,.42): b.box(.6,.05,.012,0,3.05+u,-1.23,13,(.05,.05,.055))
                            for u in(-.29,.29): b.box(.05,.45,.012,u,3.05,-1.23,13,(.05,.05,.055))
                            for u in(0,1.0): b.box(1.8,.05,.012,0,2.9+u,-1.23,13,(.5,.05,.04))
                            b.box(.10,.03,.18,0,3.03,-1.29,13,(.60,.12,.02),bottom=True);b.lathe([(.225,3.04),(.245,3.055),(.225,3.07)],16,13,(.66,.12,.02),0,-1.575)
                            for u in range(12): a=u*.5236;b.bar((np.cos(a)*.225,3.05,-1.575+np.sin(a)*.225),(np.cos(a+.5)*.13,2.62,-1.575+np.sin(a+.5)*.13),.011,13,(.70,.70,.68),3);b.bar((np.cos(a)*.225,3.05,-1.575+np.sin(a)*.225),(np.cos(a-.5)*.13,2.62,-1.575+np.sin(a-.5)*.13),.011,13,(.70,.70,.68),3)
                    S.solid(shapely.Polygon([np.array(loc(q+i*.12,zb+.95+j*.12))+B7O for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]),3)
                for q in(22.4,24.6,26.8,29.0): # benches on the far side, looking over the court
                    y=dem(B7O[0]+loc(q,-8.6)[0],B7O[1]+loc(q,-8.6)[1])-S.y
                    with b.at(q,y,-8.6): rbench(b)
            lods.append(b)
        S.solids=S.solids[:2];S.tops=S.tops[:2];lo2=lambda a,b_:np.array(loc(a,b_))+B7O
        S.solid(shapely.Polygon([lo2(a,b_) for a,b_ in((X-W_/2,Z-.35),(X+W_/2,Z-.35),(X+W_/2,Z+D+.35),(X-W_/2,Z+D+.35))]),8);S.solid(shapely.Polygon([lo2(a,b_) for a,b_ in((21.4,-9.0),(30,-9.0),(30,-8.3),(21.4,-8.3))]),.9);return S
    def joggers(lods): # Joggers Park behind the girls' hostels: a narrow way round three lawns, rounded kerb blocks four teal, four white, a bank of pitched stone under a wire fence, red benches, green bins. Off the satellite picture and four public photographs
        from grounds import B7O;c,s_=.9354,-.3535;P0=(138.5,261.);loc=lambda a,b:((a-P0[0])*c-(b-P0[1])*s_,(a-P0[0])*s_+(b-P0[1])*c);O=B7O+np.array([P0[0]*c-P0[1]*s_,P0[0]*s_+P0[1]*c]);S=Site('Joggers Park',O[0],O[1],dem(*O),600,95);off=O-np.array([S.x,S.z]);gy=lambda a,b:dem(O[0]+loc(a,b)[0],O[1]+loc(a,b)[1])-S.y;pt=lambda a,b,h:(loc(a,b)[0]+off[0],gy(a,b)+h,loc(a,b)[1]+off[1]);rng=np.random.default_rng(21)
        HS=shapely.union_all([shapely.Polygon(Q).buffer(.5) for _,_,Q in HB if len(Q)>3]);free=lambda a,b:not HS.contains(shapely.Point(O[0]+loc(a,b)[0],O[1]+loc(a,b)[1]))
        TE=(.010,.165,.180);WT=(.60,.57,.575);WAY=(.27,.245,.215);U0,U1,V0,V1=78.6,197.9,248.3,273.5 # outer kerb line
        KL=[((U0+3,V1),(U1-3,V1)),((U1-3,V1),(U1,V1-3)),((U1,V1-3),(U1,V0+3)),((U1,V0+3),(U1-3,V0)),((U1-3,V0),(U0+3,V0)),((U0+3,V0),(U0,V0+3)),((U0,V0+3),(U0,V1-3)),((U0,V1-3),(U0+3,V1))]+[((u,251.2),(u,270.6)) for u in(120.55,122.95,153.35,155.75)]
        for l in(0,1):
            b=B(l)
            def strip(a0,a1,v0,v1,col,h=.045,st=2.): # a ribbon laid on the ground
                n=max(1,int(np.hypot(a1[0]-a0[0],a1[1]-a0[1])/(st if not l else 6)));A=np.linspace(a0,a1,n+1);d=np.array(a1)-a0;d=d/np.hypot(*d);nn=np.array((-d[1],d[0]))
                for i in range(n):
                    p,q=A[i],A[i+1]
                    if not free(*((p+q)/2)): continue
                    a_,b_,c_,d_2=[pt(*(m+nn*w),h) for m,w in((p,v0),(q,v0),(q,v1),(p,v1))];b.quad(a_,d_2,c_,b_,PLASTER,tuple(np.array(col)*rng.uniform(.92,1.07)))
            strip((U0,272.6),(U1,272.6),-.95,.95,WAY);strip((U0,249.2),(U1,249.2),-.95,.95,WAY);strip((79.5,249),(79.5,273),-.95,.95,WAY);strip((197.0,249),(197.0,273),-.95,.95,WAY)
            for u in(121.75,154.55): strip((u,249.5),(u,272.4),-1.1,1.1,WAY)
            for a,e in((80.5,120.3),(123.2,153.1),(156,196)): # flat concrete edge along the grass, its top painted white
                strip((a+1,271.75),(e-1,271.75),-.07,.07,(.52,.50,.48),.10);strip((a+1,250.1),(e-1,250.1),-.07,.07,(.52,.50,.48),.10)
            for (a0,a1) in KL:
                a0,a1=np.array(a0,float),np.array(a1,float);Ln=np.hypot(*(a1-a0));d=(a1-a0)/Ln;ang=float(np.degrees(np.arctan2(-(d[0]*s_+d[1]*c),d[0]*c-d[1]*s_)));st=.42 if not l else 1.68
                for i in range(int(Ln/st)):
                    m=a0+d*(i+.5)*st
                    if not free(*m) or(a0[0]!=a1[0] and abs(d[1])<.1 and any(abs(m[0]-u)<1.0 for u in()) ): continue
                    te=(i//4)%2==0 if not l else i%2==0;w=rng.random();co=np.array(TE)*rng.uniform(.8,1.25) if te else np.array(WT)*(rng.uniform(.75,1.05) if w<.62 else rng.uniform(.30,.55));x,y,z=pt(*m,0)
                    with b.at(x,y,z,ang):
                        if l: b.box(st,.20,.20,0,-.02,0,PLASTER,tuple(co))
                        else:
                            pr=[(-.11,-.05),(-.11,.13),(-.075,.195),(0,.22),(.075,.195),(.11,.13),(.11,-.05)];h=st/2-.008
                            for (z0,y0),(z1,y1) in zip(pr[:-1],pr[1:]): b.quad((-h,y1,z1),(-h,y0,z0),(h,y0,z0),(h,y1,z1),PLASTER,tuple(co)) if False else b.quad((h,y0,z0),(-h,y0,z0),(-h,y1,z1),(h,y1,z1),PLASTER,tuple(co))
            # the bank: rough stones pitched on the slope, fallen leaves on its crown, a wire fence above
            A=np.arange(82,196.1,3.)
            for p,q in zip(A[:-1],A[1:]):
                k=(rng.uniform(.2,.9),rng.uniform(.2,.9),rng.uniform(.15,.45));T=[pt(p,275.9,-.1),pt(q,275.9,-.1),pt(q,277.3,1.45),pt(p,277.3,1.45),pt(q,278.1,1.5),pt(p,278.1,1.5),pt(q,280.2,-.1),pt(p,280.2,-.1)];b.quad(T[1],T[0],T[3],T[2],12,k);b.quad(T[2],T[3],T[5],T[4],PLASTER,(.17,.105,.065));b.quad(T[4],T[5],T[7],T[6],PLASTER,(.24,.175,.115))
                x,y,z=pt(p,277.7,1.4);b.cyl(.04,1.9,x,y,z,STEEL,(.025,.025,.028),6 if not l else 4)
                e=np.array(pt(q,277.7,1.4));o=np.array((x,y,z))
                for h in(.12,1.85): b.bar(o+[0,h,0],e+[0,h,0],.03,STEEL,(.05,.05,.05),3)
                if not l: # diamonds of the wire
                    for u in np.arange(-1.75,3.0,.25):
                        for sg in(0,1):
                            f0,f1=u/3,(u+1.73)/3;g0,g1=max(f0,0),min(f1,1)
                            if g1-g0<.02: continue
                            h0,h1=.12+(g0-f0)*3,.12+(g1-f0)*3;h0,h1=(h0,h1) if sg==0 else(1.97-h0,1.97-h1);b.bar(o+(e-o)*g0+[0,h0,0],o+(e-o)*g1+[0,h1,0],.007,STEEL,(.10,.10,.10),3)
            BE=[(a,274.45,180) for a in(88,100,113,127,136,147,161,174,188)]+[(a,247.4,0) for a in(128,146,162,178)]
            for a,v,ry in BE:
                if not free(a,v): continue
                with b.at(*pt(a,v,0),20.7+ry): rbench(b)
                if not l: S.solid(shapely.Polygon([np.array(loc(a+i,v+j))+O for i,j in((-.95,-.35),(.95,-.35),(.95,.35),(-.95,.35))]),.9)
            for a,v in((94,274.6),(131.5,274.6),(168,274.6),(152,247.3)): # bins: green, domed lid, on a black stand
                with b.at(*pt(a,v,0),20.7+180):
                    G=(.012,.22,.155);b.box(.42,.62,.36,0,.22,0,13,G,taper=-.03,bottom=True);b.box(.52,.05,.46,0,.84,0,13,tuple(np.array(G)*.8));[b.box(.03,.90,.03,q,0,0,STEEL,(.03,.03,.03)) for q in(-.29,.29)];b.box(.62,.03,.05,0,.80,0,STEEL,(.03,.03,.03))
                    t=np.linspace(0,np.pi,9 if not l else 5);y_,z_=.89+.24*np.sin(t),.21*np.cos(t)
                    for i in range(len(t)-1): b.quad((.24,y_[i],z_[i]),(-.24,y_[i],z_[i]) ,(-.24,y_[i+1],z_[i+1]),(.24,y_[i+1],z_[i+1]),13,G) if False else b.quad((-.24,y_[i],z_[i]),(.24,y_[i],z_[i]),(.24,y_[i+1],z_[i+1]),(-.24,y_[i+1],z_[i+1]),13,G)
                    for sx in(-1,1): o=[sx*.24,.89,0];b.tri([[o,[sx*.24,y_[i],z_[i]],[sx*.24,y_[i+1],z_[i+1]]] if sx>0 else [o,[sx*.24,y_[i+1],z_[i+1]],[sx*.24,y_[i],z_[i]]] for i in range(len(t)-1)],13,tuple(np.array(G)*.35))
            lods.append(b)
        S.solid(shapely.Polygon([np.array(loc(a,v))+O for a,v in((82,276.1),(196,276.1),(196,279.6),(82,279.6))]),1.5);return S
    def busstand(lods): # the corner of Manipal University Road and Vinayak Marg from the street panoramas of April 2026: the bus shelter on four orange posts, benches, the railing, and the ochre house with five arches behind
        t=np.array((13.2,-22.3));t/=np.hypot(*t);n=np.array((t[1],-t[0]));n=n if n@(-1,0)>0 else -n;A0=np.array((156.,410.6));S=Site('Bus Stand',151,404,dem(151,404),900,170);OR=(.62,.245,.035);WHB=(.66,.63,.60);ry=float(np.degrees(np.arctan2(-n[0],-n[1]))) # +z looks at the street
        P=lambda a,b_:A0+t*a+n*b_;Y=lambda p:dem(*p)-S.y;ho=P(17.2,13.6)
        for l in(0,1):
            b=B(l);p=P(0,5.75)
            with b.at(p[0]-S.x,Y(p)+.14,p[1]-S.z,ry):
                for x in(-1.95,1.95):
                    for z in(-1.05,1.05): b.box(.09,2.5,.09,x,-.2,z,13,OR)
                b.box(4.5,.10,2.7,0,2.34,0,13,OR,bottom=True);b.box(4.2,.46,.05,0,2.44,1.18,13,WHB,bottom=True);b.box(.05,.46,2.4,2.1,2.44,0,13,WHB,bottom=True);b.box(.05,.46,2.4,-2.1,2.44,0,13,WHB,bottom=True);b.box(4.2,.46,.05,0,2.44,-1.18,13,WHB,bottom=True);b.box(4.6,.05,2.8,0,2.90,0,13,tuple(np.array(OR)*.9))
                for x in(-.98,.98):
                    with b.at(x,.05,-.55): rbench(b)
            for a in(4.6,8.4,14.5,20.5,27): # more benches under the trees
                p=P(a,6.3)
                with b.at(p[0]-S.x,Y(p)+.14,p[1]-S.z,ry): rbench(b)
            for a in np.arange(-10,-2.4,1.9): # the pipe railing round the tip of the island
                p,q=P(a,7.6),P(a+1.9,7.6);u=np.array((p[0]-S.x,Y(p),p[1]-S.z));v=np.array((q[0]-S.x,Y(q),q[1]-S.z));b.cyl(.03,.95,*u,STEEL,(.42,.42,.41),6);[b.bar(u+[0,h,0],v+[0,h,0],.04,STEEL,(.42,.42,.41),4) for h in(.5,.93)]
            with b.at(ho[0]-S.x,min(Y(ho+t*i*8+n*j*5) for i in(-1,1) for j in(-1,1)),ho[1]-S.z,ry+180): # the house, arches to the other road
                OC=(.56,.265,.045);w,d,h=17.4,11.,4.1;k=5;aw=13.2/k
                b.box(w,.55,d,0,-.4,0,CONC,(.36,.31,.26));b.box(w,h,d-2.4,0,.1,-1.2,PLASTER,OC,top=False);b.box(4.2,h,2.4,-w/2+2.1,.1,d/2-1.2,PLASTER,OC,top=False)
                for i in range(k): panel(b,aw,h,aw-.62,1.55,(aw-.62)/2,.4,PLASTER,OC,-w/2+4.2+(i+.5)*aw,.1,d/2,back=PLASTER,bcol=(.30,.14,.03),kind='round',n=12)
                b.quad((w/2,.1,d/2),(w/2,.1,d/2-2.4),(w/2,.1+h,d/2-2.4),(w/2,.1+h,d/2),PLASTER,OC);b.box(w-.3,.05,d-.3,0,h-.25,0,CONC,(.36,.34,.31))
                b.box(1.5,1.15,.05,-w/2+2.2,1.15,d/2+.01,13,(.62,.60,.56));b.box(1.3,.95,.05,-w/2+2.2,1.25,d/2+.04,GLASS,(.05,.075,.08))
                for x in(-2.6,.6,3.8,7.2):
                    with b.at(x,-.35,d/2+1.3): rbench(b)
            for a,b_ in((3.,18.),(6.,18.6),(9.,18.2)): # striped barriers before the forecourt
                p=P(a,b_)
                with b.at(p[0]-S.x,Y(p),p[1]-S.z,ry+180+a*3):
                    for x in(-.85,.85): b.bar((x,0,-.32),(x,1.0,0),.05,13,(.62,.60,.57),4);b.bar((x,0,.32),(x,1.0,0),.05,13,(.62,.60,.57),4)
                    [b.box(.36,.16,.05,-.72+q*.36,.92,0,13,(.55,.04,.03) if q%2 else(.66,.64,.60),bottom=True) for q in range(5)];b.box(1.5,.5,.03,0,.36,0,13,(.66,.45,.03) if a<8 else(.55,.05,.035),bottom=True)
            lods.append(b)
        p=P(0,5.75);y=dem(*p)+.14+2.67;f=p-n*1.215;g=p-t*2.135
        for (x,z),m,w_,nm in((f-t*.62,-n,2.75,'MANIPAL UNIVERSITY JAIPUR'),(f+t*1.45,-n,1.15,'BUS STOP'),(g+n*.35,-t,1.55,'MANIPAL UNIVERSITY JAIPUR'),(g-n*.8,-t,.72,'BUS STOP')): board(x,y,z,m[0],m[1],w_,.40,nm)
        for x in(-1.95,1.95): S.solid(shapely.Point(*(p+t*x+n*0)).buffer(.2,2),2.5)
        S.solid(shapely.Polygon([ho+t*i*8.7+n*j*5.5 for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]),4.2);return S
    def campuslife(lods): # benches, bins and lamps on the paths of the hostels, planters on the plazas, the red pyramid roof by the pool, white tents and a wet reservoir fence
        S=Site('Hostel garden',-140,170,dem(-140,170),600,130);r=np.random.default_rng(3);from grounds import BVD,PARKS;d=BVD[1]-BVD[0];Ln=np.hypot(*d);d=d/Ln;nn=np.array((-d[1],d[0]));at=lambda x,z:dem(x,z)-S.y
        ben=[(BVD[0]+d*s+nn*sg*8.6,sg) for s in np.arange(10,Ln-6,13) for sg in(-1,1)];ben=[(p,sg) for p,sg in ben if RDS.distance(shapely.Point(*p))>.6];lam=[p for p,_ in ben][::3];from grounds import hedges
        for l in(0,1):
            b=B(l)
            for P in hedges(Nn,Wd)[3:3+len(PARKS)]: hedge(b,P-[S.x,S.z],lambda x,z:dem(S.x+x,S.z+z)-S.y,.30,.52,l)
            for x,z,w,h,ry0 in(): # a tiled pyramid; the one by the old pool is the canopy of ghs.py
                with b.at(x-S.x,at(x,z),z-S.z,ry0):
                    y=5.2;a,c=w/2,h/2;Q=[(-a,y,c),(a,y,c),(a,y,-c),(-a,y,-c)];T=(0,y+3.4,0)
                    for i in range(4): b.tri([[Q[i],Q[(i+1)%4],T]],13,(.50,.075,.045));b.tri([[Q[(i+1)%4],Q[i],T]],PLASTER,(.35,.30,.26))
                    [b.box(.4,5.2,.4,sx*(a-.6),0,sz*(c-.6),PLASTER,OCH) for sx in(-1,1) for sz in(-1,1)]
            if not l:
                for p,sg in ben:
                    with b.at(p[0]-S.x,at(*p),p[1]-S.z,float(np.degrees(np.arctan2(*(-nn*sg))))): rbench(b)
                    q=p+d*1.5
                    if r.random()<.5: b.cyl(.2,.7,q[0]-S.x,at(*q)+.12,q[1]-S.z,13,(.05,.25,.10),10)
            for p in lam: q=p+d*3;b.cyl(.05,3.6,q[0]-S.x,at(*q),q[1]-S.z,STEEL,(.06,.06,.065),7);b.lathe([(.05,3.6),(.17,3.75),(.17,4.0),(.03,4.12)],8,GLASS,(.75,.74,.68),q[0]-S.x,q[1]-S.z) if False else b.cyl(.15,.32,q[0]-S.x,at(*q)+3.6,q[1]-S.z,13,(.78,.77,.70),8)
            lods.append(b)
        return S
    def heads(b,p,rad,col,r): # flower heads all at once: two ruffled whorls each, the upper one turned and paler. p (n,3), rad (n,), col (n,3)
        n=len(p);t0=r.uniform(0,6.28,n);tl=r.normal(0,.22,(n,2))
        for R_,h,dy,m,sh in((1.,.42,0.,6,.80),(.62,.55,.34,5,1.12)):
            t=t0[:,None]+np.arange(m)/m*2*np.pi+(.5 if m==5 else 0);w=rad[:,None]*R_*r.uniform(.86,1.12,(n,m));X,Z=np.sin(t)*w,np.cos(t)*w;rim=np.stack([p[:,:1]+X,p[:,1:2]+dy*rad[:,None]+X*tl[:,:1]+Z*tl[:,1:],p[:,2:]+Z],2);top=p+np.c_[0*rad,(dy+h)*rad,0*rad];nx_=np.roll(rim,-1,1);T=np.stack([np.repeat(top[:,None],m,1),rim,nx_],2)
            up=np.array((0,1.,0));N=np.stack([np.broadcast_to(up,T[:,:,0].shape),rim-p[:,None]+up*.5*rad[:,None,None],nx_-p[:,None]+up*.5*rad[:,None,None]],2);C=np.repeat((col*sh)[:,None],m,1).reshape(-1,3);b.tri(T.reshape(-1,3,3),14,C,N.reshape(-1,3,3))
    def marigolds(b,R,y0,l,seed): # a round bed: low leafy mound, marigolds in drifts of orange and yellow, clipped shrubs in the middle
        r=np.random.default_rng(seed);H=lambda q:.20+.10*np.cos(np.clip(q/R,0,1)*1.45);m=20 if not l else 10;a=np.arange(m+1)/m*2*np.pi;rings=(1.,.93,.7,.4,.01) if not l else(1.,.9,.01);w=1+.05*np.sin(a*5+seed)
        G=np.stack([np.c_[np.sin(a)*R*k*w,np.full(m+1,y0-.04 if k==1. else y0+H(R*k)-.05),np.cos(a)*R*k*w] for k in rings]);c0=np.array((.055,.115,.024));cl=np.repeat(np.repeat(c0[None,None],len(rings)-1,0),m,1)
        if l: cl=np.stack([np.repeat((c0*.6+k*.4)[None],m,0) for k in(np.array((.62,.22,.015)),np.array((.60,.33,.02)))])
        b.grid(G,14,cl)
        if l: b.lathe([(R*.36,y0+.1),(R*.40,y0+.42),(R*.22,y0+.66),(.01,y0+.70)],7,14,(.07,.15,.03));return
        for i in range(9): t=i*2.4;shrub(b,np.cos(t)*R*.27*(i>0)*(1+(i%2)*.2),y0+.12,np.sin(t)*R*.27*(i>0)*(1+(i%2)*.2),r.uniform(.30,.40),i%3,1,r)
        n=int(112*R*R);q=np.sqrt(r.uniform(.17,.98,n))*R;t=r.uniform(0,6.283,n);p=np.c_[np.cos(t)*q,y0+H(q)+r.uniform(-.01,.05,n),np.sin(t)*q];k=q/R+.10*np.sin(t*3+seed)+r.normal(0,.05,n);C=np.where((k>.80)[:,None],(.78,.235,.010),np.where((k>.62)[:,None],(.82,.47,.022),(.70,.150,.010)))*r.uniform(.78,1.12,(n,1));heads(b,p,r.uniform(.055,.088,n),C,r)
        for i in range(int(26*R*R)): # leaves between and over the heads
            t,q=r.uniform(0,6.283),np.sqrt(r.uniform(.15,1))*R;tuft(b,(np.cos(t)*q,y0+H(q)-.01,np.sin(t)*q),(r.normal(0,.3),1.,r.normal(0,.3)),.075,r,(.060,.130,.026))
    def planters(lods):
        S=Site('Plazas',195,95,dem(195,95),600,120);at=lambda x,z:dem(x,z)-S.y
        for l in(0,1):
            b=B(l)
            for x,z,rr in((194,56,2.5),(185,60,2.5),(176,63,2.5),(232.6,175.4,2.6)): # round planters with marigolds
                with b.at(x-S.x,at(x,z),z-S.z):
                    b.lathe([(rr-.05,0),(rr-.05,.33),(rr,.33),(rr,.43),(rr-.26,.43),(rr-.26,.28)],28 if not l else 12,CONC,(.42,.375,.32),0,0,smooth=False)
                    marigolds(b,rr-.26,.33,l,int(x*7+z*3))
            lods.append(b)
        S.solids+=[[[round(x-S.x+np.cos(a)*q,1),round(z-S.z+np.sin(a)*q,1)] for a in np.arange(8)*np.pi/4] for x,z,q in((194,56,2.5),(185,60,2.5),(176,63,2.5),(220,176.5,2.6),(221.5,190.5,2.6))];S.tops+=[.5]*5;return S
    def groundside(lods): # round the ground: floodlight masts, red benches at the hedge, a white pagoda tent on two sides, flags
        from grounds import CR;cx,cz,_=CR;S=Site('Ground Side',cx,cz,dem(cx,cz),1000,170);at=lambda x,z:dem(cx+x,cz+z)-S.y
        for l in(0,1):
            b=B(l)
            for a in(.35,2.5,3.9,5.5): # masts with a rack of lamps, turned to the middle
                x,z=np.cos(a)*85.5,np.sin(a)*85.5;y=at(x,z)
                with b.at(x,y,z,float(np.degrees(np.arctan2(-x,-z)))):
                    b.lathe([(.26,0),(.22,8),(.13,22)],8 if not l else 5,STEEL,(.42,.43,.44),0,0);[b.box(3.4,.12,.12,0,20.6+q*1.0,.18,STEEL,(.30,.31,.32),bottom=True) for q in(0,1)];[b.box(.62,.62,.22,(k-1.5)*.95,20.4+q*1.0,.34,STEEL,(.55,.56,.57),bottom=True) for k in range(4) for q in(0,1)];[b.quad(((k-1.5)*.95-.27,20.45+q,.46),((k-1.5)*.95+.27,20.45+q,.46),((k-1.5)*.95+.27,20.97+q,.46),((k-1.5)*.95-.27,20.97+q,.46),GLASS,(.75,.76,.74)) for k in range(4) for q in(0,1)]
                S.solid(shapely.Point(cx+x,cz+z).buffer(.35,2),6)
            for a in(2.62,5.95):
                x,z=np.cos(a)*74.8,np.sin(a)*74.8;y=at(x,z)
                with b.at(x,y,z,float(np.degrees(np.arctan2(-x,-z)))):
                    c=2.6;[b.cyl(.05,2.5,sx*c,0,sz*c,STEEL,(.75,.75,.74),6) for sx in(-1,1) for sz in(-1,1)];V_=[(-c-.1,2.5,c+.1),(c+.1,2.5,c+.1),(c+.1,2.5,-c-.1),(-c-.1,2.5,-c-.1)]
                    for i in range(4):
                        p,q=np.array(V_[i]),np.array(V_[(i+1)%4]);pr=[(1,0),(.55,.75),(.22,1.7),(.03,2.9)]
                        for (r0,h0),(r1,h1) in zip(pr,pr[1:]): f=lambda v,r_,h_:(v[0]*r_,2.5+h_,v[2]*r_);b.quad(f(p,r0,h0),f(q,r0,h0),f(q,r1,h1),f(p,r1,h1),13,(.80,.80,.78));b.quad(f(p,r1,h1),f(q,r1,h1),f(q,r0,h0),f(p,r0,h0),13,(.5,.5,.49))
                        b.quad(p-[0,.35,0],q-[0,.35,0],q,p,13,(.78,.78,.76));i==2 and [b.quad(p-[0,2.5,0],q-[0,2.5,0],q,p,13,(.72,.72,.70)),b.quad(q-[0,2.5,0],p-[0,2.5,0],p,q,13,(.6,.6,.58))]
            if not l:
                for k in range(44): # benches just inside the hedge
                    a=k/44*2*np.pi+.05
                    if abs((a-1.16+np.pi)%(2*np.pi)-np.pi)<.42: continue
                    x,z=np.cos(a)*76.1,np.sin(a)*76.1
                    with b.at(x,at(x,z)+.02,z,float(np.degrees(np.arctan2(-x,-z)))): b.box(1.8,.06,.42,0,.43,0,13,(.36,.035,.03),bottom=True);b.box(1.8,.36,.05,0,.52,-.22,13,(.36,.035,.03),bottom=True);[b.box(.08,.43,.38,q,0,0,13,(.30,.03,.028)) for q in(-.7,.7)]
                for k,a in enumerate((.1,.8,1.9,2.9,3.6,4.4,5.2)): # small flags on the line
                    x,z=np.cos(a)*70.4,np.sin(a)*70.4;y=at(x,z);b.cyl(.02,1.7,x,y,z,13,(.8,.8,.8),5);c=[(.62,.03,.04),(.75,.50,.03)][k%2];Q=[(x,y+1.25,z),(x+.55,y+1.28,z+.1),(x+.55,y+1.66,z+.1),(x,y+1.68,z)];b.quad(*Q,13,c);b.quad(*Q[::-1],13,c)
            lods.append(b)
        return S
    def tents(lods):
        S=Site('Tents',-59,-97,dem(-59,-97),700,170);at=lambda x,z:dem(x,z)-S.y
        for l in(0,1):
            b=B(l)
            for x,z in((-77.5,-92),(-58,-103),(-43,-97.4)): # white tents beside the box courts
                with b.at(x-S.x,at(x,z),z-S.z,4):
                    a,c=6.2,5.0
                    for i,(sx,sz) in enumerate(((-1,1),(1,1),(1,-1),(-1,-1))): b.cyl(.06,3,sx*a,0,sz*c,STEEL,(.7,.7,.7),6)
                    Q=[(-a-.2,3,c+.2),(a+.2,3,c+.2),(a+.2,3,-c-.2),(-a-.2,3,-c-.2)]
                    for i in range(4): p,q=np.array(Q[i]),np.array(Q[(i+1)%4]);m=np.array((0,5.3,0.));p2,q2=(p*.45+m*.55)-[0,.35,0],(q*.45+m*.55)-[0,.35,0];b.quad(p,q,q2,p2,13,(.80,.79,.76));b.tri([[p2,q2,m]],13,(.80,.79,.76));b.quad(p2,q2,q,p,13,(.55,.54,.52));b.tri([[m,q2,p2]],13,(.55,.54,.52));b.quad(p-[0,.4,0],q-[0,.4,0],q,p,13,(.72,.71,.68))
            lods.append(b)
        return S
    def carport(k,L,hw): # solar roofs over the parking: steel posts, beams, tilted rows of panels
        def f(lods):
            cx,cz=np.mean(L,0);S=Site('Solar parking',cx,cz,dem(cx,cz),900,150);ry=20.7;cs=np.cos(np.radians(ry)),np.sin(np.radians(ry));ST=(.50,.51,.52)
            for l in(0,1):
                b=B(l)
                for x,z in L:
                    with b.at(x-S.x,dem(x,z)-S.y,z-S.z,ry):
                        n=round(2*hw/5.4);X=np.linspace(-hw+.8,hw-.8,n+1);A,C=3.6,3.0;ya,yc=2.75,3.55 # low edge to the south
                        for q in X:
                            for zz,h in((A*.55,2.86),(-C*.55,3.3)): b.cyl(.07,h,q,0,zz,STEEL,ST,6 if not l else 4)
                            b.bar((q,ya,A),(q,yc,-C),.12,STEEL,ST)
                            for zz in(A*.55,-C*.55): p=[(q-.15,0,zz-.15),(q+.15,0,zz-.15)];S.solid(shapely.Polygon([(x+(q+i)*cs[0]+(zz+j)*cs[1],z-(q+i)*cs[1]+(zz+j)*cs[0]) for i,j in((-.15,-.15),(.15,-.15),(.15,.15),(-.15,.15))]),3)
                        for t in(.1,.5,.9): b.bar((-hw,ya+(yc-ya)*t+.08,A+(-C-A)*t),(hw,ya+(yc-ya)*t+.08,A+(-C-A)*t),.09,STEEL,ST)
                        P=lambda u,t,o=.18:(u,ya+(yc-ya)*t+o,A+(-C-A)*t)
                        if l: b.quad(P(-hw,0),P(hw,0),P(hw,1),P(-hw,1),GLASS,(.030,.045,.085))
                        else:
                            b.quad(P(-hw,0,.16),P(hw,0,.16),P(hw,1,.16),P(-hw,1,.16),STEEL,(.55,.56,.58));m=round(2*hw/1.15)
                            for i in range(m):
                                for j in range(3): u0,u1=-hw+(i+.02)*2*hw/m,-hw+(i+.98)*2*hw/m;t0,t1=(j+.012)/3,(j+.988)/3;b.quad(P(u0,t0),P(u1,t0),P(u1,t1),P(u0,t1),GLASS,(.026,.040,.078))
                        b.quad(P(-hw,1,.12),P(hw,1,.12),P(hw,0,.12),P(-hw,0,.12),STEEL,(.34,.35,.36))
                lods.append(b)
            return S
        return f
    def verge_lines(): # what lines the campus lanes on both sides wherever there is room: drain, hedge, shrubs
        from grounds import CR,CANOPY,HOSTELS,PARKS;C=shapely.union_all([shapely.Polygon(ring(i)).buffer(0) for i in CAMPUSAREA]).buffer(4)
        HA=shapely.union_all([shapely.Polygon(P).buffer(0) for _,_,P in HB]);PL=shapely.union_all([shapely.Polygon([(x+i*(w+.6)*c-j*(h+.6)*sn,z+i*(w+.6)*sn+j*(h+.6)*c) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]) for x,z,c,sn,w,h,rr,ty in plots(Nn,W,Wd,False) if ty!=9 or w>25]);PK=shapely.union_all([shapely.Point(p).buffer(19) for p in CANOPY[:7]]+[shapely.Point(p).buffer(13) for p in CANOPY[7:]])
        G8=[(shapely.LineString(e[8]),e[6]/2) for e in E if e[2] in(6,7,8) and not e[9] and C.buffer(-3).intersects(shapely.LineString(e[8])) and shapely.LineString(e[8]).length>9];RA=shapely.union_all([l.buffer(w+.45) for l,w in G8]+[shapely.LineString(e[8]).buffer(e[6]/2+1.2) for e in E if e[2]<=10]);MOUTH=shapely.union_all([shapely.Point(q).buffer(5.5) for l,w in G8 for q in(l.coords[0],l.coords[-1])]);LMS=shapely.union_all([shapely.Point(x,z).buffer(q) for x,z,q in((6.2,120.9,13),(242,212,25),(106,107.4,8.5),(130,20,16),(223,140,17))])
        def side(off,keep,clip=C): # both sides at a distance from the edge of the lane
            out=[]
            for l,w in G8:
                for sg in(1,-1):
                    try: o=l.parallel_offset(w+off,'left' if sg>0 else 'right',join_style=1)
                    except Exception: continue
                    g=o.intersection(clip).difference(keep)
                    out+=[p for p in shapely.get_parts(shapely.line_merge(g) if g.geom_type=='MultiLineString' else g) if p.geom_type=='LineString' and p.length>3]
            return out
        blk=shapely.union_all([RA,HA.buffer(1.2),PL,PK,LMS,shapely.Point(CR[0],CR[1]).buffer(CR[2]+14)])
        return G8,C,HA,blk,MOUTH,side
    VL=verge_lines();G8,CZ,HA,BLK,MOUTH,sideof=VL
    drains=sideof(1.35,shapely.union_all([BLK,MOUTH.buffer(-2.6)]));hd=sideof(2.75,shapely.union_all([BLK.buffer(.35),MOUTH]))
    BIG=[shapely.Polygon(P).buffer(0) for i,_,P in HB if i in MODELS[:7] or i in('1158522861','1162173991','1249398706')]
    prt=lambda g:[p for p in shapely.get_parts(g) if p.geom_type=='LineString' and p.length>3];BK2=shapely.union_all([BLK]) ;RDW=shapely.union_all([shapely.LineString(e[8]).buffer(e[6]/2+1.2) for e in E if e[2]<=10])
    for g in BIG: # round the big blocks: a drain at the foot of the wall, two lines of hedge with the trees between them
        g=shapely.Polygon(g.exterior).simplify(1.);o_=HA.difference(g).buffer(1.2);stop=shapely.union_all([RDW,o_,shapely.Point(106,107).buffer(10),shapely.Point(223,140).buffer(24)])
        drains+=prt(shapely.line_merge(g.buffer(2.1,join_style=2).exterior.difference(stop)) if g.buffer(2.1,join_style=2).exterior.difference(stop).geom_type=='MultiLineString' else g.buffer(2.1,join_style=2).exterior.difference(stop))
        for o,q_ in((3.4,1.),(9.2,1.)):
            d_=g.buffer(o,join_style=1).exterior.difference(stop.buffer(.4));hd+=prt(shapely.line_merge(d_) if d_.geom_type=='MultiLineString' else d_)
    # hedges leave a way through every so often
    HL=[]
    for l in hd:
        a=0
        while a<l.length-3: b_=min(l.length,a+20+ (hash((round(l.length,1),a))%9));p=shapely.ops.substring(l,a,b_);HL.append(p);a=b_+2.6
    # shrubs at the corners of the buildings and where lanes meet
    CO_=[]
    for _,t,P in HB:
        g=shapely.Polygon(P).buffer(0)
        if not CZ.contains(g.representative_point()) or g.area<120: continue
        q=np.array(g.simplify(1.5).exterior.coords)[:-1];c=np.array(g.centroid.coords[0])
        for i in range(len(q)):
            u,v=q[i]-q[i-1],q[(i+1)%len(q)]-q[i];n_=(u/np.hypot(*u)-v/np.hypot(*v))
            if np.hypot(*n_)<.9: continue
            p=q[i]+n_/np.hypot(*n_)*2.3
            if not g.contains(shapely.Point(*p)): CO_.append((p,2.1))
    for l,w in G8:
        for q in(l.coords[0],l.coords[-1]):
            for a in np.arange(8)*np.pi/4: CO_.append((np.array(q)+np.array((np.cos(a),np.sin(a)))*(w+4.4),1.5))
    rs=np.random.default_rng(21);SH=[]
    for p,rad in CO_:
        for i in range(5 if rad>2 else 3):
            q=p+rs.uniform(-rad,rad,2)
            if not BLK.contains(shapely.Point(*q)) and all((q[0]-a)**2+(q[1]-b_)**2>.7 for a,b_,*_ in SH[-60:]): SH.append((q[0],q[1],rs.uniform(.45,.95),int(rs.integers(0,7))))
    zone=shapely.union_all([g.buffer(24) for g in BIG]+[l.buffer(w+11) for l,w in G8]).intersection(CZ).difference(shapely.union_all([BLK,HA.buffer(1.6)]));zx=zone.bounds;shapely.prepare(zone);hx=shapely.union_all([l.buffer(.9) for l in HL+drains]);shapely.prepare(hx);st=len(SH)
    while len(SH)<st+620: # and loose ones wherever the ground would lie bare
        q=(rs.uniform(zx[0],zx[2]),rs.uniform(zx[1],zx[3]));pt=shapely.Point(q)
        if zone.contains(pt) and not hx.contains(pt):
            for i in range(int(rs.integers(1,4))): SH.append((q[0]+(rs.uniform(-1.3,1.3) if i else 0),q[1]+(rs.uniform(-1.3,1.3) if i else 0),rs.uniform(.35,.85),int(rs.integers(0,7))))
    dr_=shapely.union_all(drains);shapely.prepare(dr_);SH=[q for q in SH if dr_.distance(shapely.Point(q[0],q[1]))>.45+q[2]*1.15] # none grows over a drain
    from grounds import GHSP;from campus import grid;NZ=shapely.union_all([shapely.Polygon(k['p']).buffer(1.) for k in EXTRA[1:]]+[shapely.Polygon(grid([(a,e),(b,e),(b,f),(a,f)])) for a,b,e,f in GHSP]);shapely.prepare(NZ) # nothing of this on the new hostel ground
    CELLS={}
    for kind,LS_ in(('d',drains),('h',HL)):
        for l in LS_:
            a=0
            while a<l.length-.5: b_=min(l.length,a+36);p=shapely.ops.substring(l,a,b_);m=p.interpolate(.5,normalized=True);c_=CELLS.setdefault((int(m.x//110),int(m.y//110)),{'d':[],'h':[],'s':[]})[kind];a=b_;c_+=[np.array(p.coords)] if not NZ.intersects(p) else [np.array(g.coords) for g in shapely.get_parts(p.difference(NZ)) if g.geom_type=='LineString' and g.length>1]
    for q in SH: c_=CELLS.setdefault((int(q[0]//110),int(q[1]//110)),{'d':[],'h':[],'s':[]})['s'];NZ.contains(shapely.Point(q[0],q[1])) or c_.append(q)
    if os.environ.get('VDBG'):
        import pickle as pk_;pk_.dump(([np.array(l.coords) for l in drains],[np.array(l.coords) for l in HL],SH,[(np.array(l.coords),w) for l,w in G8],[np.array(g.exterior.coords) for g in shapely.get_parts(BLK)]),open('/tmp/v.pkl','wb'));sys.exit()
    print('verges: drains',round(sum(l.length for l in drains)),'m, hedges',round(sum(l.length for l in HL)),'m, shrubs',len(SH),'cells',len(CELLS))
    ROADY=.07;DSOIL=(.118,.122,.034);DRIM=(.272,.240,.190)
    DE=[(np.array(l.coords[i]),np.array(l.coords[i])-np.array(l.coords[j])) for l in drains if l.length>4 for i,j in((0,1),(-1,-2))];LANE=shapely.union_all([shapely.LineString(e[8]).buffer(e[6]/2) for e in E if e[2] in(6,7,8)]);XG=[]
    for i,(p,u) in enumerate(DE): # two ends that look at each other over a lane: a grating carries the drain across
        for q,v in DE[i+1:]:
            w=q-p;L_=np.hypot(*w)
            if 3<L_<15 and w@u>.93*L_*np.hypot(*u) and -(w@v)>.93*L_*np.hypot(*v):
                c=shapely.LineString([p,q]).intersection(LANE)
                if c.geom_type=='LineString' and 2<c.length<10: XG.append(np.array([p,q]))
    GRT=shapely.union_all([shapely.Point(*p) for p,_ in DE if LANE.distance(shapely.Point(*p))<4.]);print('gratings: ends',len(shapely.get_parts(GRT)),'across lanes',len(XG))
    for P in XG: m=P.mean(0);k_=(int(m[0]//110),int(m[1]//110));CELLS.setdefault(k_,{'d':[],'h':[],'s':[]}).setdefault('g',[]).append(P)
    def grating(b,w,Ln,h): # flat iron bars in a frame over the dark
        I=(.034,.030,.027);f=lambda x0,x1,z0,z1:b.quad((x0,h,z1),(x1,h,z1),(x1,h,z0),(x0,h,z0),STEEL,I);[f(s_*w/2-.025,s_*w/2+.025,-Ln/2,Ln/2) for s_ in(-1,1)];m=max(3,int(Ln/.085))
        for i in range(m+1): z=-Ln/2+Ln*i/m;f(-w/2+.02,w/2-.02,z-.016,z+.016)
        return True
    def slab(b,w,Ln,h,v,r,col): # a cover slab with two lifting slots; some lost a corner, a few are cracked through
        a,c=w/2-.008,Ln/2-.014;R=[(-a,c),(a,c),(a,-c),(-a,-c)]
        def plate(R,dh=(0,0)):
            Y=[h+dh[0]*x+dh[1]*z for x,z in R];T=[(R[0][0],Y[0],R[0][1])]+[(x,y_,z) for (x,z),y_ in zip(R[1:],Y[1:])]
            for i in range(1,len(T)-1): b.tri([[T[0],T[i],T[i+1]]],CONC,col)
            for i in range(len(R)):
                p,q=T[i],T[(i+1)%len(R)]
                if abs(p[2]-q[2])<abs(p[0]-q[0])*3: b.quad((p[0],p[1]-.06,p[2]),(q[0],q[1]-.06,q[2]),q,p,CONC,tuple(np.array(col)*.72))
        if v<.075: k,j=r.uniform(.09,.20),r.uniform(.08,.16);s_=1 if v<.047 else -1;R=[(-a,c),(a-k,c),(a-k*.45,c-j*.4),(a,c-j),(a,-c),(-a,-c)];R=[(x*s_,z) for x,z in R];plate(R if s_>0 else R[::-1])
        elif v<.12: k,j=r.uniform(-.12,.12,2);plate([(-a,c),(a,c),(a,k+.008),(.05,(k+j)/2+.03),(-a,j+.008)],(0,.05));plate([(-a,j-.008),(.05,(k+j)/2+.014),(a,k-.008),(a,-c),(-a,-c)],(.02,-.03))
        else: plate(R)
        if v>.12:
            for z in(-c*.62,c*.62): b.quad((-.055,h+.01,z+.016),(.055,h+.01,z+.016),(.055,h+.01,z-.016),(-.055,h+.01,z-.016),CONC,(.018,.016,.013))
    def verge(k,D):
        def f(lods):
            cx,cz=(k[0]+.5)*110,(k[1]+.5)*110;S=Site('Verge',cx,cz,dem(cx,cz),330,80);at=lambda x,z:dem(S.x+x,S.z+z)-S.y;r=np.random.default_rng(abs(k[0]*31+k[1])+2)
            for l in(0,1):
                b=B(l)
                for P in D['h']: hedge(b,P-[S.x,S.z],at,.30,.58,l)
                for P in D['d']: # a concrete channel under precast slabs, its rim flush with the ground
                    g=shapely.LineString(P-[S.x,S.z]);n=max(1,int(round(g.length/.75))) if not l else max(1,int(g.length/6));q=np.array([g.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]);d=np.gradient(q,axis=0) if n>1 else np.array([q[1]-q[0]]*2);d/=np.hypot(d[:,0],d[:,1])[:,None];nx=np.c_[-d[:,1],d[:,0]];y=np.array([at(*p) for p in q])
                    ln=lambda o,h:np.c_[q[:,0]+nx[:,0]*o,y+h,q[:,1]+nx[:,1]*o]
                    gl=lambda o:(lambda w:np.c_[w[:,0],[at(*p)-.03 for p in w],w[:,1]])(q+nx*o)
                    for u_,v_,m_,c_ in((gl(-.62),ln(-.42,.075),GRASS,DSOIL),(ln(-.42,.08),ln(-.31,.08),CONC,DRIM),(ln(.31,.08),ln(.42,.08),CONC,DRIM),(ln(.42,.075),gl(.62),GRASS,DSOIL)): b.grid(np.stack([u_,v_]),m_,c_,flip=True)
                    if l: b.grid(np.stack([ln(-.31,.07),ln(.31,.07)]),CONC,(.215,.20,.172),flip=True);continue
                    b.grid(np.stack([ln(*p) for p in((-.31,.08),(-.30,.03),(-.17,.02),(.17,.02),(.30,.03),(.31,.08))]),CONC,np.repeat(np.array([(.10,.09,.075),(.030,.027,.022),(.006,.006,.005),(.030,.027,.022),(.10,.09,.075)])[:,None],n,1),flip=True) # the inside: lit walls, black below
                    iron=GRT.distance(shapely.points(q+[S.x,S.z]))<1.6
                    for i in range(n):
                        m=(q[i]+q[i+1])/2;v=float(r.random());ry=float(np.degrees(np.arctan2(*(q[i+1]-q[i]))));Ln=float(np.hypot(*(q[i+1]-q[i])));tn=tuple(np.array((.252,.222,.176))*(r.uniform(.80,1.12) if r.random()<.88 else 1.38)) # now and then a new one, paler
                        if v<.018 and not iron[i]: continue # a slab is gone
                        with b.at(m[0],(y[i]+y[i+1])/2,m[1],ry): iron[i] and iron[i+1] and grating(b,.60,Ln,.08) or slab(b,.60,Ln,.08+r.uniform(-.005,.012),v,r,tn)
                for P in D.get('g',()): # the grating across a lane, level with the tar
                    a_,c_=P-[S.x,S.z];Lg=float(np.hypot(*(c_-a_)));m_=max(1,int(Lg/1.0));ry=float(np.degrees(np.arctan2(*(c_-a_))))
                    for i in range(m_):
                        p=a_+(c_-a_)*(i+.5)/m_
                        with b.at(p[0],at(*p)+ROADY,p[1],ry): b.quad((-.33,0,Lg/m_/2),(.33,0,Lg/m_/2),(.33,0,-Lg/m_/2),(-.33,0,-Lg/m_/2),CONC,(.012,.011,.010));l or grating(b,.58,Lg/m_-.02,.012)
                for x,z,s_,c in D['s']: shrub(b,x-S.x,at(x-S.x,z-S.z),z-S.z,s_,c,l,r)
                lods.append(b)
            return S
        return f
    from grounds import CANOPY
    return {**{f'verge{i}':verge(k,D) for i,(k,D) in enumerate(sorted(CELLS.items()))},'solar0':carport(0,CANOPY[:7],16.5),'solar1':carport(1,CANOPY[7:],11.2),'planters':planters,'groundside':groundside,'b7yard':b7yard,'busstand':busstand,'joggers':joggers,'tents':tents,'green':green,'love':sign,'cricket':cricket,**{f'courts{i}':courts(i) for i in range(4)},'shops':shops,'garden':campuslife}
def walls_(): # the boundary in pieces of a square each, and what grows over it (bloom.json)
    global PITS;from pits import pits;PITS=pits(P_);W_=boundary();F_=farwall();cells={};far={}
    for p,k in W_+F_:
        xy=np.array(p.coords);acc=[]
        for a,e in zip(xy[:-1],xy[1:]):
            L=np.hypot(*(e-a));m=max(1,int(np.ceil(L/90)))
            for j in range(m): s,t=a+(e-a)*j/m,a+(e-a)*(j+1)/m;c=(s+t)/2;(far if k[:3]=='far' else cells).setdefault((int(c[0]//220),int(c[1]//220)),[]).append((shapely.LineString([s,t]),k))
    from bloom import bloom;bloom(W_+F_,E,dem,GATES,P_);return {'wiregate':wiregate,**{f'wall{100+i}':wall(l,100+i,c) for i,(c,l) in enumerate(sorted(far.items()))},**{f'wall{i}':wall(l,i) for i,(c,l) in enumerate(sorted(cells.items()))}}
def merge(J): # with MERGE=1 the index and the collision lines follow the models rebuilt one by one, enough to look at them in the game
    I=json.load(open(OUT+'index.json'));I['lm']={**{k:v for k,v in I['lm'].items() if not(k[:4]=='wall' and k[4:].isdigit() and int(k[4:])>=100)},**J};json.dump(I,open(OUT+'index.json','w'),separators=(',',':'));X=json.load(open(P_+'/extra.json'));s={tuple(f) for f in X['fence']};X['fence']+=[f for f in FENCE if tuple(f) not in s];json.dump(X,open(P_+'/extra.json','w'),separators=(',',':'),ensure_ascii=False)
def main():
    R1,R2,R3=ring('1165313085'),ring('1165312335'),ring('1244851612')
    ALL={'ab1':ab('Academic Block 1','1165313085',['1165313084'],16.2,4,(inward(R1,(43,81),4.2),9.5,(90,180)),20.7),'ab2':ab('Academic Block 2','1165312335',['1165312334'],17.4,4,(inward(R2,(214,9),4.2),9.5,(90,180)),20.7),'ab3':ab('Academic Block 3','1244851612',[],16.2,4,(inward(R3,(31,-225),4.2),9.5,(0,270)),20.7),
    'lhc':lhc,'admin':admin,'knowledge':knowledge,'mess':mess}
    # the main gate stands where the campus road leaves Manipal University Road, the ceremonial one on Vinayak Marg in front of the portico
    ALL['gate']=gate('Main Gate',GX,GZ,GR,(9.6,),reception=(-24,-6,20,8));ALL.update(vip_all());ALL['gate_ghs']=gate('Hostel Gate',-26.5,134.2,float(np.degrees(np.arctan2(.948,-.316))),(10.6,),ghs=True)
    ALL.update(ground_things());ALL.update(wild_all());ALL.update(spots_all());ALL.update(market_all());ALL.update(ghs_all());ALL.update({f'hot{i}':spot(n,x,z,face(E,x,z),PLACED[k]) if k in PLACED else hotspot(n,k,x,z,r) for i,(n,k,x,z,r) in enumerate(hot(E))});from grounds import WG_PATHS,WG_PLAZA;WALK=[[*a,*b,w] for P,w in WG_PATHS for a,b in zip(P[:-1],P[1:])]+[[-58,-54,-57,-64.5,3.1]]
    J=[];want=sys.argv[2:]
    def run(id,f):
        L=[];S=f(L);o=[finish(b,40 if i==0 else 20,16) for i,b in enumerate(L)]
        if S.y==0: 
            for P,*_ in o: P[P[:,1]==-2.5,1]=0 
        tri,kb=pack(OUT+id+'.bin',o,None);P=o[0][0];r=float(np.hypot(P[:,0],P[:,2]).max());J.append((id,dict(name=S.name,x=S.x,z=S.z,y=S.y,ry=0,r=round(r,1),h=round(float(P[:,1].max()),1),far=S.far,solids=S.solids,tops=S.tops,hide=getattr(S,'hide',[]),**({'near':S.near} if S.near else {}))));print(id,'tris',tri,kb//1024,'KB h',round(float(P[:,1].max()),1),'solids',len(S.solids),flush=True)
    if any(i[:4] in('wall','wire') or i=='bloom' for i in want): [ALL[k]([]) for k in('gate','gate_vip','gate_ghs','love')];ALL.update(walls_());want=[i for i in want if i!='bloom']
    if want or 'bloom' in sys.argv: [run(i,ALL[i]) for i in(sorted(ALL) if want==['walls'] else want) if want!=['walls'] or i[:4] in('wall','wire')];os.environ.get('MERGE') and merge(dict(J));return
    for id,f in ALL.items(): run(id,f)
    for id,f in walls_().items(): run(id,f)
    run('edge',blocks)
    cleared(zones(E,1)+ROWZ+[shapely.Polygon([(np.array(WG_O)+np.array([.979,-.203])*a+np.array([.203,.979])*b) for a,b in((-21,-28),(34,-28),(34,-9),(4,-6),(-21,-8))])])
    json.dump({'lm':dict(J),'stations':[],'station':[]},open(OUT+'index.json','w'),separators=(',',':'));from grounds import plots;json.dump({'plots':plots(Nn,W,Wd),'boards':BOARDS,'fence':FENCE,'gates':GLIST,'flags':FLAGS,'walk':WALK},open(P_+'/extra.json','w'),separators=(',',':'),ensure_ascii=False);print('boards',len(BOARDS),'fence pieces',len(FENCE))
if __name__=='__main__':
    # where the campus roads cross the wall lines
    g=shapely.Polygon(ring(CAMPUSAREA[0])).buffer(0)
    for e in E:
        if e[2]==8 or e[2]==4:
            x=shapely.LineString(e[8]).intersection(g.exterior)
            for p in shapely.get_parts(x): p.geom_type=='Point' and np.hypot(p.x,p.y)<500 and print('crossing',e[2],e[7],round(p.x,1),round(p.y,1),e[8][0].round(),e[8][-1].round())
    GX=GZ=GR=VX=VZ=VR=0
    if os.environ.get('LOOK'): sys.exit()
    exec(open(H_+'/gates.py').read());exec(open(H_+'/wild.py').read());exec(open(H_+'/spots.py').read());exec(open(H_+'/market.py').read());exec(open(H_+'/vip.py').read());exec(open(H_+'/ghs.py').read());main()
