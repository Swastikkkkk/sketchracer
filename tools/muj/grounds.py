# The green parts of the campus: lawns, courts and the plaza as rounded boxes [x, z, cos, sin, half width, half length, corner radius, type], the cricket ground as a circle, and where the trees stand. Outlines are OpenStreetMap's; the tree rows,
# the thickets in front of the dome and the paving were read off the satellite picture and photographs (to a metre or two)
import numpy as np,shapely,shapely.affinity as af,cv2
LAWN,BASKET,TENNIS,BADM,VOLLEY,SOCCER,PLAZA=range(7);CR=(35.9,-317.1,78.3) # cricket ground: centre and radius to the walking path
U=np.array([.9354,-.3535]);V=np.array([.3535,.9354]) # the campus grid
def plots(N,W,Wd):
    O=[]
    def box(P,ty,r=.4,grow=0):
        (x,z),(w,h),a=cv2.minAreaRect(np.array(P,np.float32));a=np.radians(a)
        if w>h: w,h=h,w;a+=np.pi/2
        O.append([round(float(v),3) for v in(x,z,np.cos(a),np.sin(a),w/2+grow,h/2+grow,min(r,w/2+grow))]+[ty])
    for id,r in(('1159011052',2.),('1164289247',3.4),('1164289248',3.4),('1164289498',3.6)): box([N[n] for n in Wd[id][2]],LAWN,r)
    q=lambda c,a,b:[np.array(c)+U*i*a+V*j*b for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]
    box(q((143,97.5),37,5.2),LAWN,3);box(q((221,63.5),27,5.6),LAWN,3);box(q((101,104.5),12.5,8.5),LAWN,4);box(q((95.5,65.8),38,4.6),LAWN,2) # before the dome on both sides, and along Academic Block 1
    box(q((177.3,60.4),20,4.6),PLAZA,.5);T={'basketball':BASKET,'tennis':TENNIS,'badminton':BADM,'volleyball':VOLLEY,'soccer':SOCCER,'american_football':SOCCER}
    for id,t,nn in W:
        if t.get('leisure')=='pitch' and t.get('sport') in T: box([N[n] for n in nn],T[t['sport']],.2,0 if t['sport']=='tennis' else 0)
    return O
def hedges(N,Wd): # clipped borders: round the islands of the boulevard, and between the walking path and the rope
    ring=lambda id:shapely.Polygon([N[n] for n in Wd[id][2]]).buffer(0);c=shapely.Point(CR[0],CR[1]);gate=shapely.unary_union([shapely.Point(35.9+79*np.cos(a),-317.1+79*np.sin(a)).buffer(r) for a,r in((1.08,20),(3.05,6),(0.05,6),(-1.57,6.5),(1.57,6.5),(-2.2,3),(-.7,3))])
    L=[ring(id).buffer(-.95).exterior for id in('1164289247','1164289248','1164289498')]+list(shapely.get_parts(c.buffer(77.3,96).exterior.difference(gate)))
    return [np.array(l.coords) for l in L]
def palms(N,Wd):
    O=[(113.5,107.8,5.6),(110.6,112.6,6.6),(107.2,115.6,5.2),(116.6,104.6,6.8)]
    for id,n,g in(('1164289247',5,8.6),('1164289248',5,8.6),('1164289498',2,8.)):
        c=shapely.Polygon([N[n_] for n_ in Wd[id][2]]).minimum_rotated_rectangle.centroid
        for i in range(n): p=np.array((c.x,c.y))+U*(i-(n-1)/2)*g;O.append((p[0],p[1],3.6+(i*37%5)*.45))
    return O
def trees(N,W,Wd,MODELS,rng): # x z height
    O=[];ring=lambda id:shapely.Polygon([N[n] for n in Wd[id][2]]).buffer(0)
    def row(L,gap,h0,h1,jit=.6):
        s=rng.uniform(0,gap)
        while s<L.length: p=L.interpolate(s);O.append((p.x+rng.uniform(-jit,jit),p.y+rng.uniform(-jit,jit),rng.uniform(h0,h1)));s+=gap*rng.uniform(.8,1.25)
    def fill(P,gap,h0,h1): # as dense as it looks from above
        a,b,c,d=P.bounds;K=[]
        for _ in range(int(P.area/gap**2*9)):
            x,z=rng.uniform(a,c),rng.uniform(b,d)
            if P.contains(shapely.Point(x,z)) and all((x-u)**2+(z-v)**2>gap*gap for u,v in K): K.append((x,z));O.append((x,z,rng.uniform(h0,h1)))
    ln=lambda *P:shapely.LineString(P);box=lambda c,a,b:shapely.Polygon([np.array(c)+U*i*a+V*j*b for i,j in((-1,-1),(1,-1),(1,1),(-1,1))])
    keep=box((103,106.5),9,9) # the view of the letters stays open
    fill(box((150,95),29,4.6).difference(keep),4.4,4.6,7.6);fill(box((221,63.5),26,5.),4.6,4.6,7.6)
    m=np.array((95.5,65.8));row(ln(m-U*37-V*2.6,m+U*37-V*2.6),5.2,5.,8.);row(ln(m-U*37+V*2.6,m+U*37+V*2.6),6.2,4.4,7.)
    for id in('1164289247','1164289248','1164289498'): c=ring(id).minimum_rotated_rectangle.centroid;row(ln(np.array((c.x,c.y))-U*(20 if id!='1164289498' else 7),np.array((c.x,c.y))+U*(20 if id!='1164289498' else 7)),7.5,3.2,4.6,.5)
    for id in MODELS[:3]: # round the academic blocks, and their courts full of trees
        g=ring(id);row(g.buffer(5.5,join_style=2).exterior,6.4,5,8.4,.9);[fill(shapely.Polygon(i).buffer(-4),6.2,4.5,8) for i in g.interiors]
    for id in('1165313084','1165312334'): fill(ring(id).buffer(-4.5),6.4,4.5,7.5)
    c=shapely.Point(CR[0],CR[1]);out=c.buffer(CR[2]+8.4,64).exterior;gate=shapely.unary_union([shapely.Point(35.9+86*np.cos(a),-317.1+86*np.sin(a)).buffer(r) for a,r in((1.08,24),(3.05,9))])
    row(out.difference(gate),3.3,4.2,7.6,.8);row(c.buffer(CR[2]+12.4,64).exterior.difference(gate),5.2,4.5,8.4,1.2)
    return np.array(O)
