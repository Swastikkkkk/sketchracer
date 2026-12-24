# python3 places.py ncrdir [tile,tile] -- run last, once, on the tiles of the famous places (after repair.py and street_trees.py). What the open footprints, ground classes and canopy map get wrong around the monuments.
# Every rule is written down here with its reason; outlines come from OpenStreetMap (osm.json) or are drawn round what is to go
import sys,json,gzip,struct,os,numpy as np,cv2,shapely,collections
HERE=os.path.dirname(os.path.abspath(__file__));src=open(HERE+'/repair.py').read();D=sys.argv[1];N='dem ground text nv hh type bn bx bz dx dz rc rf rw rn rk rd ra rb gx gz gh tx tz th px pz lt ln lx lz'.split();T16=set('dem bx bz dx dz gx gz tx tz px pz lx lz'.split());U16={'bn','rn'};U32={'ra','rb'}
exec(src[src.index('def rd(k)'):src.index('area=lambda')]);OSM={k:shapely.Polygon(v) for k,v in json.load(open(HERE+'/osm.json')).items() if len(v)>3};C=collections.Counter()
box=lambda a,b,c,d:shapely.box(a,b,c,d);ngon=lambda x,z,r:shapely.Point(x,z).buffer(r)
AX=shapely.LineString([(-1640,-53.1),(-185,-1)]) # Kartavya Path
CLEAR=[ # footprints of tents, stages and shadows that are not buildings: (region, largest area to drop)
    (box(632,-5012,792,-4700),2500),(box(632,-4700,768,-4290),2500), # Red Fort: exhibition tents on the lawns before the wall
    (ngon(158,2,90),900),(ngon(346.8,11.6,90),900),(shapely.Polygon([(330,-190),(395,-190),(395,-115),(330,-115)]),5000),(shapely.Polygon([(280,140),(400,140),(400,215),(280,215)]),5000), # India Gate lawns and the War Memorial: marquees of the building years
    (box(1195,-600,1480,-385),420), # Pragati Maidan: event tents on the paved court
    (AX.buffer(75),260), # stalls on the avenue
    (OSM['w1024183243'].buffer(15),900)]
TREELESS=[AX.buffer(17),box(-190,-26,130,24),ngon(158,2,56),OSM['w1024184355'].buffer(5), # the view along the avenue, round the arch and in the memorial's rings
    box(632,-4808,800,-4752),box(742,-4838,808,-4722), # the paved approach and forecourt of Lahori Gate
    OSM['w28211959'].difference(OSM['w164801126']),OSM['w88213593'].buffer(16),OSM['w88213597'].buffer(16),ngon(-3405.5,6703,17),shapely.Polygon([(-3420,6716),(-3392,6708),(-3390,6742),(-3412,6750)]), # lake and madrasa of Hauz Khas, the lawn before the tomb
    ngon(-4130,9887,22),OSM['w476004361'].buffer(9),box(-4192,9826,-4128,9884), # Qutub Minar, the gate and the mosque court
    OSM['w1248079205'].buffer(4),OSM['w1248079198'].buffer(6),OSM['w839844482'].buffer(-6),OSM['w223456540'].buffer(6)]
GROUND=[(box(740,-5140,812,-4720),5,1),(box(740,-4722,800,-4290),5,1)] # the fort's moat has been dry since 1857: grass, not water. (region, from, to)
LAKES=[(OSM['w28211959'],12.2)] # bed under the level water of the Hauz Khas model
VILLAGE=box(-3376,6455,-3222,6660) # Hauz Khas Village: whole blocks were drawn as single houses. Split into plots of 7 to 9 m of front; each plot keeps the height measured over it (4 m grid)
z=np.load('/home/claude/ncr/height4m.npz');H=z['h'];import pickle;OX,OY=pickle.load(open('/home/claude/ncr/roads.pkl','rb'))[5];X0=float(z['x0'])-OX;Z0=OY-float(z['y1'])
def measured(p): c=np.array(p.centroid.coords[0]);i,j=int((c[1]-Z0)/4),int((c[0]-X0)/4);return float(np.percentile(H[i-1:i+2,j-1:j+2],70))/2
def plots(p,rng):
    q=np.array(p.minimum_rotated_rectangle.exterior.coords)[:4];e=q[1]-q[0];f=q[3]-q[0];L,W=np.hypot(*e),np.hypot(*f);e/=L;f/=W
    if L<W: e,f,L,W,q=f,e,W,L,q
    o=q[0];m=max(1,int(round(W/13.5)));O=[]
    for r in range(m):
        x=0.
        while x<L-1:
            w=min(rng.uniform(7,9.5),L-x);w=L-x if L-x-w<4 else w;c=shapely.Polygon([o+e*(x+a*w)+f*(W*(r+b)/m) for a,b in((0,0),(1,0),(1,1),(0,1))]).intersection(p);x+=w;c=max(c.geoms,key=lambda g:g.area) if hasattr(c,'geoms') and len(c.geoms) else c
            if c.geom_type=='Polygon' and c.area>18: O.append(c)
    return O
def do(k):
    ix,iz=map(int,k.split('_'));t=rd(k);cx,cz=ix*1024+512,iz*1024+512;T=box(cx-512,cz-512,cx+512,cz+512);t={a:(b if a in('head','text') else np.array(b)) for a,b in t.items()};B=[];d=0;rng=np.random.default_rng(5)
    for i in range(len(t['nv'])):
        n=int(t['nv'][i]);q=np.zeros((n,2));q[0]=t['bx'][i],t['bz'][i];q[1:,0]=t['dx'][d:d+n-1];q[1:,1]=t['dz'][d:d+n-1];d+=n-1;q=np.cumsum(q,0)/10+[cx,cz];p=shapely.Polygon(q);p=p if p.is_valid else p.buffer(0);c=p.centroid
        if any(p.area<m and g.contains(c) for g,m in CLEAR): C['cleared']+=1;continue
        if VILLAGE.contains(c) and p.area>420 and k=='-4_6':
            for s in plots(p,rng): h=np.clip(measured(s),10,17.5);h=round(h/3.2)*3.2+rng.choice([.6,1.0,1.4]);B.append([np.array(s.exterior.coords)[:-1],h,4 if rng.random()<.6 else 0,0]);C['plots']+=1
            continue
        B.append([q,min(17.5,t['hh'][i]/2) if VILLAGE.contains(c) else t['hh'][i]/2,int(t['type'][i]),int(t['bn'][i])])
    for q in B:
        p=q[0]
        if np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])<0: q[0]=p[::-1]
    I=[np.round((q[0]-[cx,cz])*10).astype(int) for q in B];t['nv']=[len(i) for i in I];t['hh']=[int(min(255,round(q[1]*2))) for q in B];t['type']=[q[2] for q in B];t['bn']=[q[3] for q in B];t['bx']=[i[0,0] for i in I];t['bz']=[i[0,1] for i in I];t['dx']=np.concatenate([np.diff(i[:,0]) for i in I]);t['dz']=np.concatenate([np.diff(i[:,1]) for i in I])
    g=t['ground'].reshape(512,512)
    for r,a,b in GROUND:
        if r.intersects(T): m=np.zeros((512,512),np.uint8);cv2.fillPoly(m,[np.int32((np.array(r.exterior.coords)-[cx-512,cz-512])/2)],1);C['ground']+=int(((g==a)&(m>0)).sum());g[(g==a)&(m>0)]=b
    e=t['dem'].reshape(17,17)
    for r,y in LAKES:
        for i in range(17):
            for j in range(17):
                if r.contains(shapely.Point(cx-512+j*64,cz-512+i*64)): e[i,j]=round(y*10);C['bed']+=1
    wr(k,t);f=f'{D}/v/{k}.bin';raw=gzip.decompress(open(f,'rb').read());n=raw[0]|raw[1]<<8|raw[2]<<16;q=np.frombuffer(raw[4+8192:],np.uint8);G=lambda j:q[j*n:(j+1)*n].astype(int);Z=np.cumsum(G(0)<<8|G(1));X=G(2)<<8|G(3);HT=G(4);P=shapely.points(ix*1024+(X+.5)/2,iz*1024+(Z+.5)/2);R=[r for r in TREELESS if r.intersects(T)];keep=np.ones(n,bool)
    if R: keep&=~shapely.contains(shapely.union_all(R),P)
    keep&=g[np.clip(Z//4,0,511),np.clip(X//4,0,511)]!=5;C['trees']+=int((~keep).sum());X,Z,HT=X[keep],Z[keep],HT[keep];dz=np.diff(np.r_[0,Z]);m=len(X);b=bytes([m&255,m>>8&255,m>>16,raw[3]])+raw[4:4+8192]+b''.join(np.asarray(w).astype(np.uint8).tobytes() for w in(dz>>8,dz&255,X>>8,X&255,HT));open(f,'wb').write(gzip.compress(b,9,mtime=0))
TILES='-4_6 0_-5 0_-1 0_0 -1_-1 -1_0 -2_-1 -2_0 1_-1 -5_9 -4_9 -3_-2 -2_-2'.split()
if __name__=='__main__':
    for k in (sys.argv[2].split(',') if len(sys.argv)>2 else TILES): C.clear();do(k);print(k,dict(C))
