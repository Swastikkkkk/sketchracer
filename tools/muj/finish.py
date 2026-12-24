# Last step for the baked tiles: what is known of single buildings goes into them, then the overview map, the picture of the land round about, the place names and the extra data the game asks for. python3 finish.py publicdir
import sys,os,json,gzip,struct,numpy as np,cv2,pickle,shapely
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from osm import *;from campus import *
O=sys.argv[1];src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../ncr/repair.py')).read();D=O
N='dem ground text nv hh type bn bx bz dx dz rc rf rw rn rk rd ra rb gx gz gh tx tz th px pz lt ln lx lz'.split();T16=set('dem bx bz dx dz gx gz tx tz px pz lx lz'.split());U16={'bn','rn'};U32={'ra','rb'};exec(src[src.index('def rd(k)'):src.index('area=lambda')])
EST=json.load(open('est.json'))
for k in json.load(open('tiles/index.json')):
    ix,iz=map(int,k.split('_'));t=rd(k);e=[]
    for x,z,p,s,f in EST:
        if ix*1024-20<=x<ix*1024+1044 and iz*1024-20<=z<iz*1024+1044: e+=[round((x-ix*1024-512)*10),round((z-iz*1024-512)*10),p,s,f]
    t['text']['e']=e;wr(k,t)
json.dump({k:os.path.getsize(f'{O}/{k}.bin') for k in json.load(open('tiles/index.json'))},open(O+'/tiles.json','w'),separators=(',',':'))
E=pickle.load(open('roads.pkl','rb'))[0];Nn,NT,W,Wd,REL=read();s=1800;Wm=3560;f=s/Wm;px=lambda p:np.int32((np.array(p)[:,:2]+Wm/2)*f*16)
# ---- overview map
img=np.zeros((s,s),np.uint8);wat=np.zeros_like(img);bl=np.zeros_like(img)
for id,t,nn in W:
    p=[Nn[n] for n in nn]
    if 'building' in t and id not in SKIP: cv2.fillPoly(bl,[px(p)],74 if min(np.hypot(*np.array(p).T))<520 else 50,cv2.LINE_AA,4)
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
PL=[['Dahmi Kalan',-71,841],['Cricket Ground',34,-320],['Academic Block 1',62,14],['Academic Block 2',239,-59],['Academic Block 3',18,-153],['Lecture Hall Complex',95,-174],['Administrative Block',205,105],['Knowledge Center',301,21],['Old Mess',149,-35],['Workshop Building',314,-120],['Water Reservoir',-170,-81],['Swimming Pool',-167,321],['Faculty Apartments',-40,340],['Boys Hostels',-160,70],['Girls Hostels',-90,220],['Blue Dove',-198,255],['CDTI Jaipur',-584,-295],['Vasundhara Nagar',244,662],['Highway King',692,1362],['CrossRoads Cafe',504,555],['Cafe DR Khokha',630,-408],['Temptation Jaipur',-164,-522],['Nothing Before Coffee',-59,-83],*[[n,round(x),round(z)] for n,_,x,z,_ in hot(E)]]
json.dump({'map':[0,0,Wm],'a':PL},open(O+'/places.json','w'),separators=(',',':'),ensure_ascii=False);json.dump({},open(O+'/paint.json','w'))
# ---- the land beyond: satellite colours, with the streets of the first two kilometres drawn in, and the height of the ground out to eight
A=np.load('sat.npz')['a'][...,:3].astype(np.float32)/10000;enc=lambda p:(np.sqrt(np.clip(p/.6,0,1))*255).round().astype(np.uint8)[...,::-1];cv2.imwrite(O+'/far.webp',cv2.resize(enc(A),(1024,1024),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,80])
M=enc(cv2.resize(A[512:1536,512:1536],(1024,1024),interpolation=cv2.INTER_CUBIC)).copy();g=lambda p:np.int32((np.array(p)+4096)/8*16);C={'tertiary':((118,122,126),2),'residential':((130,142,152),1),'service':((130,142,152),1),'unclassified':((125,132,138),2),'trunk':((112,114,116),4),'track':((130,146,162),1)}
for id,t,nn in W:
    if t.get('highway') in C: c,w=C[t['highway']];cv2.polylines(M,[g([Nn[n] for n in nn])],False,c,w,cv2.LINE_AA,4)
cv2.imwrite(O+'/near.webp',M,[cv2.IMWRITE_WEBP_QUALITY,80])
d=np.load('dem.npz');H=d['H'];X=np.r_[np.arange(-8192,-3072,256),np.arange(-3072,3072,64),np.arange(3072,8193,256)];i=((X-float(d['x0']))/64).astype(int);h=np.round(H[np.ix_(i,i)]*10).astype('<i2');F=json.load(open('far.json'));raw=struct.pack('<III',len(X),len(F['b']),len(F['t']))+X.astype('<i2').tobytes()+h.tobytes()+np.array(F['b'],'<i2').tobytes()+np.array(F['t'],'<i2').tobytes();open(O+'/far.bin','wb').write(gzip.compress(raw,9,mtime=0))
print('land',H.min().round(1),H.max().round(1),'KB',{q:os.path.getsize(O+'/'+q)//1024 for q in('map.webp','far.webp','near.webp','far.bin')})
