# four strips of scanned CC0 grass (mown, meadow, tall with stems, dry) -> tex/grasscard.webp. Colours are stored relative to the strip's mean (0.30): the game tints them with the ground under them
from bake_trees import *
rs=np.random.default_rng(5);W,H=1024,256;nodes=lambda m:[n['name'] for n in json.load(open(f'ph/{m}/{m}.gltf'))['nodes'] if 'mesh' in n];mem={}
def piece(m,n):
    if n not in mem: mem[n]=load(m,n)
    return mem[n]
def strip(items,wm,hm,root):
    pr=[]
    for m,n,x,s,z in items:
        for p in piece(m,n):
            a=rs.uniform(0,6.28);c,sn=np.cos(a),np.sin(a);l=rs.normal(0,.12);P=(p['P']-np.array([p['P'][:,0].mean(),0,p['P'][:,2].mean()]));P=np.stack([P[:,0]*c+P[:,2]*sn+P[:,1]*l,P[:,1],-P[:,0]*sn+P[:,2]*c],1)*s+np.array([x,0,z]);pr.append(dict(p,P=P[p['I']].astype(np.float32),SN=p['N'][p['I']],UV=p['UV'][p['I']]))
    return render(pr,f32(1,0,0),f32(0,1,0),f32(0,0,1),f32(0,hm/2-.012,0),W/wm,H/hm,W,H,4,lambda P:.45+.55*np.clip(P[:,1]/(hm*root),0,1)**.8)
A1,A2,Bm,Dn=nodes('grass_medium_01'),nodes('grass_medium_02'),nodes('grass_bermuda_01'),nodes('dandelion_01');has=lambda L,*k:[n for n in L if any(q in n for q in k)]
def mix(k,w,m,L,lo,hi,d=.12): return [(m,rs.choice(L),x,rs.uniform(lo,hi),rs.uniform(-d,d)) for x in rs.uniform(-w/2*.9,w/2*.9,k)]
g1,g2,bm='grass_medium_01','grass_medium_02','grass_bermuda_01'
sets=[(mix(46,1,g1,has(A1,'small','mid','large'),.6,1),1,.2,.5),(mix(40,1,g1,has(A1,'mid','tall'),.6,1.05)+mix(16,1,g1,has(A1,'large'),.7,1),1,.3,.6),(mix(34,1,g1,has(A1,'tall'),1,1.7)+mix(24,1,g1,has(A1,'mid'),.9,1.3)+mix(9,1,bm,has(Bm,'seedling'),2.4,3.4),1,.52,.5),(mix(30,1,g2,A2,.7,1.25)+mix(14,1,bm,has(Bm,'seedling'),1.6,2.3),1,.42,.5)]
C=[];A=[]
for it,wm,hm,root in sets:
    c,a,_=strip(it,wm,hm,root);a[:,[0,-1]]=0;a[0]=0;m=c[a>.5].mean(0);c=c/m;c=1.45*c/(1+.45*c);m=np.ones(3);grey=c.mean(2,keepdims=True)/m.mean();c=(.62*c/m+.38*grey)*.30;C.append(bleed(c,a));A.append(a)
C,A=np.vstack(C),np.vstack(A);im=np.clip(np.clip(C,0,1)**(1/2.2)*255+.5,0,255).astype(np.uint8);cv2.imwrite(OUT+'../tex/grasscard.webp',np.dstack([im,np.clip(A*1.35*255,0,255).astype(np.uint8)]),[cv2.IMWRITE_WEBP_QUALITY,72])
a=np.clip(A*1.35,0,1)[...,None];cv2.imwrite('/tmp/vg/grass.jpg',(im*a+np.array([90,200,200])*(1-a)).astype(np.uint8))
