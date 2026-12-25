# The square pits for trees in the concrete footpaths of Vinayak Marg, one every 9 m. The street shader (PATH in src/ncr/soil.js) cuts them at 9 (k + 1/2) metres from the start of each piece of street, 1.2 m behind the kerb: the same places are worked out here
# pits(publicdir) gives [x, z, outward x, outward z, west, young]. young: a sapling in a wire guard, which models.py builds
# python3 pits.py publicdir   moves the street trees into them. Run it after models.py and before clutter.py; it can be run again
import sys,gzip,struct,json,numpy as np,shapely
N='dem ground text nv hh type bn bx bz dx dz rc rf rw rn rk rd ra rb gx gz gh tx tz th px pz lt ln lx lz'.split();NAME='Vinayak Marg'
def tile(f):
    b=gzip.decompress(open(f,'rb').read());o=8;D={}
    for n in N: l=struct.unpack_from('<I',b,o)[0];D[n]=b[o+4:o+4+l];o+=4+l
    return b[:8],D
ends=lambda west:(-100,430) if west else (-12,430) # as kerb() in src/ncr/side.js
def streets(P): # the pieces as the tiles hold them: points, half width
    for k in json.load(open(P+'/tiles.json')):
        ix,iz=map(int,k.split('_'));_,D=tile(f'{P}/{k}.bin');T=json.loads(D['text']);names=T['n'];rn=np.frombuffer(D['rn'],'<u2');rf=np.frombuffer(D['rf'],'u1');rw=np.frombuffer(D['rw'],'u1');rk=np.frombuffer(D['rk'],'u1').astype(int);gx,gz=[np.frombuffer(D[n],'<i2') for n in('gx','gz')];p=0
        for i,n in enumerate(rk):
            if rn[i] and names[rn[i]-1]==NAME and not rf[i]&8: yield np.c_[gx[p:p+n]/10+ix*1024+512,gz[p:p+n]/10+iz*1024+512],rw[i]/20
            p+=n
def pits(P):
    O=[]
    for C,hw in streets(P):
        d=np.diff(C,axis=0);l=np.hypot(*d.T);v=np.r_[0,np.cumsum(l)]
        for s in np.arange(4.5,v[-1],9):
            i=min(len(l)-1,int(np.searchsorted(v,s)-1));t=d[i]/max(l[i],1e-6);c=C[i]+t*(s-v[i])
            for sd in(1,-1):
                o=np.array([t[1],-t[0]])*sd;west=o[0]<0;z0,z1=ends(west)
                if not z0<c[1]<z1 or west and 184<c[1]<234 or s<6 or s>v[-1]-6: continue # no trees in the forecourt of the gate
                q=c+o*(hw+1.11);O.append([*q,*o,bool(west),(int(s//9)*5+(3 if west else 0))%8==1])
    return O
if __name__=='__main__':
    P=sys.argv[1];Q=pits(P);S=[(shapely.LineString(C),hw) for C,hw in streets(P)];Z=[]
    for west in(0,1): # the footpaths and the walls behind them
        z0,z1=ends(west);Z+=[shapely.clip_by_rect(shapely.LineString(l.coords).buffer((hw+(5.9 if west else 5.0))*g,single_sided=True,cap_style=2),-9e3,z0-3,9e3,z1) for l,hw in S for g in(1,-1) if (shapely.LineString(l.coords).buffer(g,single_sided=True).centroid.x<l.centroid.x)==bool(west)]
    Z=shapely.union_all(Z);shapely.prepare(Z);out=n=0;r=np.random.default_rng(3);H=[4 if q[5] else int(r.integers(5,9)) for q in Q]
    kind=lambda a,b:(np.sin((a*1.3-b)*91.7)*43758.5)%1 # view.js picks the kind of tree by this number, neem from .24 up: half a metre to one side makes sure of it
    Q=[next(((a,b) for u,w in((0,0),(.5,0),(-.5,0),(0,.5),(0,-.5),(.5,.5),(-.5,-.5)) for a,b in((np.round((q[0]-.25)*2)/2+.25+u,np.round((q[1]-.25)*2)/2+.25+w),) if kind(a,b)>.25),(q[0],q[1])) for q in Q]
    for k in json.load(open(P+'/tiles.json')):
        ix,iz=map(int,k.split('_'));f=f'{P}/{k}.bin';h,D=tile(f);x,z=[np.frombuffer(D[a],'<i2') for a in('tx','tz')];q=~shapely.contains_xy(Z,ix*1024+512+x/10,iz*1024+512+z/10)
        if not q.all(): D['tx']=x[q].tobytes();D['tz']=z[q].tobytes();D['th']=np.frombuffer(D['th'],'u1')[q].tobytes();open(f,'wb').write(gzip.compress(h+b''.join(struct.pack('<I',len(D[a]))+D[a] for a in N),9,mtime=0))
        v=f'{P}/v/{k}.bin';g=gzip.decompress(open(v,'rb').read());m=struct.unpack_from('<I',g)[0]&0xffffff;u=[np.frombuffer(g,'u1',m,8196+i*m).astype(int) for i in range(5)];vz=np.cumsum(u[0]*256+u[1]);vx=u[2]*256+u[3];w=~shapely.contains_xy(Z,ix*1024+vx/2+.25,iz*1024+vz/2+.25)
        A=[(round((p[1]-iz*1024-.25)*2),round((p[0]-ix*1024-.25)*2),t) for p,t in zip(Q,H) if ix*1024<=p[0]<ix*1024+1023 and iz*1024<=p[1]<iz*1024+1023]
        if w.all() and not A: continue
        out+=int((~w).sum());n+=len(A);L=np.array(sorted([*zip(vz[w].tolist(),vx[w].tolist(),u[4][w].tolist()),*A]));dz=np.diff(L[:,0],prepend=0);open(v,'wb').write(gzip.compress(struct.pack('<I',len(L))+g[4:8196]+b''.join(i.astype('u1').tobytes() for i in(dz>>8,dz&255,L[:,1]>>8,L[:,1]&255,L[:,2])),7,mtime=0))
    print('Vinayak Marg: trees taken out',out,'put into pits',n)
