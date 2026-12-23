# Streets bake.py had to leave out because a tile holds at most 255 points per street: long expressway stretches with a bridge at one end. Run after roads.py: python3 dropped.py -> dropped.json, for split.mjs
import pickle,json,numpy as np,shapely
E,HN,deg,RL,LEN,O=pickle.load(open('roads.pkl','rb')); idx=json.load(open('tiles/index.json')); out=[]
for i,(na,nb,cl,one,link,lv,w,name,P,unp) in enumerate(E):
    if LEN[i]<900 and len(P)<200: continue
    h0,h1=[v if v>=.25 else 0 for v in (HN.get(na,0.),HN.get(nb,0.))]; m=P[len(P)//2]
    if f'{int(m[0]//1024)}_{int(m[1]//1024)}' not in idx: continue
    if len(P)>2: P=shapely.get_coordinates(shapely.simplify(shapely.linestrings(P),.18))
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; q=np.unique(np.r_[d,np.linspace(0,d[-1],int(d[-1]//12)+1)]) if (h0 or h1) and d[-1]>24 else d
    if len(q)<=255: continue
    if lv<=0 and (h0 or h1): h=np.maximum(np.maximum(h0-.052*q,h1-.052*(d[-1]-q)),0) if abs(h0-h1)/d[-1]<.052 else h0+(h1-h0)*q/d[-1]
    else: h=h0+(h1-h0)*q/d[-1]
    r=np.pad(h,1)>.01; keep=r[:-2]|r[1:-1]|r[2:]|np.isin(q,d); q=q[keep]; h=h[keep]
    out.append(dict(cl=cl,fl=int(one)|int(link)<<1|(lv>0)<<2|(lv<0)<<3|int(unp)<<4,w=int(min(255,w*10)),name=name,d0=min(15,deg[na]),d1=min(15,deg[nb]),P=np.round(np.c_[np.interp(q,d,P[:,0]),np.interp(q,d,P[:,1]),np.clip(np.round(h*10),0,255)],1).tolist()))
json.dump(out,open('dropped.json','w'),ensure_ascii=False,separators=(',',':')); print(len(out),'streets,',round(sum(np.hypot(*np.diff(np.array(o['P'])[:,:2],axis=0).T).sum() for o in out)/1000),'km',sorted({o['name'] for o in out}))
