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
def window(b,x,y,w,h,shade=True,frame=OCL,g=WIN):
    q=.03 if not b.lod else .10
    if not b.lod: b.quad((x-w/2-.14,y-.14,q),(x+w/2+.14,y-.14,q),(x+w/2+.14,y+h+.14,q),(x-w/2-.14,y+h+.14,q),PLASTER,frame);q=.06
    b.quad((x-w/2,y,q),(x+w/2,y,q),(x+w/2,y+h,q),(x-w/2,y+h,q),GLASS,g)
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
                        if w>3.6: window(b,x-.95,y,1.25,hh);window(b,x+.95,y,1.25,hh)
                        else: window(b,x,y,1.3,hh)
            if not b.lod:
                b.box(l+.3,.34,.36,l/2,gf-.05,.10,PLASTER,trim,bottom=True);b.box(l+.2,.26,.30,l/2,H-1.35,.08,PLASTER,trim,bottom=True)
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
def lhc(lods):
    R=clean(ring('1359652183'));c=shapely.Polygon(R).centroid;H=17.;S=Site('Lecture Hall Complex',c.x,c.y,base(R));S.solid(shapely.Polygon(R),H);u=np.array([.9354,-.3535])
    for l in(0,1):
        b=B(l);academic(b,S.loc(R),[],H,4)
        for sg in(1,-1): # the middle of the long sides steps out under the name
            with b.at(u[0]*sg*21.2,0,u[1]*sg*21.2,-ANG0+(90 if sg>0 else -90)):
                b.box(23,H+1.6,2.4,0,0,0,PLASTER,OCH);b.box(23.4,.4,2.8,0,H+1.2,0,PLASTER,OCD,bottom=True);[panel(b,5.6,6.4,4.2,3.4,2.0,1.1,PLASTER,OCD,x,0,1.24,back=DARK,kind='round',n=8) for x in(-7,0,7)];[window(b,x+q,y,1.4,1.9) for x in(-7,0,7) for y in(8.2,12) for q in(-1.2,1.2)] if 0 else [b.quad((x+q-.7,y,1.26),(x+q+.7,y,1.26),(x+q+.7,y+1.9,1.26),(x+q-.7,y+1.9,1.26),GLASS,WIN) for x in(-7,0,7) for y in(8.4,12.4) for q in(-1.2,1.2)]
        solar(b,shapely.Polygon(S.loc(R)),H-1,ANG0*0+20.7);lods.append(b)
    for sg in(1,-1): board(S.x+u[0]*sg*22.6,S.y+7.5,S.z+u[1]*sg*22.6,u[0]*sg,u[1]*sg,13,1.1,'Lecture Hall Complex')
    return S
def admin(lods):
    R=ring('1158522861');n=np.array([.364,.931]);t=np.array([.931,-.364]);po=np.array([223.5,140.5]);C=po-n*34;S=Site('Administrative Block',C[0],C[1],base(R));H=17.5;g=shapely.Polygon(R).simplify(.6)
    drum=shapely.Point(*C).buffer(17.5,16);body=shapely.union_all([g,drum]);body=max(shapely.get_parts(body),key=lambda q:q.area);front=shapely.Polygon([po+t*13.2-n*13,po-t*13.2-n*13,po-t*13.2-n*2,po+t*13.2-n*2]);body=max(shapely.get_parts(body.difference(shapely.Polygon([po+t*14-n*11.5,po-t*14-n*11.5,po-t*14+n*4,po+t*14+n*4]))),key=lambda q:q.area);S.solid(body.simplify(.8),H);st=shapely.Polygon([po+t*13.4-n*11.4,po-t*13.4-n*11.4,po-t*13.4+n*7,po+t*13.4+n*7]);S.solid(st,2.2);S.tops[S.tops.index(H)]=H
    r=S.loc(np.array(body.simplify(.35).exterior.coords)[:-1]);ry=float(np.degrees(np.arctan2(n[0],n[1])));fh=(H-1.6-1.2)/3
    for l in(0,1):
        b=B(l);b.prism(r,H-1.0,H-.95,CONC,(.46,.42,.35),wall=False)
        for L in walls(b,r):
            b.quad((0,0,0),(L,0,0),(L,H,0),(0,H,0),PLASTER,CRM);b.quad((L,H,-.3),(0,H,-.3),(0,H-1,-.3),(L,H-1,-.3),PLASTER,CRM);b.quad((0,H,0),(L,H,0),(L,H,-.3),(0,H,-.3),PLASTER,CRD)
            if L<2.4: continue
            k=max(1,int(round(L/4.2)));w=L/k
            for i in range(k):
                x=(i+.5)*w
                for f in range(3): window(b,x,1.2+f*fh+1.1,min(1.7,w*.5),2.3,f==0,CRD)
                if not b.lod: b.box(.62,H-3.0,.42,i*w,1.2,.18,PLASTER,WHT)
            if not b.lod: b.box(L+.6,.55,.9,L/2,H-1.9,.3,PLASTER,WHT,bottom=True);b.box(L+.3,1.2,.35,L/2,0,.12,PLASTER,CRD);b.box(L+.3,.3,.45,L/2,H-.3,.1,PLASTER,WHT,bottom=True)
        with b.at(0,0,0,ry): # +z now looks out through the portico
            zf=34.
            for x in np.linspace(-11,11,6): b.cyl(.95,1.0,x,2.2,zf-1.2,PLASTER,WHT,8);b.lathe([(.82,3.2),(.80,8),(.68,14.0),(.95,14.5),(.98,15.0)],14,PLASTER,WHT,x,zf-1.2)
            b.box(26.6,2.9,13,0,15.0,zf-6.4,PLASTER,CRM,bottom=True);b.box(27.6,.5,14,0,17.3,zf-6.4,PLASTER,WHT,bottom=True);b.box(26.4,2.2,12.6,0,0,zf-6.2,PLASTER,CRD)
            for x in(-9,-4.5,4.5,9): [b.quad((x-.8,y,zf-11.3),(x+.8,y,zf-11.3),(x+.8,y+2.6,zf-11.3),(x-.8,y+2.6,zf-11.3),GLASS,WIN) for y in(3.4,7.6,11.6)]
            b.box(5,6.5,.5,0,2.2,zf-11.6,PLASTER,WHT);b.quad((-1.7,2.2,zf-11.3),(1.7,2.2,zf-11.3),(1.7,7.4,zf-11.3),(-1.7,7.4,zf-11.3),DARK)
            stairs(b,26,2.2,7,0,0,zf-.1,PLASTER,STEP,7)
        b.lathe([(11.2,H-1),(11.2,18.6),(10.9,18.7),(9.7,18.7),(9.7,25.6),(10.4,26.1),(10.4,26.7),(8.9,26.8),(8.9,30.2),(9.4,30.6),(9.4,31.1),(8.2,31.2)],36,PLASTER,CRM,smooth=False)
        if not b.lod:
            for i in range(18):
                with b.at(0,0,0,i*20):
                    b.quad((-.65,20.2,9.76),(.65,20.2,9.76),(.65,23.6,9.76),(-.65,23.6,9.76),GLASS,WIN);b.box(.5,6.8,.5,1.7,18.7,9.72,PLASTER,WHT);b.quad((-.5,27.5,8.95),(.5,27.5,8.95),(.5,29.4,8.95),(-.5,29.4,8.95),GLASS,WIN)
        dome(b,8.0,31.1,HEMI,GOLD,(.85,.36,.05),n=48,h=.95,stripe=(4,(.70,.56,.34)),fin=False,lotus=False);b.lathe([(2.0,38.4),(2.1,38.9),(1.1,39.2),(.9,40.2),(1.3,40.7),(.5,41.4),(.12,43.4)],12,PLASTER,CRM)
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
            with b.at(x,0,z,90*r): panel(b,s*.7,1.9,s*.38,1.1,.3,.12,PLASTER,OCD,0,h*.45,s/2+.02,back=PLASTER,bcol=OCD,n=6)
    if cap: chhatri(b,s*.42,1.0,x,h+.28,z,8 if not b.lod else 6,PLASTER,WHT,PLASTER,WHT)
def archway(b,x,z,w=3.2,h=3.9,col=OCH): b.box(w+1.2,.35,1.2,x,h,z,PLASTER,OCD,bottom=True);[panel(q,w+1.0,h,w*.62,2.1,.95,1.0,PLASTER,col,0,0,.5,back=None,kind='round',n=8) for _ in(0,) for q in(b,)] if 0 else None;[b.box(.8,h,1.0,x+s*(w/2),0,z,PLASTER,col) for s in(-1,1)];b.box(w,h-3.0,1.0,x,3.0,z,PLASTER,col,bottom=True)
def bars(b,x0,x1,z,y0,y1,gap=.17): # iron railings
    b.box(x1-x0,.06,.05,(x0+x1)/2,y1-.18,z,STEEL,BLK,bottom=True);b.box(x1-x0,.06,.05,(x0+x1)/2,y0+.12,z,STEEL,BLK,bottom=True)
    if b.lod: return
    for x in np.arange(x0+gap,x1,gap): b.quad((x-.018,y0,z+.01),(x+.018,y0,z+.01),(x+.018,y1,z+.01),(x-.018,y1,z+.01),STEEL,BLK);b.quad((x+.018,y0,z-.01),(x-.018,y0,z-.01),(x-.018,y1,z-.01),(x+.018,y1,z-.01),STEEL,BLK)
def pole(b,x,z,h,flag): 
    b.cyl(.09,h,x,0,z,STEEL,(.6,.6,.6),6)
    if flag:
        for i,c in enumerate(((.02,.18,.03),(.7,.7,.68),(.70,.22,.02))):
            for q in(1,-1): P=[(x+.1,h-2.6+i*.8,z),(x+3.5,h-2.9+i*.8,z+.35),(x+3.5,h-2.1+i*.8,z+.35),(x+.1,h-1.8+i*.8,z)];b.quad(*(P if q>0 else P[::-1]),PLASTER,c)
def gate(name,x,z,ry,opens,flag=None,reception=None): # opens: the clear widths between piers, along the wall. +z looks to the road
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
                if reception:
                    rx,rz,rw,rd=reception
                    with b.at(rx,0,rz):
                        b.box(rw,5.2,rd,0,0,0,PLASTER,OCH);b.box(rw+.6,.3,rd+.6,0,4.7,0,PLASTER,OCD,bottom=True);[panel(b,4.0,4.4,2.9,2.0,1.2,1.2,PLASTER,OCH,-rw/2+2+i*4,0,rd/2+.03,back=DARK,kind='round',n=8) for i in range(int(rw//4))]
                        b.box(9.5,4.2,.5,-rw*.18,5.6,-1,STEEL,BLK,bottom=True)
            lods.append(b)
        a=-tot/2;pts=[a]
        for w in opens: a+=w+1.5;pts.append(a)
        for a in pts: S.solid(shapely.Polygon([wd(a+u,v) for u,v in((-.8,-.8),(.8,-.8),(.8,.8),(-.8,.8))]),4.5)
        for sg in(-1,1): q=sg*(tot/2+3.1);S.solid(shapely.Polygon([wd(q+u,v) for u,v in((-3.6,-.5),(3.6,-.5),(3.6,.5),(-3.6,.5))]),3.6)
        if reception: rx,rz,rw,rd=reception;S.solid(shapely.Polygon([wd(rx+u,rz+v) for u,v in((-rw/2,-rd/2),(rw/2,-rd/2),(rw/2,rd/2),(-rw/2,rd/2))]),5.2);nx,nz=s,c;p=wd(rx+rw*.12,rz+rd/2+.1);board(p[0],S.y+4.35,p[1],nx,nz,5.5,.55,'Reception')
        p=wd(0,.85);GATES.append((S.x,S.z,tot/2+7));reception and GATES.append((*wd(reception[0],2),reception[2]/2+2));return S
    return f
GATES=[]
E=pickle.load(open('roads.pkl','rb'))[0]
def boundary(): # wall lines round both halves of the campus, a little inside the road, open where a street goes through
    rd=shapely.union_all([shapely.LineString(e[8]).buffer(e[6]/2+4.8) for e in E if e[2] in(4,5,6) and shapely.LineString(e[8]).length>3]);th=shapely.union_all([shapely.LineString(e[8]).buffer(e[6]/2+1.0,cap_style=1) for e in E if e[2]<=11 and not(e[2]==4)]);gt=shapely.union_all([shapely.Point(x,z).buffer(r) for x,z,r in GATES]);bl=shapely.union_all([shapely.Polygon(ring(i)) for i in MODELS]);O=[]
    for id,kind in((CAMPUSAREA[0],'stone'),(CAMPUSAREA[1],'fence')):
        g=shapely.Polygon(ring(id)).buffer(0).difference(rd);g=max(shapely.get_parts(g),key=lambda q:q.area).simplify(.7)
        for q in shapely.get_parts(g.exterior.difference(shapely.union_all([th,gt,bl]))): 
            if q.length>4: O.append((q,kind))
    return O
def wall(pieces,i):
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
                    n=max(1,int(round(L/4.6)));w=L/n;u=(e-a)/L;ry=np.degrees(np.arctan2(-u[1],u[0]));k=kind if kind=='fence' or not(a[0]>100 and 110<a[1]<240) else 'show'
                    for j in range(n):
                        q=a+u*(j+.5)*w;y=dem(*q)
                        with b.at(q[0]-S.x,y,q[1]-S.z,ry):
                            if k=='stone': b.box(w,3.0,.42,0,-.7,0,CREAM,STONE);b.box(w,.14,.52,0,2.3,0,CONC,(.33,.27,.21),bottom=True);b.box(.62,3.55,.62,w/2,-.7,0,PLASTER,PINK)
                            elif k=='show': b.box(w,1.5,.5,0,-.7,0,PLASTER,OCH);pillar(b,w/2,0,3.0,1.0,cap=False) if j%2 else None;b.box(1.0,.75,1.0,w/2,-.7,0,PLASTER,OCH) if j%2 else None;bars(b,-w/2,w/2,0,.8,2.7)
                            else: b.box(w,1.35,.42,0,-.7,0,PLASTER,OCL);b.box(.34,3.2,.34,w/2,-.7,0,STEEL,BLK);bars(b,-w/2,w/2,0,.65,2.35)
            lods.append(b)
        return S
    return f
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
def hotspot(n,kind,x,z,r):
    def f(lods):
        e=min((shapely.LineString(e[8]) for e in E if e[2] in(3,4,5,6)),key=lambda l:l.distance(shapely.Point(x,z)));q=e.interpolate(e.project(shapely.Point(x,z)));ry=float(np.degrees(np.arctan2(q.x-x,q.y-z)));S=Site(n,x,z,dem(x,z),700,150);c,s=np.cos(np.radians(ry)),np.sin(np.radians(ry));wd=lambda a,b:(S.x+a*c+b*s,S.z-a*s+b*c);nx,nz=s,c
        def solid(w,d,a=0,b=0,h=3): S.solid(shapely.Polygon([wd(a+u,b+v) for u,v in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]),h)
        def sign(txt,a,b,y,w,h): p=wd(a,b);board(p[0],S.y+y,p[1],nx,nz,w,h,txt)
        rng=np.random.default_rng(int(abs(x*7+z)))
        def stall(b,w=6.4,d=3.6,a=0,tarp=0):
            with b.at(a,0,0):
                for px in(-w/2,0,w/2):
                    for pz,h in((-d/2,2.35),(d/2,2.75)): b.cyl(.045,h,px,0,pz,STEEL,WOOD,5)
                for i in range(int(w/.8)+1): # sheets of tin, none quite level with the next
                    px=-w/2-.3+i*.8;y=.03*(i%2);b.quad((px,2.32+y,-d/2-.4),(px,2.82+y,d/2+.9),(px+.86,2.82+y,d/2+.9),(px+.86,2.32+y,-d/2-.4),STEEL,TIN if i%3 else (.30,.17,.09));b.quad((px+.86,2.30+y,-d/2-.4),(px+.86,2.80+y,d/2+.9),(px,2.80+y,d/2+.9),(px,2.30+y,-d/2-.4),STEEL,(.10,.10,.10))
                b.box(w,2.2,.05,0,.1,-d/2,PLASTER,TARP[tarp],bottom=True);b.box(.05,1.9,d*.9,-w/2,.3,0,PLASTER,TARP[(tarp+1)%4],bottom=True);b.box(w*.62,.92,.7,-w*.12,0,d/2-.5,PLASTER,(.34,.30,.25));b.box(w*.66,.05,.8,-w*.12,.92,d/2-.5,PLASTER,(.45,.42,.38))
                if b.lod: return
                for i in range(9): b.cyl(.085,.24,-w*.40+i*.27,.97,d/2-.35,PLASTER,[(.55,.06,.05),(.62,.40,.06),(.55,.50,.42),(.10,.30,.10)][i%4],8);b.cyl(.09,.05,-w*.40+i*.27,1.21,d/2-.35,PLASTER,(.5,.04,.04),8)
                b.cyl(.17,.22,w*.13,.97,d/2-.6,STEEL,(.5,.5,.5),10);b.box(.5,.75,.5,w*.32,0,d/2-.5,STEEL,(.12,.12,.12));b.cyl(.2,.26,w*.32,.75,d/2-.5,STEEL,(.55,.55,.55),10);b.box(.6,1.75,.55,w*.42,0,-d/2+.5,PLASTER,(.62,.04,.04))
                for i in range(3): px=-w*.36+i*2.2;b.box(1.6,.07,.36,px,.42,d/2+1.9,PLASTER,WOOD,bottom=True);[b.box(.07,.42,.3,px+u,0,d/2+1.9,PLASTER,WOOD) for u in(-.65,.65)]
                for i in range(5): px,pz=rng.uniform(-w/2,w/2),d/2+rng.uniform(2.7,4);b.cyl(.17,.42,px,0,pz,PLASTER,[(.55,.03,.03),(.03,.12,.45)][i%2],8,r1=.14);b.disc(.15,px,.42,pz,PLASTER,[(.55,.03,.03),(.03,.12,.45)][i%2],8)
        for l in(0,1):
            b=B(l)
            with b.at(0,0,0,ry):
                if kind=='thadi': stall(b,6.4,3.6,0,0);b.box(4.2,.75,.06,0,2.95,2.45,PLASTER,(.55,.04,.03),bottom=True)
                elif kind=='janak':
                    stall(b,6.4,3.8,-2.6,1);b.box(6.1,2.55,2.45,4.4,.35,-.4,STEEL,(.02,.13,.36),bottom=True);[b.box(.05,2.4,.04,1.5+i*.28,.42,.84,STEEL,(.015,.09,.28)) for i in range(0 if l else 21)];b.box(1.3,1.0,.04,3.6,1.35,.88,PLASTER,(.62,.45,.05));b.box(.9,1.0,.04,5.6,1.35,.88,PLASTER,(.6,.08,.05));b.box(4.2,.75,.06,-2.6,3.05,2.55,PLASTER,(.62,.42,.03),bottom=True)
                elif kind=='stoa': # a white garden restaurant behind a row of columns
                    W_,D_=20,11;b.box(W_+2,.35,D_+3,0,0,1,PLASTER,(.42,.38,.32));b.box(W_,3.9,D_-4,0,.35,-2,PLASTER,WHT);b.box(W_+.8,.5,D_+.6,0,4.2,.2,PLASTER,WHT,bottom=True);b.box(W_+1.2,.16,D_+1,0,4.7,.2,PLASTER,(.74,.72,.67),bottom=True)
                    for i in range(8): px=-W_/2+.5+i*(W_-1)/7;b.cyl(.2,3.4,px,.6,D_/2-.1,PLASTER,WHT,12);b.box(.62,.25,.62,px,.35,D_/2-.1,PLASTER,WHT);b.box(.6,.22,.6,px,3.98,D_/2-.1,PLASTER,WHT,bottom=True)
                    for i in range(7):
                        px=-W_/2+.5+(i+.5)*(W_-1)/7
                        if i!=3: b.box(2.3,.1,.16,px,1.2,D_/2-.1,PLASTER,WHT,bottom=True);[b.cyl(.05,.85,px-1+u*.33,.35,D_/2-.1,PLASTER,WHT,6) for u in range(0 if l else 7)]
                        panel(b,2.4,3.5,1.7,2.2,.6,.3,PLASTER,WHT,px,.35,1.55,back=DARK,kind='round',n=8);l or [b.cyl(.35,.04,px,1.1,3.3,PLASTER,WOOD,10),b.cyl(.04,.75,px,.35,3.3,STEEL,BLK,5)]
                    for i in range(-3,4): b.box(.9,.6,.9,i*3.2+1.2,0,D_/2+3.2,PLASTER,(.50,.30,.18));b.cyl(.42,.9,i*3.2+1.2,.6,D_/2+3.2,PLASTER,(.03,.10,.025),8,r1=.12)
                else: # bar: dark front, terrace on the roof with a pergola
                    b.box(16,7.2,10,0,0,-1,PLASTER,(.10,.09,.085));b.box(16.4,.3,10.4,0,3.55,-1,PLASTER,(.42,.20,.05),bottom=True);b.box(16.4,.35,10.4,0,7.1,-1,PLASTER,(.05,.05,.05));[b.box(2.3,2.5,.1,-6+i*3,.5,4.02,STEEL,(.35,.22,.08)) for i in range(5)];[b.box(2.3,2.0,.1,-6+i*3,4.4,4.02,STEEL,(.06,.10,.12)) for i in range(5)]
                    for px in(-7.5,-2.5,2.5,7.5):
                        for pz in(-5,3.5): b.box(.14,2.6,.14,px,7.4,pz,STEEL,WOOD)
                    [b.box(16,.12,.1,0,10,-5+i*.95,STEEL,WOOD,bottom=True) for i in range(10)]
            lods.append(b)
        if kind=='thadi': solid(6.6,3.8,0,0,2.6);sign('Baba Ki Thadi',0,2.5,3.32,3.9,.6)
        elif kind=='janak': solid(6.6,4,-2.6,0,2.6);solid(6.2,2.6,4.4,-.4,2.9);sign('Janak Ki Thadi',-2.6,2.6,3.42,3.9,.6)
        elif kind=='stoa': solid(20.4,11.4,0,0,4.7);sign('STOA',0,5.95,4.95,3.6,1.0)
        else: solid(16,10,0,-1,7.2);sign('HIGHLAND',0,4.1,3.7,6.5,1.1)
        return S
    return f
def main():
    R1,R2,R3=ring('1165313085'),ring('1165312335'),ring('1244851612')
    ALL={'ab1':ab('Academic Block 1','1165313085',['1165313084'],16.2,4,(inward(R1,(43,81),4.2),9.5,(90,180)),20.7),'ab2':ab('Academic Block 2','1165312335',['1165312334'],17.4,4,(inward(R2,(214,9),4.2),9.5,(90,180)),20.7),'ab3':ab('Academic Block 3','1244851612',[],16.2,4,(inward(R3,(31,-225),4.2),9.5,(0,270)),20.7),
    'lhc':lhc,'admin':admin,'knowledge':knowledge,'mess':mess}
    # the main gate stands where the campus road leaves Manipal University Road, the ceremonial one on Vinayak Marg in front of the portico
    ALL['gate']=gate('Main Gate',GX,GZ,GR,(7.0,7.0),reception=(-24,-6,20,8));ALL['gate_vip']=gate('VIP Gate',VX,VZ,VR,(8.0,),flag=(-7,-9))
    J=[];want=sys.argv[2:]
    def run(id,f):
        L=[];S=f(L);o=[finish(b,40 if i==0 else 20,16) for i,b in enumerate(L)]
        if S.y==0: 
            for P,*_ in o: P[P[:,1]==-2.5,1]=0 
        tri,kb=pack(OUT+id+'.bin',o,None);P=o[0][0];r=float(np.hypot(P[:,0],P[:,2]).max());J.append((id,dict(name=S.name,x=S.x,z=S.z,y=S.y,ry=0,r=round(r,1),h=round(float(P[:,1].max()),1),far=S.far,solids=S.solids,tops=S.tops,hide=[],**({'near':S.near} if S.near else {}))));print(id,'tris',tri,kb//1024,'KB h',round(float(P[:,1].max()),1),'solids',len(S.solids),flush=True)
    for id,f in ALL.items(): run(id,f)
    W_=boundary();cells={}
    for p,k in W_:
        xy=np.array(p.coords);acc=[]
        for a,e in zip(xy[:-1],xy[1:]):
            L=np.hypot(*(e-a));m=max(1,int(np.ceil(L/90)))
            for j in range(m): s,t=a+(e-a)*j/m,a+(e-a)*(j+1)/m;c=(s+t)/2;cells.setdefault((int(c[0]//220),int(c[1]//220)),[]).append((shapely.LineString([s,t]),k))
    for i,(c,l) in enumerate(sorted(cells.items())): run(f'wall{i}',wall(l,i))
    run('edge',blocks)
    for i,(n,k,x,z,r) in enumerate(hot(E)): run(f'hot{i}',hotspot(n,k,x,z,r))
    json.dump({'lm':dict(J),'stations':[],'station':[]},open(OUT+'index.json','w'),separators=(',',':'));json.dump({'boards':BOARDS,'fence':FENCE},open(P_+'/extra.json','w'),separators=(',',':'),ensure_ascii=False);print('walls',len(W_),'boards',len(BOARDS),'fence pieces',len(FENCE))
if __name__=='__main__':
    # where the campus roads cross the wall lines
    g=shapely.Polygon(ring(CAMPUSAREA[0])).buffer(0)
    for e in E:
        if e[2]==8 or e[2]==4:
            x=shapely.LineString(e[8]).intersection(g.exterior)
            for p in shapely.get_parts(x): p.geom_type=='Point' and np.hypot(p.x,p.y)<500 and print('crossing',e[2],e[7],round(p.x,1),round(p.y,1),e[8][0].round(),e[8][-1].round())
    GX=GZ=GR=VX=VZ=VR=0
    if os.environ.get('LOOK'): sys.exit()
    exec(open(H_+'/gates.py').read());main()
