# The map on the start screen, as outlines so that it stays sharp however far one zooms in: streets, every building the game draws, lawns, courts, water and trees. python3 chart.py publicdir   (run beside roads.pkl, after finish.py)
import sys,os,json,gzip,struct,pickle,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);O=sys.argv[1];D=O
from osm import *;from campus import *;from grounds import plots,CR
N='dem ground text nv hh type bn bx bz dx dz rc rf rw rn rk rd ra rb gx gz gh tx tz th px pz lt ln lx lz'.split();T16=set('dem bx bz dx dz gx gz tx tz px pz lx lz'.split());U16={'bn','rn'};U32={'ra','rb'};src=open(H+'/../ncr/repair.py').read();import cv2;exec(src[src.index('def rd(k)'):src.index('area=lambda')])
import shapely
Nn,NT,Wy,Wd,REL=read();r1=lambda v:round(float(v),1);out={'r':{},'b':[],'c':[],'g':[],'p':[],'w':[],'t':[]};R=1700
def flat(P,tol=.4): return [r1(v) for q in shapely.LineString(P).simplify(tol).coords for v in q]
# streets by rank: 0 highway, 1 main road, 2 street, 3 lane, 4 path
E=pickle.load(open('roads.pkl','rb'))[0];rank=lambda c:0 if c<=2 else 1 if c<=5 else 2 if c<=7 else 3 if c<=8 else 4
def join(L): m=shapely.line_merge(shapely.MultiLineString([p for p in L if len(p)>1]));return list(shapely.get_parts(m))
circ=shapely.Point(0,0).buffer(R,64)
for k in range(5):
    G={}
    for e in E:
        if e[2]<=11 and rank(e[2])==k: G.setdefault(round(e[6],1),[]).append(np.array(e[8])[:,:2])
    out['r'][k]=[[w,flat(q.coords)] for w,L in G.items() for l in join(L) for q in shapely.get_parts(l.intersection(circ)) if q.length>1]
seen=set()
for id,t,nn in Wy:
    P=[Nn[n] for n in nn]
    if 'building' in t and id not in SKIP and len(P)>3 and np.hypot(*np.mean(P,0))<560: out['c'].append(flat(P));seen.add(id)
    elif id in GONE: continue
    elif t.get('natural')=='water' or t.get('leisure')=='swimming_pool': out['w'].append(flat(P))
for i in MODELS:
    if i not in seen: out['c'].append(flat([Nn[n] for n in Wd[i][2]]))
for k in EXTRA: out['c'].append(flat(list(k['p'])+[k['p'][0]]))
C=shapely.union_all([shapely.make_valid(shapely.Polygon(np.array(q).reshape(-1,2))) for q in out['c'] if len(q)>=8]).buffer(1.5)
for k in json.load(open(O+'/tiles.json')):
    ix,iz=map(int,k.split('_'));t=rd(k);cx,cz=ix*1024+512,iz*1024+512;d=0
    for i,n in enumerate(t['nv']):
        n=int(n);x,z=int(t['bx'][i]),int(t['bz'][i]);P=[(x,z)]
        for j in range(n-1): x+=int(t['dx'][d]);z+=int(t['dz'][d]);d+=1;P.append((x,z))
        P=np.array(P)/10+[cx,cz];m=P.mean(0)
        if np.hypot(*m)>R or n<3: continue
        q=shapely.make_valid(shapely.Polygon(P))
        if q.intersection(C).area>.3*q.area: continue
        out['b'].append([round(float(v)*2)/2 for p in P for v in p])
    for x,z in zip(t['tx']/10+cx,t['tz']/10+cz):
        if np.hypot(x,z)<R: out['t']+=[round(float(x)),round(float(z))]
for x,z,c,s,w,h,r,ty in plots(Nn,Wy,Wd): (out['g'] if int(ty) in (0,5,7) else out['p']).append([r1(v) for a,b in((-w,-h),(w,-h),(w,h),(-w,h)) for v in(x+a*c-b*s,z+a*s+b*c)])
out['o']=[r1(CR[0]),r1(CR[1]),r1(CR[2])];s=json.dumps(out,separators=(',',':')).replace('.0,',',').replace('.0]',']');open(O+'/chart.json','w').write(s);print({k:len(v) for k,v in out.items()},len(s)//1024,'KB',len(gzip.compress(s.encode()))//1024,'KB sent')
