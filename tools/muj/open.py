# Opens up the ground round the Old Mess and Academic Blocks 1 and 2: python3 open.py publicdir   (after models.py; run beside osm/)
# From above there is an open lawn before the steps, a paved lane on both sides of the mess and one row of trees along each academic block, nothing more. Trees that were filled in between go
import sys,gzip,struct,json,numpy as np,shapely
sys.argv=sys.argv[:2];from osm import read
P=sys.argv[1];Nn,NT,W,Wd,REL=read();ring=lambda i:shapely.Polygon([Nn[n] for n in Wd[i][2]]).buffer(0);U=np.array([.9354,-.3535]);V=np.array([.3535,.9354]);C=np.array([176.,36.6])
box=lambda c,a0,a1,b0,b1:shapely.Polygon([np.array(c)+U*a+V*b for a,b in((a0,b0),(a1,b0),(a1,b1),(a0,b1))])
mess=ring('1162173991');ab=[ring('1165313085'),ring('1165312335')];courts=shapely.union_all([shapely.Polygon(i) for g in ab for i in getattr(g,'interiors',[])]+[ring('1165313084'),ring('1165312334')])
BARE=shapely.union_all([box(C,-36,36,-20,13.5),mess.buffer(8.5)]) # no tree at all
BARE=shapely.union_all([BARE,shapely.Polygon([(225,196),(255,185),(259.5,192),(253,210),(240,238),(232,231),(229,218)])]) # the VIP gate, its forecourt and the mast are open to the street
BARE=shapely.union_all([BARE,box((0,0),-42,-11,100,146)]) # the Main Gate with its courts
BARE=shapely.union_all([BARE,box((0,0),-97,-71,-74,-44),box((0,0),-105,-73,-215,-98),box((0,0),-76,-44,100,141)]) # the fence before B8 and B9, and the Hostel Gate
BARE=shapely.union_all([BARE,box((0,0),-214,-44,266.5,276.5),box((0,0),-64,-34,254,288)]) # the gate of Joggers Park and its lane
A3=ring('1244851612')
BARE=shapely.union_all([BARE,box((0,0),171,188.5,-197,-78),box((0,0),98,127,-82,-48)]) # the lawn before the Lecture Hall Complex and the corner of Academic Block 3
BARE=shapely.union_all([BARE,box((0,0),121,182,103,131.5),box((0,0),118.3,124.1,-42,104),box((0,0),179.9,185.7,-42,104)]) # the oval court and the strip of palms before the lawn
HM,HD=ring('1141643445'),ring('1356153775') # the two messes of the hostels: open in front, a few trees round them
BARE=shapely.union_all([BARE,HM.buffer(9),HD.buffer(5),shapely.Polygon([(-229,188),(-190,174),(-184,190),(-224,205)]),shapely.Polygon([(-276,126),(-244,117),(-234,134),(-247,139),(-229,188),(-243,193),(-272,150)])])
THIN=shapely.union_all([g.buffer(20) for g in ab]+[A3.buffer(14).difference(box((0,0),112,126,-200,-130))]+[mess.buffer(24),HM.buffer(22),HD.buffer(16)]).difference(shapely.union_all([BARE,courts])) # one here and there
def pick(X,Z):
    k=~shapely.contains_xy(BARE,X,Z);t=shapely.contains_xy(THIN,X,Z)&k;K=[]
    for i in np.flatnonzero(t):
        if all((X[i]-a)**2+(Z[i]-b)**2>144 for a,b in K): K.append((X[i],Z[i]))
        else: k[i]=False
    return k
N='dem ground text nv hh type bn bx bz dx dz rc rf rw rn rk rd ra rb gx gz gh tx tz th px pz lt ln lx lz'.split();c=0
for t in('0_-1','0_0','-1_0','-1_-1'):
    ix,iz=map(int,t.split('_'));f=f'{P}/{t}.bin';b=gzip.decompress(open(f,'rb').read());o=8;D={}
    for n in N: l=struct.unpack_from('<I',b,o)[0];D[n]=b[o+4:o+4+l];o+=4+l
    x,z=[np.frombuffer(D[n],'<i2') for n in('tx','tz')];q=pick(ix*1024+512+x/10,iz*1024+512+z/10)
    if not q.all(): D['tx']=x[q].tobytes();D['tz']=z[q].tobytes();D['th']=np.frombuffer(D['th'],'u1')[q].tobytes();open(f,'wb').write(gzip.compress(b[:8]+b''.join(struct.pack('<I',len(D[n]))+D[n] for n in N),9,mtime=0))
    v=f'{P}/v/{t}.bin';g=gzip.decompress(open(v,'rb').read());m=struct.unpack_from('<I',g)[0]&0xffffff;u=[np.frombuffer(g,'u1',m,8196+i*m) for i in range(5)];vz=np.cumsum(u[0].astype(int)*256+u[1]);vx=u[2].astype(int)*256+u[3];w=pick(ix*1024+vx/2+.25,iz*1024+vz/2+.25);c+=int((~w).sum())
    if not w.all(): dz=np.diff(vz[w],prepend=0).astype(np.uint16);vx=vx[w];open(v,'wb').write(gzip.compress(struct.pack('<I',int(w.sum()))+g[4:8196]+b''.join(i.astype('u1').tobytes() for i in(dz>>8,dz&255,vx>>8,vx&255,u[4][w])),7,mtime=0))
print('trees taken out round the messes',c)
