# What stands along the streets of the campus map: python3 clutter.py publicdir roads.pkl [fences.json] -- writes clutter.json, read by src/ncr/street.js. Run it last, after anything that moves roads, buildings, walls or trees. fences.json (fences.mjs) holds the plot walls and poles made in the browser.
# items: kind -> [x cm, z cm, heading in degrees, size in percent, height above the ground in cm, ...]. fence: pieces of wall the car runs into, metres
# Nothing may stand on a carriageway (0.7 m clear of every edge), in a building, a wall or a tree, or near a junction. What does not fit is left out
import sys,gzip,glob,os,json,struct,pickle,numpy as np,shapely
from shapely.strtree import STRtree
from shapely import affinity
from shapely.ops import linemerge
D,RP=sys.argv[1:3];src=open(os.path.dirname(os.path.abspath(__file__))+'/../ncr/repair.py').read()
N='dem ground text nv hh type bn bx bz dx dz rc rf rw rn rk rd ra rb gx gz gh tx tz th px pz lt ln lx lz'.split();T16=set('dem bx bz dx dz gx gz tx tz px pz lx lz'.split());U16={'bn','rn'};U32={'ra','rb'}
exec(src[src.index('def rd(k)'):src.index('area=lambda')])
R=np.random.default_rng(5);LS=shapely.LineString;PT=shapely.Point
# ---- what is there
roads=[];blds=[];trees=[];lamps=[];ends={}
for f in sorted(glob.glob(D+'/*_*.bin')):
    k=os.path.basename(f)[:-4];ix,iz=map(int,k.split('_'));O=np.array([ix*1024+512,iz*1024+512]);t=rd(k);p=0
    for i,n in enumerate(t['rk'].astype(int)):
        P=np.c_[t['gx'][p:p+n],t['gz'][p:p+n]]/10+O;h=t['gh'][p:p+n];p+=int(n);c=int(t['rc'][i]);w=t['rw'][i]/10
        if t['rf'][i]&8 or h.max()>4 or c>9: continue
        l=LS(P);roads.append((l,w,c))
        for q in(P[0],P[-1]): ends.setdefault(tuple(np.round(q,0)),[]).append((c,w))
        if c<=4: # lamp posts as mesh.js puts them
            gap=32 if c<=2 else 38;v=gap/2;j=0
            while v<l.length:
                a=l.interpolate(max(0,v-.3));b=l.interpolate(min(l.length,v+.3));d=np.array([b.x-a.x,b.y-a.y]);d/=np.hypot(*d);q=l.interpolate(v)
                for s in(1,-1): lamps.append(PT(q.x+d[1]*s*(w/2+.75),q.y-d[0]*s*(w/2+.75)).buffer(.3))
                v+=gap;j+=1
    d=0
    for i,m in enumerate(t['nv']):
        m=int(m);q=np.zeros((m,2));q[0]=t['bx'][i],t['bz'][i];q[1:,0]=t['dx'][d:d+m-1];q[1:,1]=t['dz'][d:d+m-1];d+=m-1;blds.append(shapely.Polygon(np.cumsum(q,0)/10+O).buffer(0))
    raw=gzip.decompress(open(f'{D}/v/{k}.bin','rb').read());n=raw[0]|raw[1]<<8|raw[2]<<16;q=np.frombuffer(raw[8196:],np.uint8);g=lambda j:q[j*n:(j+1)*n].astype(int)
    trees.append(np.c_[(g(2)<<8|g(3))/2+.25+ix*1024,np.cumsum(g(0)<<8|g(1))/2+.25+iz*1024])
E=pickle.load(open(RP,'rb'))[0]
for e in E:
    if e[2]<=9 and not e[9]:
        roads.append((LS(e[8]),e[6],e[2]))
        if e[2]<=8:
            for q in(e[8][0],e[8][-1]): ends.setdefault(('m',)+tuple(np.round(q,1)),[]).append((e[2],e[6]))
roads=[r for r in roads if r[0].distance(PT(0,300))<1900];RG=[l.buffer(w/2,cap_style=2) for l,w,c in roads];RT=STRtree(RG)
J=[PT(k[-2:]).buffer(max(w for c,w in v)/2+5) for k,v in ends.items() if sum(c<=8 for c,w in v)>2];JT=STRtree(J)
ex=json.load(open(D+'/extra.json'));LM=[shapely.Polygon(s).buffer(0) for v in json.load(open(D+'/lm/index.json'))['lm'].values() for s in v['solids']]
OB=[b.buffer(.12) for b in blds]+LM+[LS([f[:2],f[2:]]).buffer(.35) for f in ex['fence']]+lamps+[LS([f[:2],f[2:]]).buffer(.3) for f in(json.load(open(sys.argv[3])) if len(sys.argv)>3 else [])];OT=STRtree(OB);WL=[LS([f[:2],f[2:]]) for f in ex['fence']+(json.load(open(sys.argv[3])) if len(sys.argv)>3 else [])];WLT=STRtree(WL);MR=[r for r in roads if r[2]<=5];MRT=STRtree([r[0] for r in MR])
def hidden(p): # behind a wall, seen from the street
    l=MR[int(MRT.nearest(p))][0];return len(WLT.query(LS([p,l.interpolate(l.project(p))]),'intersects'))>0
TR=np.concatenate(trees);TT=STRtree(shapely.points(TR))
# ---- placing. size: width, length, and the outline for the car to hit: box, line along or across, ring, nothing
S=dict(hatch=(1.75,3.8,'box'),sedan=(1.75,4.15,'box'),suv=(1.85,4.3,'box'),bike=(.56,1.92,'long'),scooter=(.56,1.82,'long'),auto=(1.35,2.7,'box'),tipper=(2.6,6.7,'box'),bench=(1.8,.6,'wide'),nopark=(1.1,.72,'wide'),barr=(1.1,.72,'wide'),cone=(.36,.36,''),tyres=(1.7,1.4,'ring'),thela=(1.15,2.4,'box'),stall=(3.4,2.6,'box'),cow=(1.0,2.4,'long'),sand=(3.4,3.4,'ring'),gravel=(3.6,3.6,'ring'),rubble=(2.6,2.6,'ring'),bricks=(1.6,1.0,'box'),keekar=(1.2,1.2,'ring'),stone=(.3,.3,''),stones=(.9,.9,''),brick=(.5,.4,''),tuft=(.3,.3,''),tank=(7.7,7.7,''),bin=(1.0,.42,'wide'),board=(1.8,.3,'wide'),stools=(1.6,1.6,''),bus=(2.5,10.4,'box'))
SMALL={'stone','stones','brick','tuft'};items={k:[] for k in S};fence=[];done=[];cell={}
def near(g):
    a,b,c,d=g.bounds;return {i for x in range(int(a//8),int(c//8)+1) for y in range(int(b//8),int(d//8)+1) for i in cell.get((x,y),())}
# how high the ground is dressed: footpaths where side.js lays them (kerb), sand elsewhere
VK=((-100,430),(-12,430));KB={'Manipal University Road':((-335,285),(-2,425)),'Vinayak Marg':VK};KL=[(LS(e[8]),e[6]/2,KB[e[7]]) for e in E if e[7] in KB and e[2]==4]
def lift(x,z):
    p=PT(x,z)
    for l,hw,(w,o) in KL:
        d=l.distance(p)
        if d<hw+1.75: q=l.interpolate(l.project(p));a,b=w if x<q.x else o;return 15 if a<q.y<b and d>hw else 4
        if w==VK[0] and d<hw+(4.6 if x<l.interpolate(l.project(p)).x else 3.4): q=l.interpolate(l.project(p));a,b=w if x<q.x else o;return 15 if a<q.y<b else 0 # poured concrete, wider
    i=RT.query(p.buffer(1.4),'intersects');return 4 if any(roads[j][2]<=8 for j in i) else 0
WHEELS={'bike','scooter','hatch','sedan','suv','auto','tipper','thela','stall','sand','gravel','rubble','bricks','tank','bench','nopark','bin','board','stools'};from campus import zones;NOCAR=shapely.union_all([LS([(-104,-126),(-91.5,-84),(-70,-26),(-58,2)]).buffer(15),LS([(-172,-345),(-200,-360)]).buffer(12)]+zones(E,1)) # the stalls and the garden gate stay in view
def put(k,x,z,a,s=1,pad=.12,force=False):
    w,l,o=S[k];w*=s;l*=s;g=affinity.translate(affinity.rotate(shapely.box(-w/2,-l/2,w/2,l/2),-np.degrees(a),origin=(0,0)),x,z);p=PT(x,z);g=p.buffer(w/2) if o=='ring' else g
    if len(RT.query(g.buffer(.70),'intersects')) or len(JT.query(g,'intersects')): return False
    if len(OT.query(g,'intersects')): return False
    if k in WHEELS and NOCAR.intersects(p): return False
    if k not in SMALL:
        if k!='tank' and not force and hidden(p): return False
        if len(TT.query(g.buffer(.45),'intersects')): return False
    q=near(g.buffer(pad))
    if any(done[i].distance(g)<pad for i in q): return False
    i=len(done);done.append(g);a0,b0,c0,d0=g.bounds
    for u in range(int(a0//8),int(c0//8)+1):
        for v in range(int(b0//8),int(d0//8)+1): cell.setdefault((u,v),[]).append(i)
    items[k]+=[round(x*100),round(z*100),round(np.degrees(a))%360,round(s*100),lift(x,z)]
    f=np.array([np.sin(a),np.cos(a)]);n=np.array([np.cos(a),-np.sin(a)]);c=np.array([x,z]);seg=lambda u,v:fence.append([round(float(t),2) for t in(*u,*v)])
    if o=='long': seg(c-f*l*.44,c+f*l*.44)
    elif o=='wide': seg(c-n*w*.47,c+n*w*.47)
    elif o:
        m=[c+n*w*.47*i+f*l*.48*j for i,j in((1,1),(1,-1),(-1,-1),(-1,1))] if o=='box' else [c+(n*np.cos(t)+f*np.sin(t))*w*.40 for t in np.arange(6)*np.pi/3]
        for i in range(len(m)): seg(m[i],m[(i+1)%len(m)])
    return True
# ---- the two streets everything happens on, from north to south
def line(name,ys):
    m=linemerge([LS(e[8]) for e in E if e[7]==name]);m=max(getattr(m,'geoms',[m]),key=lambda l:l.length);return m if m.coords[0][1]<m.coords[-1][1] else shapely.reverse(m)
MU=line('Manipal University Road',0);DK=line('Dahmi Kalan Road',0);RC=[r for r in roads if r[2]==4]
def half(l): return [max([w/2 for g,w,c in RC if g.distance(l.interpolate(s))<.6] or [4.2]) for s in np.arange(0,l.length+4,4)]
HW={id(l):half(l) for l in(MU,DK)}
def at(l,s,off): # off: metres from the edge of the road, + to the east. Gives the point, the heading of the road (southwards) and the heading away from it
    a=l.interpolate(max(0,s-.6));b=l.interpolate(min(l.length,s+.6));d=np.array([b.x-a.x,b.y-a.y]);d/=np.hypot(*d);n=np.array([d[1],-d[0]]);n=n if n[0]*(1 if abs(n[0])>.05 else 0)>=0 else -n
    if off<0:n=-n
    q=l.interpolate(s);w=HW[id(l)][int(round(s/4))]+abs(off);return q.x+n[0]*w,q.y+n[1]*w,np.arctan2(*d),np.arctan2(*n)
def span(l,z0,z1): return l.project(min((l.interpolate(v) for v in np.arange(0,l.length,1)),key=lambda p:abs(p.y-z0))),l.project(min((l.interpolate(v) for v in np.arange(0,l.length,1)),key=lambda p:abs(p.y-z1)))
jit=lambda s:R.normal()*s
def row(l,s0,s1,side,off,ang=.62,gap=.12,sc=.32): # two wheelers side by side at an angle (ang: to the street), with gaps. off: from the edge of the road to the middle of the bikes
    s=s0;n=0;turn=1 if R.random()<.5 else -1
    while s<s1:
        if R.random()<gap:
            s+=R.uniform(.8,3.2)
            if R.random()<.15: turn=-turn
            continue
        x,z,t,o=at(l,s,side*(off+abs(jit(.05))));d=np.sign((o-t+np.pi)%(2*np.pi)-np.pi);a=t+d*ang if turn>0 else t+np.pi-d*ang
        n+=put('scooter' if R.random()<sc else 'bike',x,z,a+(np.pi if R.random()<.12 else 0)+jit(.045),1,.02);s+=.60/np.sin(ang)+abs(jit(.05))
    return n
def cars(l,s0,s1,side,off,gap=(.7,2.6),fill=.8,nose=False,kinds=('hatch','hatch','suv','sedan')):
    s=s0;n=0
    while s<s1:
        k=kinds[R.integers(len(kinds))];L=S[k][0 if nose else 1]
        if R.random()<fill: x,z,t,o=at(l,s+L/2,side*(off+(S[k][1]/2 if nose else S[k][0]/2)));n+=put(k,x,z,(o if R.random()<.75 else o+np.pi)+jit(.03) if nose else t+(np.pi if side>0 else 0)*(R.random()<.85)+jit(.025))
        s+=L+(R.uniform(.55,.95) if nose else R.uniform(*gap))
    return n
def one(k,l,z,side,off,a=None,s=1): # off counts to the middle of the thing. Tries a few places round the spot that is asked for
    s0=span(l,z,z)[0]
    for d in(0,1.5,-1.5,3,-3,5,-5,8,-8,12,-12,16,-16,20,-20,25,-25):
        for e in(0,.8,1.8,3):
            x,y,t,o=at(l,s0+d,side*(off+e))
            if put(k,x,y,(o if a is None else t+a)+jit(.06),s): return True
    return False
# the water tank: the free ground nearest to where it stands
TT0=TT;TT=STRtree(shapely.points(TR[np.hypot(TR[:,0]-148,TR[:,1]-377)>60])) # trees under it do not count
tk=next(p for p in sorted(((x,z) for x in np.arange(128,170,1.) for z in np.arange(355,392,1.)),key=lambda p:np.hypot(p[0]-148,p[1]-377)) if put('tank',*p,0));TT=TT0;print('water tank',tk)
for i in range(8): # its columns
    a=(i+.5)*np.pi/4;c=np.array([tk[0]+np.cos(a)*3.4,tk[1]+np.sin(a)*3.4]);fence+=[[round(float(v),2) for v in(c[0]-.3,c[1],c[0]+.3,c[1])],[round(float(v),2) for v in(c[0],c[1]-.3,c[0],c[1]+.3)]]
# campus gate: boards and cones first, then the rows
for z in(82,96,133,147): one('nopark',MU,z,1 if z in(96,133) else -1,1.15,np.pi/2*(1 if z%2 else -1))
for z in(84.5,87,89.5,92,99,130.5,136,138.5,141,143.5): one("cone",MU,z,1 if z>95 else -1,.95)
a,b=span(MU,40,200);print('bikes at the gate',row(MU,a,b,-1,1.56,gap=.05),row(MU,*span(MU,44,150),-1,3.6,ang=1.25,gap=.07),row(MU,*span(MU,150,198),1,1.56,gap=.3))
a,b=span(MU,-60,290);print('cars',cars(MU,*span(MU,-58,-2),1,1.95,nose=True,fill=.75),cars(MU,a,b,1,1.95,fill=.7),cars(MU,*span(MU,205,285),-1,1.95,fill=.4))
print('more cars',cars(MU,*span(MU,150,288),-1,3.3,nose=True,fill=.8),cars(MU,*span(MU,152,284),1,2.2,nose=True,fill=.8),cars(MU,*span(MU,0,78),-1,3.2,nose=True,fill=.7),cars(MU,*span(MU,-170,-62),1,2.4,nose=True,fill=.45)) # nose to the verge on both sides, as from above
U_=np.array([.9354,-.3535]);V_=np.array([.3535,.9354]);from_px=[(66,140.6),(69.3,150.4),(74.9,162.9),(76.3,169.3),(80.2,177.4),(83.5,186),(86.9,196.9),(-24.6,-1.5),(-19.2,8.1),(-15.3,18.1),(-11.7,28),(-9.5,36.8),(-2.6,48),(1.9,59.5),(7,73.3)];n=0
for i,(x,z) in enumerate(from_px): # cars in the shade of the solar roofs
    for u in np.arange(-(14 if i<7 else 9),(14 if i<7 else 9)+.1,2.55):
        if R.random()<.78: k=('hatch','hatch','suv','sedan')[R.integers(4)];p=np.array([x,z])+U_*u+V_*jit(.15);n+=put(k,*p,np.arctan2(*V_)+(np.pi if R.random()<.3 else 0)+jit(.03),force=True)
print('cars under the roofs',n)
s0,s1=span(MU,-330,-60);n=0
for s in np.arange(s0+4,s1,22):
    for d in(0,1.5,-1.5,3,-3,5,-5):
        x,z,t,o=at(MU,s+d,-1.36)
        if put('bench',x,z,o+np.pi): n+=1;break
print('benches',n);row(MU,*span(MU,-80,-62),-1,3.4,ang=1.2,gap=.2);row(MU,*span(MU,-56,-28),1,1.56,gap=.15);row(MU,*span(MU,-330,-318),1,1.56,gap=.3)
# food court
print('food court',sum(row(MU,*span(MU,p,q),d,1.56,gap=.10) for p,q,d in((292,322,-1),(330,352,-1),(362,398,-1),(405,428,-1))),row(MU,*span(MU,300,318),-1,4.4,ang=1.4),cars(MU,*span(MU,322,425),-1,4.0,nose=True,fill=.35))
for z,o in((398,1.2),(400.5,1.2),(403,1.25)): one('barr',MU,z,1,o,np.pi/2)
one('thela',MU,326,-1,3.4,0);one('auto',MU,358,-1,2.8,0);one('thela',MU,402,-1,3.2,.1)
# Dahmi Kalan market
a,b=span(DK,450,960);s=a+3;c=0
while s<b: # groups in front of the shops, now one side, now the other
    d=1 if R.random()<.5 else -1;u=R.random()
    if u<.50: L=R.uniform(3,8);c+=row(DK,s,s+L,d,*((1.56,.62) if R.random()<.5 else (1.75,1.2)),gap=.08)
    elif u<.66: L=9;c+=cars(DK,s,s+5,d,1.95,fill=1,kinds=('hatch','hatch','suv'))
    elif u<.76: L=6;c+=put('auto',*(lambda q:(q[0],q[1],q[2]+(np.pi if d>0 else 0)+jit(.08)))(at(DK,s+2,d*2.75)))
    else: L=2.5
    if R.random()<.45: row(DK,s,s+L*.7,-d,1.6,ang=.8,gap=.25)
    s+=L+R.uniform(1.5,7)
print('market groups',c)
for k,l in dict(tyres=((512,1),(575,-1),(700,1),(812,1),(905,-1)),thela=((492,1),(530,-1),(560,1),(604,-1),(642,1),(715,-1),(742,1),(790,1),(846,-1),(880,1),(918,1)),auto=((470,1),(548,1),(610,1),(690,-1),(752,-1),(835,1),(893,-1),(930,1)),rubble=((585,1),(668,1),(772,-1),(858,1),(940,-1)),bricks=((590,1),(676,1),(728,-1),(866,1)),sand=((624,1),(735,1),(820,-1),(950,1)),stall=((500,-1),(618,-1),(708,1),(798,-1),(925,1)),cow=((536,1),(541,1),(655,-1),(782,1),(872,-1)),gravel=((680,-1),(945,-1))).items():
    for z,d in l:
        if not one(k,DK,z,d,{'thela':2.6,'auto':2.7,'cow':2.6,'tyres':2.4,'stall':2.5}.get(k,2.45),{'thela':jit(.1)+(0 if d>0 else np.pi),'stall':(-np.pi/2 if d>0 else np.pi/2),'auto':0 if d<0 else np.pi,'cow':jit(.8)}.get(k)): print('no room',k,z)
# down to the highway
def spot(k,x,z,a,r=12,s=1): # the nearest free place to a point
    for q in sorted(((i,j) for i in np.arange(-r,r+.1,.75) for j in np.arange(-r,r+.1,.75)),key=lambda q:np.hypot(*q)):
        if put(k,x+q[0],z+q[1],a,s): return True
    print('no room',k,x,z)
spot('auto',190,1030,.9)
for i in range(3): spot('bike',186+i*.9,1036-i*.6,2.3+jit(.08))
spot('tipper',252,1082,.88);spot('tipper',318,1106,-2.2)
for k,x,z,s in(('gravel',262,1090,1),('gravel',268,1096,.8),('sand',276,1100,1.02),('sand',240,1070,.9),('gravel',300,1116,.95),('sand',330,1128,1.02),('rubble',222,1056,1.1),('bricks',232,1066,1)): spot(k,x,z,R.uniform(0,6),14,s)
for z in(1000,1140,1175,1210,1252,1290): one('rubble' if z%4 else 'sand',DK,z,1 if z%3 else -1,2.45,s=R.uniform(.75,1))
for z in(985,1160,1240,1310): one('bike',DK,z,1,2.6,1.2)
# dry thorn on the shoulder, and along the empty stretches
for l,z0,z1,g in((DK,965,1360,9),(DK,450,960,46),(MU,-330,-62,60)):
    a,b=span(l,z0,z1);s=a
    while s<b:
        d=1 if R.random()<.5 else -1;x,z,t,o=at(l,s,d*(2.6+abs(jit(2.2))));put('keekar',x,z,R.uniform(0,6),R.uniform(.7,1.6));s+=R.exponential(g)+1.5
# ---- small things on every street: thick on the two main ones
NB=shapely.union_all([MU.buffer(300),DK.buffer(300)]);seen=set()
for e in E:
    if not 2<=e[2]<=8 or e[9]: continue
    l=LS(e[8]);w=e[6]/2;m=e[7] in('Manipal University Road','Dahmi Kalan Road')
    if not l.intersects(NB) or l.length<3: continue
    camp=e[7]=='Manipal University Road';den=(.62 if camp else 1.0) if m else .16
    for _ in range(int(l.length*2*den)):
        q=l.interpolate(R.uniform(0,l.length));u=R.random();a=R.uniform(0,6.28);s0=l.project(q);b0=l.interpolate(min(l.length,s0+.5));a0=l.interpolate(max(0,s0-.5));d=np.array([b0.x-a0.x,b0.y-a0.y]);d/=np.hypot(*d) or 1;g=1 if R.random()<.5 else -1;off=w+(.8+R.exponential(1.6) if u>.62 or e[2]>5 else 1.95+R.exponential(1.6))
        if not -340<q.y<1450: continue
        x,z=q.x+d[1]*off*g,q.y-d[0]*off*g;k='tuft' if u<.62 else 'stones' if u<.80 else 'stone' if u<.93 else 'brick'
        if k=='stone' and lift(x,z): k='stones'
        if k=='tuft' and lift(x,z) and R.random()<.8: continue
        put(k,x,z,a,R.uniform(.6,1.35) if k!='brick' else 1,.02)
# ---- campus things, after all the rest so that nothing already placed moves: bins and notice boards by the hostels, stools at the stalls. They face the road
for z in(-300,-215,-128,-40,25,88,150,212,280,345): one('bin',MU,z,-1 if z%2 else 1,1.35,None) or one('bin',MU,z,-1,1.35,None)
for z in(-20,62,128,205,300): one('board',MU,z,-1 if z in(62,205) else 1,1.9,None)
for z in(296,312,327,366,404,420): one('stools',MU,z,-1,3.0,0)
for z in(494,502,562,620,710,792,800,882,920): one('stools',DK,z,1 if z in(494,562,710,792,882,920) else -1,3.0,0)
for k in('bin','board'): items[k]=[(v+180)%360 if i%5==2 else v for i,v in enumerate(items[k])]
# the earth car park behind the wall opposite the VIP gate: rows along the wall under the keekars, a few college buses at the back. And the red benches on the footpath towards the junction
VM=line('Vinayak Marg',0);HW[id(VM)]=half(VM);n=[0,0,0]
def lot(s,off,ks,nose,fill):
    k=ks[R.integers(len(ks))]
    if R.random()<fill: x,z,t,o=at(VM,s,off);return put(k,x,z,(o if nose else t)+(np.pi if R.random()<.4 else 0)+jit(.05),force=True)
    return 0
s0,s1=span(VM,178,292)
for off,fill in((7.6,.62),(18.5,.42),(24,.34)):
    for s in np.arange(s0,s1,2.75): n[0]+=lot(s,off,('hatch','hatch','suv','sedan'),True,fill)
for s in np.arange(s0+20,s1-10,13): n[1]+=lot(s,33.5,('bus',),False,.6)
s0,s1=span(VM,372,416)
for s in np.arange(s0,s1,9): x,z,t,o=at(VM,s,2.55);n[2]+=put('bench',x,z,o+np.pi,force=True)
print('car park at the VIP gate: cars, buses',n[:2],'benches',n[2])
# the market at the junction has its own stalls and stools (market.py)
MKT=shapely.Polygon([(118,400),(131,400),(138,430),(139,452),(135,510),(118,510)]).union(shapely.Polygon([(96,575),(116,524),(131,528),(130,552),(136,556),(136,600),(122,600),(118,566),(108,578)]))
for k in('thela','stall','stools','auto','hatch','sedan','suv'): items[k]=[v for i in range(0,len(items[k]),5) if not MKT.contains(PT(items[k][i]/100,items[k][i+1]/100)) for v in items[k][i:i+5]]
items={k:v for k,v in items.items() if v};json.dump(dict(items=items,fence=fence),open(D+'/clutter.json','w'),separators=(',',':'))
print({k:len(v)//5 for k,v in items.items()},'fence',len(fence),os.path.getsize(D+'/clutter.json')//1024,'kB')
