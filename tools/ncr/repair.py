# python3 repair.py tilesdir [estates.json] -- run after split.mjs, once. Checks every footprint against the measured heights (height4m.npz) and mends what the open footprints get wrong:
#  1 a whole compound drawn as one building: replaced by the towers that really stand up inside it
#  2 heights of tall buildings: the measured height itself. Against 900 NCR buildings with recorded floors it comes to 3.0 to 3.6 m a floor; bake.py added 12 % to it
#  3 outlines drawn well beside their tower are moved onto it
#  5 splinters of a tall wall beside the real tower go too
#  4 low footprints among towers where nothing stands up at all (shadows, paving, ramps) are dropped
# estates.json: what is known of single societies (names, floors, wall colour), written by hand from published figures and from looking at the place
import sys,json,gzip,struct,glob,os,pickle,numpy as np,cv2,collections
N='dem ground text nv hh type bn bx bz dx dz rc rf rw rn rk rd ra rb gx gz gh tx tz th px pz lt ln lx lz'.split();T16=set('dem bx bz dx dz gx gz tx tz px pz lx lz'.split());U16={'bn','rn'};U32={'ra','rb'}
D=sys.argv[1];EST=json.load(open(sys.argv[2])) if len(sys.argv)>2 else {};only=sys.argv[3].split(',') if len(sys.argv)>3 else None
z=np.load('/home/claude/ncr/height4m.npz');H=z['h'];OX,OY=pickle.load(open('/home/claude/ncr/roads.pkl','rb'))[5];X0=float(z['x0'])-OX;Z0=OY-float(z['y1']);SH=7;C=collections.Counter()
tagged=set()
import duckdb;from pyproj import Transformer
c=duckdb.connect();c.execute("LOAD spatial; SET geometry_always_xy=true");r=c.execute("select st_x(st_centroid(geometry)),st_y(st_centroid(geometry)) from '/home/claude/ncr/bld.parquet' where height is not null or num_floors is not null").fetchall()
a,b=Transformer.from_crs(4326,32643,always_xy=True).transform([q[0] for q in r],[q[1] for q in r])
for x,y in zip(a,b):
    i,j=int((x-OX)//6),int((OY-y)//6)
    for u in(-1,0,1):
        for v in(-1,0,1): tagged.add((i+u,j+v))
def rd(k):
    b=gzip.decompress(open(f'{D}/{k}.bin','rb').read());t={'head':b[:8]};o=8
    for n in N: l=struct.unpack_from('<I',b,o)[0];t[n]=np.frombuffer(b[o+4:o+4+l],'<i2' if n in T16 else '<u2' if n in U16 else '<u4' if n in U32 else 'u1');o+=4+l
    t['text']=json.loads(t['text'].tobytes());return t
def wr(k,t):
    o=[t['head']]
    for n in N: b=json.dumps(t['text'],ensure_ascii=False,separators=(',',':')).encode() if n=='text' else np.asarray(t[n]).astype('<i2' if n in T16 else '<u2' if n in U16 else '<u4' if n in U32 else 'u1').tobytes();o.append(struct.pack('<I',len(b))+b)
    open(f'{D}/{k}.bin','wb').write(gzip.compress(b''.join(o),9,mtime=0))
area=lambda p:cv2.contourArea((p-p[0]).astype(np.float32))
def grid(p,sh):
    j0=int((p[:,0].min()-X0)/4)-sh-1;i0=int((p[:,1].min()-Z0)/4)-sh-1;w=int(np.ptp(p[:,0])/4)+2*sh+4;h=int(np.ptp(p[:,1])/4)+2*sh+4;S=H[i0:i0+h,j0:j0+w]
    if i0<0 or j0<0 or S.shape!=(h,w): return None
    m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[np.int32(np.round(((p-[X0,Z0])/4-.5-[j0,i0])*16))],1,shift=4);return S.astype(np.float32)/2,m,i0,j0
YY,XX=np.mgrid[-SH:SH+1,-SH:SH+1];PEN=np.hypot(YY,XX)*.6
def fit(p): # height of a tall building, and how far its outline stands off
    g=grid(p,SH)
    if g is None: return None
    S,m,_,_=g;k=m[SH:-SH,SH:-SH].astype(np.float32)
    if k.sum()<3: return None
    R=cv2.matchTemplate(S,k,cv2.TM_CCORR)/k.sum();n=np.unravel_index(np.argmax(R-PEN),R.shape);q=S[SH:-SH,SH:-SH][k>0];h0=np.percentile(q,85);v=S[n[0]:n[0]+k.shape[0],n[1]:n[1]+k.shape[1]][k>0];h=np.percentile(v,85)
    if h0<.45*h: return h0,0,0,1,1,np.percentile(q,90) # a low block beside a tower is not that tower
    return h,(n[1]-SH)*4,(n[0]-SH)*4,(q>.4*h).mean(),(v>.4*h).mean(),np.percentile(q,90)
def tower(cx,cz,L,W,a): # plan of a slab block: recesses in the long sides, where the lifts and the wet walls are
    u,v=L/2,W/2;n=min(2.4,W*.12);g=min(3.2,L*.11);P=[(-u,-v),(-g,-v),(-g,-v+n),(g,-v+n),(g,-v),(u,-v),(u,v),(g,v),(g,v-n),(-g,v-n),(-g,v),(-u,v)];c,s=np.cos(a),np.sin(a);return np.array([(cx+x*c-y*s,cz+x*s+y*c) for x,y in P])
def split(p): # the separate towers inside a compound outline
    S,m,i0,j0=grid(p,1);k=(S>max(8,.42*np.percentile(S[m>0],97)))&(cv2.dilate(m,np.ones((3,3),np.uint8))>0);q=cv2.minAreaRect(p.astype(np.float32));a0=np.radians(q[2]);n,lab,st,_=cv2.connectedComponentsWithStats(k.astype(np.uint8),connectivity=4);O=[]
    for i in range(1,n):
        if st[i,4]<9: continue
        y,x=np.nonzero(lab==i);P=np.c_[X0+(x+j0+.5)*4,Z0+(y+i0+.5)*4];hh=S[y,x];c,s=np.cos(a0),np.sin(a0);U=P@[c,s];V=P@[-s,c]
        lu,lv=np.ptp(U)+4,np.ptp(V)+4;fill=len(P)*16/(lu*lv)
        def cut(U,V,P,hh,dep=0): # an L or a chain falls apart into its arms
            lu,lv=np.ptp(U)+4,np.ptp(V)+4;fill=len(U)*16/(lu*lv)
            if len(U)<8: return
            if fill<.55 and dep<4:
                best=None
                for ax,Q in((0,U),(1,V)):
                    for t in np.arange(Q.min()+10,Q.max()-8,4):
                        l=Q<t;A=sum((np.ptp(U[w])+4)*(np.ptp(V[w])+4) for w in(l,~l))
                        if best is None or A<best[0]: best=(A,l)
                if best: 
                    for w in(best[1],~best[1]): cut(U[w],V[w],P[w],hh[w],dep+1)
                    return
            L,W,al=(lu,lv,U) if lu>=lv else (lv,lu,V);n=max(1,int(round(L/(1.25*max(W,24)))));lo=al.min()-2
            for t in range(n):
                w=(al>=lo+L*t/n)&(al<lo+L*(t+1)/n+(t==n-1))
                if w.sum()<6: continue
                uu,vv=(U[w].min()+U[w].max())/2,(V[w].min()+V[w].max())/2;a,b=np.ptp(U[w])+4,np.ptp(V[w])+4;f=np.sqrt(min(1,w.sum()*16/(a*b))) # the raster spreads an edge over half a cell
                O.append((tower(uu*c-vv*s,uu*s+vv*c,max(a,b)*f-(2 if n>1 else 1),min(a,b)*f-1,a0+(0 if a>=b else np.pi/2)),float(np.percentile(hh[w],85))))
        cut(U,V,P,hh)
    low=((S>6)&(cv2.dilate(k.astype(np.uint8),np.ones((3,3),np.uint8))==0)&(m>0)).astype(np.uint8);n,lab,st,_=cv2.connectedComponentsWithStats(low,connectivity=4)
    for i in range(1,n): # club houses and the like
        if st[i,4]>=16: y,x=np.nonzero(lab==i);w=cv2.minAreaRect(np.float32(np.c_[X0+(x+j0+.5)*4,Z0+(y+i0+.5)*4]));O.append((cv2.boxPoints(w).astype(float),float(np.percentile(S[y,x],85))))
    return O
inside=lambda R,x,y:cv2.pointPolygonTest(np.array(R,np.float32),(float(x),float(y)),False)>=0
def do(k):
    ix,iz=map(int,k.split('_'));t=rd(k);cx,cz=ix*1024+512,iz*1024+512;nb=len(t['nv']);B=[];d=0;st=C.copy();names=t['text']['n']
    for i in range(nb):
        n=int(t['nv'][i]);q=np.zeros((n,2));q[0]=t['bx'][i],t['bz'][i];q[1:,0]=t['dx'][d:d+n-1];q[1:,1]=t['dz'][d:d+n-1];d+=n-1;B.append([np.cumsum(q,0)/10+[cx,cz],t['hh'][i]/2,int(t['type'][i]),int(t['bn'][i])])
    E=[e for e in EST.get('estates',[]) if any(abs(p[0]-cx)<900 and abs(p[1]-cz)<900 for p in e['poly'])];tall=[b[0].mean(0) for b in B if b[1]>30];tall=np.array(tall) if tall else np.zeros((0,2));O=[];big=np.array([b[0].mean(0) for b in B if b[1]>20 and area(b[0])>=300])
    RD=np.zeros((1024,1024),np.uint8);j=0
    for i in range(len(t['rk'])):
        n=int(t['rk'][i]);q=np.c_[t['gx'][j:j+n],t['gz'][j:j+n]]/10+512;j+=n
        if t['rc'][i]<=8 and not t['rf'][i]&12: cv2.polylines(RD,[np.int32(q*16)],False,1,2,cv2.LINE_8,4)
    def onroad(p): m=np.zeros_like(RD);cv2.fillPoly(m,[np.int32((p-[cx-512,cz-512])*16)],1,cv2.LINE_8,4);return int((m&RD).sum())
    def fitin(p): # a tower may not stand on a street: draw it in a little, or let it go
        c=p.mean(0)
        for f in(1,.85,.7,.55):
            if onroad(c+(p-c)*f)<5: return c+(p-c)*f
    def sid(s):
        if s not in names: names.append(s)
        return names.index(s)+1
    for p,h,ty,nm in B:
        m=(p.min(0)+p.max(0))/2;A=area(p);ce=p.mean(0)
        if any(inside(e['poly'],*ce) for e in EST.get('clear',[]) and [dict(poly=q) for q in EST['clear']]): C['cleared']+=1;continue
        tg=(int(m[0]//6),int(m[1]//6)) in tagged
        if A>3500 and h>9 and ty not in(3,5):
            g=grid(p,1)
            if g is not None:
                v=g[0][g[1]>0];top=np.percentile(v,97)
                if (top>27 or top>18 and A>15000) and (v<4).mean()>.42 and (v<.35*top).mean()>.5:
                    Q=[(b,h_) for a,h_ in split(p) for b in[fitin(a)] if b is not None]
                    if len(Q)>1: C['slab']+=1;C['towers out of slabs']+=len(Q);M=max(range(len(Q)),key=lambda i:Q[i][1]);nm=0 if any(names[nm-1]==e.get('name') for e in E) else nm;O+=[[a,b,(ty if ty==2 else 1) if b>16 else 0,nm if i==M else 0] for i,(a,b) in enumerate(Q)];continue
        if not tg and A>120 and h>17:
            f=fit(p)
            if f and f[0]>14:
                if f[3]<.45 and f[4]>.8 and np.hypot(f[1],f[2])>7 and onroad(p+[f[1],f[2]])<=onroad(p)+3: p=p+[f[1],f[2]];C['moved']+=1
                h=f[0];C['height']+=1
        elif h<4.5 and A<1500 and len(tall) and not nm and ty in(0,3,4,7) and np.min(np.hypot(*(tall-ce).T))<75:
            f=fit(p) if A>20 else None;g=grid(p,0)
            if g is not None and (g[1]>0).any() and np.percentile(g[0][g[1]>0],90)<1.6: C['nothing there']+=1;continue
        if h>20 and A<200 and not nm and big.size and np.min(np.hypot(*(big-ce).T))<60: C['splinter']+=1;continue
        O.append([p,h,ty,nm])
    for a in EST.get('add',[]):
        q=np.array(a['p'],float);m=q.mean(0)
        if int(m[0]//1024)==ix and int(m[1]//1024)==iz: O.append([q,a['h'],a['t'],sid(a['name']) if a.get('name') else 0]);C['added']+=1
    T=[b for b in O if b[1]>20];twin={id(a) for a in T for b in T if a is not b and area(a[0])<.6*area(b[0]) and not a[3] and inside(b[0],*a[0].mean(0)) and np.hypot(*(a[0].mean(0)-b[0].mean(0)))<90} if len(T)<900 else set();C['twin']+=len(twin);O=[b for b in O if id(b) not in twin]
    est=[]
    for e in E:
        done=set()
        for b in O:
            ce=b[0].mean(0)
            if b[2]==8 or not inside(e['poly'],*ce): continue
            if b[1]>20: b[2]=e.get('t',1)
            if b[1]>20 or e.get('all'):
                fl=0
                if e.get('floors') and b[1]>20: fl=min(max(e['floors']),max(min(e['floors']) if len(e['floors'])>1 else 1,round(b[1]/3.45))) 
                pt=ce if inside(b[0],*ce) else next((w for w in (b[0]*.5+np.roll(b[0],-2,0)*.5) if inside(b[0],*w)),ce);est+=[round((pt[0]-cx)*10),round((pt[1]-cz)*10),e['paint'],e['seed'],fl]
        big=[b for b in O if b[1]>20 and inside(e['poly'],*b[0].mean(0))]
        if e.get('name') and big and not any(b[3] and names[b[3]-1]==e['name'] for b in O):
            at=e.get('at',[cx,cz]);b=min(big,key=lambda b:np.hypot(*(b[0].mean(0)-at)));own=min(((np.hypot(*(b[0].mean(0)-at)))),1e9)
            if own<60: b[3]=sid(e['name'])
    if C==st: return
    for q in O:
        p=q[0]
        if np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])<0: q[0]=p[::-1]
    I=[np.round((q[0]-[cx,cz])*10).astype(int) for q in O];t['nv']=[len(i) for i in I];t['hh']=[int(min(255,round(q[1]*2))) for q in O];t['type']=[q[2] for q in O];t['bn']=[q[3] for q in O];t['bx']=[i[0,0] for i in I];t['bz']=[i[0,1] for i in I];t['dx']=np.concatenate([np.diff(i[:,0]) for i in I]) if I else [];t['dz']=np.concatenate([np.diff(i[:,1]) for i in I]) if I else []
    if est: t['text']['e']=est
    wr(k,t)
if __name__=='__main__':
    K=only or sorted(os.path.basename(f)[:-4] for f in glob.glob(D+'/*_*.bin'));
    def job(k): C.clear();do(k);return dict(C)
    import multiprocessing as mp;cv2.setNumThreads(1);T=collections.Counter()
    with mp.get_context('fork').Pool(2) as p:
        for r in p.imap_unordered(job,K,8): T.update(r)
    print(dict(T))
