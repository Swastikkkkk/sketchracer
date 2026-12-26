# Where bougainvillea grows along the campus boundary, written to bloom.json for src/ncr/bloom.js. Called by models.py with the same wall lines the models use; alone: python3 models.py publicdir bloom
# Eight whole numbers a plant: x and z in decimetres, ground in centimetres, heading of its road side in degrees, kind, size in percent, colour, rise along the wall in thousandths.
# Kinds: 0 band on the stone wall, 1 tall, 2 hanging down the front, 3 through a fence, 4 tall behind a fence, 5 clipped shrub. Colours: 0 magenta, 1 pink magenta, 2 purple, 3 light pink, 4 white, 5 rose, 6 orange
import json,numpy as np,shapely,shapely.ops
SHARE={'stone':.92,'fence':.80,'farh':.40,'farl':.36} # how much of a wall is grown over. Street View of April 2026: the stone wall nearly all, the hostel fence hardly at all. The far side of Vinayak Marg carries stretches of it, as the owner of the game knows the street
def bloom(pieces,E,dem,gates,out):
    MR=shapely.union_all([shapely.LineString(e[8]) for e in E if e[2] in(3,4,5) and shapely.LineString(e[8]).length>3]);RD=shapely.union_all([shapely.LineString(e[8]).buffer(e[6]/2+1.2) for e in E]);O=[];n={}
    try: J=json.load(open(out+'/clutter.json'))['items'];C=shapely.union_all([shapely.Point(a[i]/100,a[i+1]/100) for a in J.values() for i in range(0,len(a),5)])
    except OSError: C=shapely.Point(1e6,1e6)
    slow=lambda x,z,s,k:np.sin(x*.071*s+z*.043*s+k)*.5+np.sin(x*.023*s-z*.052*s+1.3+k)*.35+np.sin(x*.19*s+z*.16*s+k*2)*.15
    for p,kind in pieces:
        P=lambda s:np.array(p.interpolate(s).coords[0]);L=p.length;s=1.3;r=np.random.default_rng(int(abs(p.coords[0][0])*31+abs(p.coords[0][1])*17))
        while s<L-1.3:
            q=P(s);u=P(min(L,s+.6))-P(max(0,s-.6));u/=np.hypot(*u);o=np.array([-u[1],u[0]]);pt=shapely.Point(*q);m=MR.interpolate(MR.project(pt)) if MR.geom_type=='LineString' else shapely.ops.nearest_points(MR,pt)[0];o=-o if o@(np.array([m.x,m.y])-q)<0 else o;k=kind;show=kind=='stone' and q[0]>100 and 110<q[1]<240
            if MR.distance(pt)>26: s+=2;continue
            if k=='fence' and q[0]<-20 and q[1]<230: s+=2;continue # Manipal University Road: a bare black fence on Street View of April 2026
            f=slow(*q,1,0)+r.normal(0,.12);th=np.interp(SHARE[k],[0,.5,1],[1,0,-1.02]);gate=99 if k[:3]=='far' else min(np.hypot(q[0]-x,q[1]-z)-w for x,z,w in gates)
            c=([1,0,0,1,0,3] if k[:3]=='far' else [2,0,0,1,5,3])[int(np.searchsorted([-.6,-.3,.05,.38,.62],slow(*q,.45,4)+r.normal(0,.10)))];c=4 if r.random()<.045 else c;c=6 if k[:3]!='far' and slow(*q,.6,9)+r.normal(0,.12)>.66 else c
            ry=np.degrees(np.arctan2(o[0],o[1]));w=np.array([o[1],-o[0]]) # w: the plant's own x axis
            def add(q,v,z,c): c=0 if v==5 and c==4 else c;y=dem(*q);g=dem(*(q+w))-dem(*(q-w));O.extend(int(round(float(a))) for a in(q[0]*10,q[1]*10,y*100,ry,v,z*100,c,g*500));n[v]=n.get(v,0)+1
            if gate<11 and r.random()<.75: # clipped shrubs by the gates, before the wall
                a=q+o*r.uniform(.85,1.15)
                if RD.distance(shapely.Point(*a))>.4 and C.distance(shapely.Point(*a))>1.2: add(a,5,r.uniform(.72,1.12),c)
                s+=r.uniform(1.25,1.9);continue
            if f>th and gate>3:
                tall=r.random()<(.30 if f-th>.45 else .10);v=(4 if tall else 3) if k=='fence' or show else 1 if tall else 2 if r.random()<.30 else 0;z=r.uniform(.90,1.12)*(1 if v in(0,2) else r.uniform(.92,1.08)) # what sits on the wall keeps to its height
                z*=.74 if k=='farl' else 1;add(q,v,z,c);s+=r.uniform(1.7,2.35)*(.9 if k=='fence' else 1)
            else: s+=1.6
    beds(lambda q,ry,v,z,c:(O.extend(int(round(float(a))) for a in(q[0]*10,q[1]*10,dem(*q)*100,ry,v,z*100,c,0)),n.__setitem__(v,n.get(v,0)+1)),RD,C)
    json.dump({'p':O},open(out+'/bloom.json','w'),separators=(',',':'));print('bougainvillea',len(O)//8,'plants by kind',dict(sorted(n.items())))
def beds(add,RD,C): # round bushes in clumps of one colour inside the hedges of the hostel boulevard and in the beds of the campus boulevard
    from osm import read;from grounds import PARKS;N,_,_,Wd,_=read();r=np.random.default_rng(12)
    for id,gap in[(i,8.5) for i in PARKS]+[(i,10.) for i in('1164289247','1164289248','1164289498')]:
        g=shapely.Polygon([N[k] for k in Wd[id][2]]).buffer(-2.2)
        if id=='1164289498': g=g.intersection(shapely.Polygon([np.array((.9354,-.3535))*a+np.array((.3535,.9354))*b for a,b in((-26,120.5),(-16,120.5),(-16,127.5),(-26,127.5))]))
        for g in shapely.get_parts(g):
            if g.is_empty: continue
            l=g.exterior;s=r.uniform(0,4)
            while s<l.length-1:
                c=int(r.choice([0,1,0,3,4,6,5],p=[.37,.22,.10,.14,0,.10,.07]));m=int(r.integers(1,4))
                for j in range(m):
                    p=l.interpolate(s+j*1.15+r.uniform(-.2,.2));q=np.array(p.coords[0])+r.uniform(-.25,.25,2)
                    if RD.distance(shapely.Point(*q))>1.2 and C.distance(shapely.Point(*q))>.9: add(q,r.uniform(0,360),5,r.uniform(.70,1.25),c)
                s+=gap*r.uniform(.7,1.4)+m
