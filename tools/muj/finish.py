# Last step for the baked tiles: what is known of single buildings goes into them, then the overview map, the picture of the land round about, the place names and the extra data the game asks for. python3 finish.py publicdir
import sys,os,json,gzip,struct,numpy as np,cv2,pickle,shapely
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from osm import *;from campus import *
O=sys.argv[1];src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../ncr/repair.py')).read();D=O
N='dem ground text nv hh type bn bx bz dx dz rc rf rw rn rk rd ra rb gx gz gh tx tz th px pz lt ln lx lz'.split();T16=set('dem bx bz dx dz gx gz tx tz px pz lx lz'.split());U16={'bn','rn'};U32={'ra','rb'};exec(src[src.index('def rd(k)'):src.index('area=lambda')])
EST=json.load(open('est.json'))
# a tile knows only its own streets: those of the tiles next door that come within 14 m of its border go in as bare lines ('o': x0 z0 x1 z1 half width in decimetres from the middle, class), so that nothing is put on them either
RD=[(e[8],e[6]/2,e[2]) for e in pickle.load(open('roads.pkl','rb'))[0] if e[2]<=9 and e[5]==0];SG=np.array([(*a,*b,w,c) for P,w,c in RD for a,b in zip(P[:-1],P[1:])]);RS=shapely.STRtree([shapely.LineString(P).buffer(w+(1.6 if c<=5 else .9),cap_style=2) for P,w,c in RD]);gone=0
OPEN=[(126,562,24),(124,582,14),(108,546,20),(130,540,16),(648,1412,10),(631,1389,8)]+[(x,z,r+9) for _,_,x,z,r in hot(pickle.load(open('roads.pkl','rb'))[0])]+[(x,z,22) for x,z in GATES]+[(-10,872,16),(-195,-585,22),(-200,-556,16),(250,1034,22),(215,1012,18),(-172,-396,16)]+[(690,1441,30),(735,1421,30),(780,1402,30),(812,1388,24)]+[(*HK,60),(-186,-359,24),(-172,-353,14),(-92,-95,26),(-66,-26,22)] # no plot wall in front of these
from grounds import plots,CR,GHSP,COLP;NEW=len(GHSP)+len(COLP);PLOTS=plots(*(lambda q:(q[0],q[2],q[3]))(read()));print('lawns and courts',len(PLOTS))
def clear(X,Z): b=np.ones(len(X),bool);b[np.unique(RS.query(shapely.points(X,Z),'intersects')[0])]=False;return b
for k in json.load(open('tiles/index.json')):
    ix,iz=map(int,k.split('_'));t=rd(k);e=[]
    for x,z,p,s,f in EST:
        if ix*1024-20<=x<ix*1024+1044 and iz*1024-20<=z<iz*1024+1044: e+=[round((x-ix*1024-512)*10),round((z-iz*1024-512)*10),p,s,f]
    t['text']['e']=e;cx,cz=ix*1024+512,iz*1024+512
    bx=shapely.box(cx-512,cz-512,cx+512,cz+512);rim=bx.buffer(14);o=[] # only what lies beyond the border: streets are cut there
    for q in SG[(np.minimum(SG[:,0],SG[:,2])<cx+526)&(np.maximum(SG[:,0],SG[:,2])>cx-526)&(np.minimum(SG[:,1],SG[:,3])<cz+526)&(np.maximum(SG[:,1],SG[:,3])>cz-526)]:
        for g in shapely.get_parts(shapely.LineString([q[:2],q[2:4]]).intersection(rim).difference(bx)):
            if g.geom_type=='LineString' and g.length>.2: (x0,z0),(x1,z1)=g.coords[0],g.coords[-1];o+=[int(round(v)) for v in((x0-cx)*10,(z0-cz)*10,(x1-cx)*10,(z1-cz)*10,q[4]*10,q[5])]
    t['text']['o']=o
    t['text']['k']=[[round(float(v),1) for v in q] for q in OPEN if abs(q[0]-cx)<620 and abs(q[1]-cz)<620]
    G=np.frombuffer(np.asarray(t['ground'],np.uint8).tobytes(),np.uint8).copy().reshape(512,512);gx,gz=np.meshgrid(np.arange(512)*2+1.+ix*1024,np.arange(512)*2+1.+iz*1024);d=np.hypot(gx-CR[0],gz-CR[1]);G[d<CR[2]+6]=31
    for i,(x,z,c,s,w,h,r,ty) in enumerate(PLOTS[:-NEW]): # 31 the cricket ground, 32 on a lawn, 128 on a court or paving: the shader draws them from their true outlines
        u,v=(gx-x)*c+(gz-z)*s,-(gx-x)*s+(gz-z)*c;G[(np.abs(u)<w+2.6)&(np.abs(v)<h+2.6)&(d>CR[2]+4.6)]=(32 if int(ty) in(0,5,7) else 128)+i
    B0=np.full(G.shape,-9.) # the paving round the new hostel blocks is several boxes that run into each other: each cell belongs to the one it lies deepest in
    for i,(x,z,c,s,w,h,r,ty) in list(enumerate(PLOTS))[-NEW:]:
        u,v=(gx-x)*c+(gz-z)*s,-(gx-x)*s+(gz-z)*c;q=np.minimum(w-np.abs(u),h-np.abs(v));k_=(q>-1.5)&(q>B0)&~((i>=len(PLOTS)-len(COLP))&(np.abs((gx-PLOTS[3][0])*PLOTS[3][2]+(gz-PLOTS[3][1])*PLOTS[3][3])<PLOTS[3][4]+1)&(np.abs(-(gx-PLOTS[3][0])*PLOTS[3][3]+(gz-PLOTS[3][1])*PLOTS[3][2])<PLOTS[3][5]+1));G[k_]=(32 if int(ty)==0 else 128)+i;B0[k_]=q[k_]
    t['ground']=G.ravel()
    ok=clear(cx+t['tx']/10.,cz+t['tz']/10.);t['tx'],t['tz'],t['th']=(t[c][ok] for c in('tx','tz','th'));wr(k,t)
    f=f'{O}/v/{k}.bin';raw=gzip.decompress(open(f,'rb').read());n=raw[0]|raw[1]<<8|raw[2]<<16;q=np.frombuffer(raw[8196:],np.uint8);g=lambda j:q[j*n:(j+1)*n].astype(int);Z=np.cumsum(g(0)<<8|g(1));X=g(2)<<8|g(3);H=g(4);ok=clear(ix*1024+X/2+.25,iz*1024+Z/2+.25);X,Z,H=X[ok],Z[ok],H[ok];gone+=n-len(X);n=len(X);dz=np.diff(np.r_[0,Z])
    open(f,'wb').write(gzip.compress(bytes([n&255,n>>8&255,n>>16,raw[3]])+raw[4:8196]+b''.join(a.astype(np.uint8).tobytes() for a in(dz>>8,dz&255,X>>8,X&255,H)),9,mtime=0))
print('trees taken off the streets',gone)
json.dump({k:os.path.getsize(f'{O}/{k}.bin') for k in json.load(open('tiles/index.json'))},open(O+'/tiles.json','w'),separators=(',',':'))
E=pickle.load(open('roads.pkl','rb'))[0];Nn,NT,W,Wd,REL=read();s=1800;Wm=3560;f=s/Wm;px=lambda p:np.int32((np.array(p)[:,:2]+Wm/2)*f*16)
# ---- overview map
img=np.zeros((s,s),np.uint8);wat=np.zeros_like(img);bl=np.zeros_like(img)
for id,t,nn in W:
    p=[Nn[n] for n in nn]
    if 'building' in t and id not in SKIP: cv2.fillPoly(bl,[px(p)],74 if min(np.hypot(*np.array(p).T))<520 else 50,cv2.LINE_AA,4)
    elif id in GONE: continue
    elif t.get('natural')=='water' or t.get('leisure')=='swimming_pool': cv2.fillPoly(wat,[px(p)],170,cv2.LINE_AA,4)
    elif t.get('leisure') in('pitch','track') and len(p)>3: cv2.polylines(img,[px(p)],True,58,1,cv2.LINE_AA,4)
    elif t.get('highway') in('footway','path','pedestrian'): cv2.polylines(img,[px(p)],False,62,1,cv2.LINE_AA,4)
for i in MODELS: cv2.fillPoly(bl,[px([Nn[n] for n in Wd[i][2]])],92,cv2.LINE_AA,4)
for i in('1165312334','1165313084'): cv2.fillPoly(bl,[px([Nn[n] for n in Wd[i][2]])],0,cv2.LINE_AA,4)
for k in EXTRA: cv2.fillPoly(bl,[px(k['p'])],74,cv2.LINE_AA,4)
for lo,hi,a,w in((11,11,70,1),(8,8,150,2),(6,7,120,2),(5,5,170,3),(0,4,255,5)):
    m=np.zeros_like(img);[cv2.polylines(m,[px(e[8])],False,a,w,cv2.LINE_AA,4) for e in E if lo<=e[2]<=hi];img=np.maximum(img,m)
yy,xx=np.mgrid[0:s,0:s];r=np.hypot(xx-s/2,yy-s/2)/f;fade=np.clip((1723-r)/6,0,1);a=np.maximum(np.maximum(img,bl),wat).astype(float)*fade;ring=np.zeros_like(img);cv2.circle(ring,(s//2,s//2),int(1720*f),120,2,cv2.LINE_AA);a=np.maximum(a,ring)
rgb=np.zeros((s,s,4),np.uint8);w=(wat>np.maximum(img,bl))[...,None];b=((bl>img)&(bl>=70))[...,None];rgb[...,:3]=np.where(w,[190,130,70],np.where(b,[90,165,225],[238,243,243]));rgb[...,3]=a;cv2.imwrite(O+'/map.webp',rgb,[cv2.IMWRITE_WEBP_QUALITY,80])
# ---- names for the search box and the area under the car
PL=[['Dahmi Kalan',-71,841],['Cricket Ground',34,-320],['Academic Block 1',62,14],['Academic Block 2',239,-59],['Academic Block 3',18,-153],['Lecture Hall Complex',95,-174],['Administrative Block',205,105],['Knowledge Center',301,21],['Old Mess',149,-35],['Workshop Building',314,-120],['Water Reservoir',-170,-81],['Faculty Apartments',-40,340],['Boys Hostels',-160,70],['Girls Hostels',-90,220],['Hostel Mess',-218,157],['Blue Dove Mess',-198,250],['CDTI Jaipur',-584,-295],['Vasundhara Nagar',244,662],['Highway King',692,1362],['CrossRoads Cafe',504,555],['Cafe DR Khokha',630,-408],['Temptation Jaipur',-164,-522],['Nothing Before Coffee',-60,-84],['Wild Garden',-60,-58],['Baba Ki Thadi',-88,-84],['Mangal Chai Ghar',-68,-33],*[[n,round(x),round(z)] for n,_,x,z,_ in hot(E)]]
json.dump({'map':[0,0,Wm],'a':PL},open(O+'/places.json','w'),separators=(',',':'),ensure_ascii=False);json.dump({},open(O+'/paint.json','w'))
# ---- the land beyond: satellite colours, with the streets of the first two kilometres drawn in, and the height of the ground out to eight
A=np.load('sat.npz')['a'][...,:3].astype(np.float32)/10000;enc=lambda p:(np.sqrt(np.clip(p/.6,0,1))*255).round().astype(np.uint8)[...,::-1];cv2.imwrite(O+'/far.webp',cv2.resize(enc(A),(1024,1024),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,80])
M=enc(cv2.resize(A[512:1536,512:1536],(1024,1024),interpolation=cv2.INTER_CUBIC)).copy();g=lambda p:np.int32((np.array(p)+4096)/8*16);C={'tertiary':((118,122,126),2),'residential':((130,142,152),1),'service':((130,142,152),1),'unclassified':((125,132,138),2),'trunk':((112,114,116),4),'track':((130,146,162),1)}
for id,t,nn in W:
    if t.get('highway') in C: c,w=C[t['highway']];cv2.polylines(M,[g([Nn[n] for n in nn])],False,c,w,cv2.LINE_AA,4)
cv2.imwrite(O+'/near.webp',M,[cv2.IMWRITE_WEBP_QUALITY,80])
d=np.load('dem.npz');H=d['H'];X=np.r_[np.arange(-8192,-3072,256),np.arange(-3072,3072,64),np.arange(3072,8193,256)];i=((X-float(d['x0']))/64).astype(int);h=np.round(H[np.ix_(i,i)]*10).astype('<i2');F=json.load(open('far.json'));raw=struct.pack('<III',len(X),len(F['b']),len(F['t']))+X.astype('<i2').tobytes()+h.tobytes()+np.array(F['b'],'<i2').tobytes()+np.array(F['t'],'<i2').tobytes();open(O+'/far.bin','wb').write(gzip.compress(raw,9,mtime=0))
print('land',H.min().round(1),H.max().round(1),'KB',{q:os.path.getsize(O+'/'+q)//1024 for q in('map.webp','far.webp','near.webp','far.bin')})
