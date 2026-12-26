# Living plants of the campus: hedge(), shrub(), bush() and palm() write down where one stands, src/ncr/plants.js draws them. models.py calls them where it used to build solid shapes; plants.json keeps one list for each model, so a model can be rebuilt by itself
# Ten whole numbers a plant: x, z, ground in centimetres, heading in tenths of a degree, kind, length, half depth and height in centimetres, colour, rise along it in thousandths
# Kinds: 0 two metres of hedge, 1 one metre, 2 bush, 3 short palm, 4 tall palm, 5 cycad. Colours: 0 dark clipped, 1 olive, 2 mid green, 3 blue green of the date palm, 4 cycad
import json,os,numpy as np
P=[]
def put(b,x,y,z,ry,kind,a,d,h,col,rise=0): # in the model's own metres; the model's place is added in take()
    if b.lod: return
    o=b.M@np.array([x,y,z,1.]);t=float(np.degrees(np.arctan2(b.M[0,2],b.M[0,0])));P.append([o[0],o[2],o[1],ry+t,kind,a,d,h,col,rise])
def hedge(b,L,y,w,h,l,col=0): # along the line L, in pieces that follow its bends; y(x, z) is the ground
    if l: return
    L=np.asarray(L,float);r=np.random.default_rng(int(abs(L[0][0])*10)+3);run=[L[0]]
    d=lambda a,c:np.degrees(np.arctan2(*(c-a)))
    def lay(S):
        S=np.array(S);s=np.r_[0,np.cumsum(np.hypot(*np.diff(S,axis=0).T))];T=s[-1]
        if T<.35: return
        bend=sum(abs((d(S[i],S[i+1])-d(S[i-1],S[i])+180)%360-180) for i in range(1,len(S)-1))/T;k=0 if bend<5 and T>1.5 else 1;n=max(1,int(round(T/(2 if k==0 else 1))))
        at=lambda u:np.array([np.interp(u,s,S[:,0]),np.interp(u,s,S[:,1])])
        for i in range(n):
            a,c=at(T*i/n),at(T*(i+1)/n);m=(a+c)/2;e=c-a;g=float(np.hypot(*e))
            if g>.2: put(b,m[0],(y(*a)+y(*c))/2,m[1],float(np.degrees(np.arctan2(-e[1],e[0]))),k,g+.03,w*r.uniform(.96,1.05),h*r.uniform(.96,1.05),col,(y(*c)-y(*a))/g*1000)
    for i in range(1,len(L)): # a sharp corner ends a piece
        if len(run)>1 and abs((d(L[i-1],L[i])-d(run[-2],run[-1])+180)%360-180)>28: lay(run);run=[run[-1]]
        if np.hypot(*(L[i]-run[-1]))>.01: run.append(L[i])
    lay(run)
def shrub(b,x,y,z,s,c,l,r,col=2): put(b,x,y,z,r.uniform(0,360) if not l else 0,2,2.5*s*r.uniform(.92,1.1) if not l else s,1.2*s*r.uniform(.92,1.1) if not l else s,1.55*s*r.uniform(.9,1.12) if not l else s,col)
def bush(b,x,y,z,s,r): shrub(b,x,y,z,s,0,b.lod,r,1)
def palm(b,x,y,z,h,l,r): put(b,x,y,z,r.uniform(0,360) if not l else 0,3 if h<3 else 4,1,1,h,3)
def take(id,S,path,only): # the plants of model id, moved to its place, into plants.json; only: leave the other models' alone
    D=json.load(open(path))['k'] if (only or take.on) and os.path.exists(path) else {};take.on=True;D.pop(id,None)
    if P: D[id]=[int(round(v)) for x,z,y,t,k,a,d,h,c,g in P for v in((x+S.x)*100,(z+S.z)*100,(y+S.y)*100,(t%360)*10,k,a*100,d*100,h*100,c,g)]
    n=len(P);P.clear();json.dump({'k':D},open(path,'w'),separators=(',',':'));return n
take.on=False
