# The green parts of the campus: lawns, courts and the plaza as rounded boxes [x, z, cos, sin, half width, half length, corner radius, type], the cricket ground as a circle, and where the trees stand. Outlines are OpenStreetMap's; the tree rows,
# the thickets in front of the dome and the paving were read off the satellite picture and photographs (to a metre or two)
import numpy as np,shapely,shapely.affinity as af,cv2
LAWN,BASKET,TENNIS,BADM,VOLLEY,SOCCER,PLAZA,TURF,BOXES,SLAB,TERRA,PAVE,WILD,HALF,PARK,TAR,OVAL=range(17);GRASSY=(LAWN,SOCCER,TURF,PARK);CR=(35.9,-317.1,78.3) # cricket ground: centre and radius to the walking path
# Wild Garden beside Manipal University Road, read off the satellite picture: its outline, the stone paths with their half widths, the plaza, and the frame of the white sheds at its north end
WG_POLY=[(-84.9,-78.1),(-69.6,-39.1),(-43,-39.4),(-40.5,-82),(-46,-86),(-61,-82.3)];WG_PLAZA=[(-59.6,-51.5),(-55.6,-52.4),(-53.9,-58),(-54.6,-65),(-57.6,-67.8),(-60.2,-63),(-60.9,-56.5)];WG_PATHS=[([(-71.4,-38.6),(-67,-42.6),(-62.5,-47.4),(-58.4,-53)],1.25),([(-57.4,-66),(-58.6,-71.5),(-62.5,-75.5)],1.15),([(-57.6,-70),(-53,-75),(-50.6,-79.5)],1.0),([(-60.4,-60),(-66,-61.5),(-70.6,-62.8)],.85),([(-62.5,-75.5),(-70,-74.6),(-76,-73)],1.0)];WG_O=(-61.,-70.);WG_RY=11.7
def wgarden(rng): # real trees between the paths
    G=shapely.Polygon(WG_POLY).buffer(-1.6).difference(shapely.union_all([shapely.LineString(P).buffer(w+1.1) for P,w in WG_PATHS]+[shapely.Polygon(WG_PLAZA).buffer(1.2),shapely.Point(-48.6,-72.6).buffer(6),shapely.Point(-74.6,-59.5).buffer(6.4)]));G=G.intersection(shapely.box(-90,-73,-30,-30));O=[];a,b,c,d=G.bounds
    for _ in range(4000):
        p=(rng.uniform(a,c),rng.uniform(b,d))
        if G.contains(shapely.Point(p)) and all((p[0]-u)**2+(p[1]-v)**2>22 for u,v,h in O): O.append((*p,rng.uniform(3.4,7.6)))
    return O[:24]
U=np.array([.9354,-.3535]);V=np.array([.3535,.9354]) # the campus grid
B7O=np.array((-266.4,83.1));B7P=('1141643439','1158551502','1158551503','1158551504','1158551505');B7W=[tuple(B7O+U*a+V*b) for a,b in((3.1,12.2),(36.3,12.6),(36.0,30.6),(3.1,29.7))] # its south wing: two floors with the turf on the roof
# concrete round the new hostel blocks, in campus grid metres: along from, to, across from, to. Lanes and forecourts, the ground of the court, the lane outside the hedge, the yard of the services
GHSP=[(-346,-204,211,254.5),(-343,-289,187,216),(-350.5,-288.8,249,347),(-285.2,-274,247,356),(-343,-274,345.2,375),(-289,-285,255,345)] # the last is a strip of grass with a row of trees
# the ground before the Main Gate, the same way with its type at the end: tarred apron along the street, the way out, the paved courts for people on foot and for the car park
COLP=[(-46,-29,89.5,150.5,TAR),(-33.,-13.4,89.5,145.2,PAVE),(-12.8,-5,132.6,137,PAVE),(-74.5,-51,104,140,PAVE),(-82,-72,128.5,138.5,PAVE),(122.5,180.5,103.7,110.6,TERRA),(118.,124.4,-42.,104.8,PAVE),(179.6,186.,-42.,104.8,PAVE),(122.4,181.6,81.8,89.3,PAVE),(-207.5,-49.5,268,274.8,TAR),(-62,-34.6,260.5,282,PAVE),(-214,-205.5,248,275,PAVE)] # the last three: the lanes on both sides of the Old Mess and the walk before its steps # the last two before and behind the Hostel Gate; each a little over the next, or the soil shows between them
def plots(N,W,Wd,new=True):
    O=[]
    def box(P,ty,r=.4,grow=0):
        (x,z),(w,h),a=cv2.minAreaRect(np.array(P,np.float32));a=np.radians(a)
        if w>h: w,h=h,w;a+=np.pi/2
        O.append([round(float(v),3) for v in(x,z,np.cos(a),np.sin(a),w/2+grow,h/2+grow,min(r,w/2+grow))]+[ty])
    for id,r in(('1159011052',2.),('1164289247',3.4),('1164289248',3.4),('1164289498',3.6)): box([N[n] for n in Wd[id][2]],LAWN+(.25 if id!='1159011052' else 0),r)
    q=lambda c,a,b:[np.array(c)+U*i*a+V*j*b for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]
    box(q((117.5,86.5),104,11.2),PAVE,.4);box(q((90,110),17,15),PAVE,.4);box(q((68.5,-244.5),23,7),PAVE,.4) # the boulevard is concrete from bed to bed
    for id in HOSTELS: box([N[n] for n in Wd[id][2]],SLAB,.3,2.5) # stone paving in and round the hostel courts
    for id in PARKS: box([N[n] for n in Wd[id][2]],LAWN,6)
    for a,c in((80.5,120.3),(123.2,153.1),(156,196)): box([B7O+U*i+V*j for i,j in((a,250.2),(c,250.2),(c,271.6),(a,271.6))],PARK,2.5) # Joggers Park: three lawns with a way between them
    box(q((-78,398),29,14),LAWN,13);box(q((-52.7,345),8,10),SLAB,.3);box(q((210.7,150.3),13,29),TERRA,.4);box(q((76.5,169),19,33),SLAB,.4);box(q((-10,34),13.5,43),SLAB,.4);box(q((235.3,182.3),14.5,19),PLAZA,14);box([(-55-17.5,-115.5-8.3),(-55+17.5,-115.5-9.8),(-55+17.5,-115.5+8.3),(-55-17.5,-115.5+9.8)],BOXES,.3)
    box(q((143,97.5),37,5.2),LAWN,3);box(q((221,63.5),27,5.6),LAWN,3);box(q((102.6,107.6),9.8,8.6),LAWN+.25,6.5);box(q((95.5,65.8),38,4.6),LAWN,2) # before the dome on both sides, and along Academic Block 1
    box(q((183.5,58.8),20.85,10.3),OVAL,.5);T={'basketball':BASKET,'tennis':TENNIS,'badminton':BADM,'volleyball':VOLLEY,'soccer':SOCCER,'american_football':TURF}
    for id,t,nn in W:
        if t.get('leisure')=='pitch' and t.get('sport') in T and id not in B7P: box([N[n] for n in nn],T[t['sport']],.3 if -330<np.mean([N[n][0] for n in nn])<-60 and np.mean([N[n][1] for n in nn])>20 else .2)
    for a,b,w,h,ty in((1.9,1.35,9.3,7.0,HALF),(20.5,1.35,9.3,7.0,HALF),(-14.3,-1.6,3.2,8.0,BADM)): p=B7O+U*a+V*b;O.append([round(float(p[0]),3),round(float(p[1]),3),.9354,-.3535,w,h,.3,ty]) # the yard of B7 off the satellite picture and a film of 2022
    p=B7O+U*11.5+V*-11.2;O.append([round(float(p[0]),3),round(float(p[1]),3),.3535,.9354,4.2,8.0,.3,BADM])
    O.append([726,1396.5,.924,-.382,64,39,3.,SLAB]) # the forecourt of Highway King
    O.append([-60.5,-60.5,.979,-.203,17.5,19.5,7.,WILD])
    for ty,x,z,w,h in NEAR: box(q((x,z),w,h),ty,.3 if x<0 and z>0 else .2)
    if new: box_=[O.append([round(float(v),3) for v in(*(U*(a+b)/2+V*(e+f)/2),*U,(b-a)/2,(f-e)/2,.3)]+[PAVE if i<5 else LAWN]) for i,(a,b,e,f) in enumerate(GHSP)] # keep these last, finish.py and court.py count on it
    c_=U*-23.1+V*123.9;O[3]=[round(float(v),3) for v in(*c_,*V,5.,7.7,1.2)]+[LAWN+.25] # the island before the Main Gate as it is now, up to the kerb of the street
    if new: [O.append([round(float(v),3) for v in(*(U*(a+b)/2+V*(e+f)/2),*U,(b-a)/2,(f-e)/2,.3 if a<-50 else .2)]+[t] if t!=TERRA else [round(float(v),3) for v in(*(U*(a+b)/2+V*(e+f)/2),*V,(f-e)/2,(b-a)/2,.2)]+[t]) for a,b,e,f,t in COLP]
    return O
HOSTELS=('1141643440','1151360712','1151360713','1151360714','1158512990','1158514978','1158514979','1158515143','1158516082')
PARKS=('1164410984','1164410985','1164410986','1164502065','1164502066') # the oval beds down the hostel boulevard
BVD=np.array([(-222,219),(-35,149)]) # its axis
NEAR=[(BADM,-109,229,4.2,8.2),(BADM,-32.6,226.5,4.4,8.4),(BADM,-145.4,248.8,3.6,7.4),(BASKET,232,-347,7.6,14.3),(BASKET,248.5,-342,7.6,14.3),(BASKET,265,-337,7.6,14.3),(BASKET,286,-331,7.6,14.3),(TENNIS,-30.5,-412,7,14),(TENNIS,-12.5,-407,7,14)] # courts the map does not have yet: type, middle, half sizes
CANOPY=[(66,140.6),(69.3,150.4),(74.9,162.9),(76.3,169.3),(80.2,177.4),(83.5,186),(86.9,196.9),(-24.6,-1.5),(-19.2,8.1),(-15.3,18.1),(-11.7,28),(-9.5,36.8),(-2.6,48),(1.9,59.5),(7,73.3)]
def hedges(N,Wd): # clipped borders: round the islands of the boulevard, and between the walking path and the rope
    ring=lambda id:shapely.Polygon([N[n] for n in Wd[id][2]]).buffer(0);c=shapely.Point(CR[0],CR[1]);gate=shapely.unary_union([shapely.Point(35.9+79*np.cos(a),-317.1+79*np.sin(a)).buffer(r) for a,r in((1.16,33),(3.05,6),(0.05,6),(-1.57,6.5),(1.57,6.5),(-2.2,3),(-.7,3))])
    L=[ring(id).buffer(-.95).exterior if id!='1164289498' else shapely.Polygon([U*a+V*b for a,b in((-26.,121.),(-17.5,121.),(-17.5,127.),(-26.,127.))]).buffer(-.6).buffer(.6).exterior for id in('1164289247','1164289248','1164289498')+PARKS]+list(shapely.get_parts(c.buffer(77.3,96).exterior.difference(gate)))
    return [np.array(l.coords) for l in L]
def palms(N,Wd):
    O=[tuple(np.array((106,107.4))+np.array((.80,.60))*b+np.array((.6,-.8))*a)+(h,) for a,b,h in((-5.6,4.4,2.0),(-3.2,5.2,2.6),(-.9,4.5,2.2),(1.5,5.3,2.8),(3.9,4.6,2.1),(6.4,5.4,2.7),(-6.9,8.2,3.2),(4.6,8.3,3.4))]
    O+=[(225.4,179.2,3.9),(226.8,183.4,3.5),(228.8,188.5,4.1),(242.1,172.5,3.8),(243.4,176.8,3.5),(246.1,183.2,4.)] # three on each side of the oval inside the ceremonial gate
    for id,n,g in(('1164289247',5,8.6),('1164289248',5,8.6)): # the island before the Main Gate has cycads, college.py
        c=shapely.Polygon([N[n_] for n_ in Wd[id][2]]).minimum_rotated_rectangle.centroid
        for i in range(n): p=np.array((c.x,c.y))+U*(i-(n-1)/2)*g;O.append((p[0],p[1],3.6+(i*37%5)*.45))
    return O
def ghstrees(N,Wd): # the belt along the west wall of the new blocks, the row in the hedge beside the lane, and the tree on the grass behind the annex
    rng=np.random.default_rng(29);w=shapely.LineString([N[n] for n in Wd['1158554635'][2]]);g=shapely.Polygon(w.coords).buffer(-2.2).exterior;O=[]
    for s in np.arange(0,g.length,4.6):
        p=g.interpolate(s+rng.uniform(-.8,.8))
        if p.x<-205 and 296<p.y<446: O.append((p.x,p.y,rng.uniform(5,8.5)))
    for v in np.arange(262,346,6.5): p=U*-287+V*(v+rng.uniform(-1,1));O.append((p[0],p[1],rng.uniform(3.4,5.4)))
    p=U*-242+V*200;return O+[(p[0],p[1],6.5)]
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
    d=BVD[1]-BVD[0];L=np.hypot(*d);d=d/L;n_=np.array((-d[1],d[0]))
    for o,g in((11.5,4.6),(15,5.4),(19,6.2)): # a tunnel of trees along the hostel boulevard
        for s in(1,-1): row(ln(BVD[0]-n_*o*s,BVD[1]-n_*o*s),g,5.5,9.5,.8)
    for s in(9,14,-9): a=np.array((-160,353.))+np.array((.342,.94))*s;row(ln(a,a+np.array((122,-44.4))),5,5,9,.8) # the lane to the faculty flats
    fill(shapely.Point(-142,368).buffer(19),5.6,5,9);fill(box((-78,392),24,9).difference(box((-78,397),28,13)).buffer(0),6,3,5)
    w_=lambda a,b:B7O+U*a+V*b # Joggers Park: a dense belt to the north of the lawns, a row and a belt on the bank to the south, a few on the strips between
    fill(shapely.Polygon([w_(92,236),w_(196,236),w_(196,245.6),w_(92,245.6)]).difference(shapely.union_all([shapely.Polygon([N[n] for n in nn]).buffer(3) for _,t,nn in W if 'building' in t and len(nn)>3])),4.6,6.5,10.5)
    row(ln(w_(84,284.6),w_(196,284.6)),4.8,6.5,10,.8)
    for a,b in((96,274.9),(111,275.1),(133,275),(149,274.9),(166,275.1),(183,274.9),(104,246.6),(139,246.4),(171,246.6)): p=w_(a,b);O.append((p[0],p[1],4.2+(a*7%5)*.35))
    O+=wgarden(np.random.default_rng(4));row(ln((-20,-150),(-36,-62)),4.6,5,8,.9);row(ln((-15,-150),(-31,-62)),5.2,5,8,.9)
    for id in MODELS[:3]: # round the academic blocks, and their courts full of trees
        g=ring(id);row(g.buffer(5.5,join_style=2).exterior,6.4,5,8.4,.9);[fill(shapely.Polygon(i).buffer(-4),6.2,4.5,8) for i in g.interiors]
    B_=shapely.union_all([shapely.Polygon([N[n] for n in nn]).buffer(0) for _,t,nn in W if 'building' in t and len(nn)>3]);R_=shapely.union_all([shapely.LineString([N[n] for n in nn]).buffer(5.2 if t['highway'] in('service','residential','unclassified','tertiary','secondary') else 1.6) for _,t,nn in W if 'highway' in t and len(nn)>1])
    Z=shapely.union_all([shapely.box(-20,-215,330,60),shapely.box(-60,60,300,125),shapely.box(-330,30,-55,300)]);G_=Z.intersection(shapely.union_all([B_.buffer(15),R_.buffer(9)])).difference(shapely.union_all([B_.buffer(3.6),R_,box((106,107),14,14),box((66,-250),25,17),shapely.Point(6,121).buffer(17),shapely.Point(244,208).buffer(20)]))
    K=[(x,z) for x,z,h in O];T_=shapely.STRtree([shapely.Point(p) for p in K]) # and what is left open between the lanes and the walls
    for g in shapely.get_parts(G_):
        if g.area<30: continue
        a_,b_,c_,d_=g.bounds;M=[]
        for _ in range(int(g.area/6)):
            p=(rng.uniform(a_,c_),rng.uniform(b_,d_));q=shapely.Point(p)
            if g.contains(q) and all((p[0]-u)**2+(p[1]-v)**2>44 for u,v in M) and T_.query(q.buffer(4.6),'intersects').size==0: M.append(p);O.append((*p,rng.uniform(3.6,8.2)))
    for id in('1165313084','1165312334'): fill(ring(id).buffer(-4.5),6.4,4.5,7.5)
    c=shapely.Point(CR[0],CR[1]);out=c.buffer(CR[2]+8.4,64).exterior;gate=shapely.unary_union([shapely.Point(35.9+86*np.cos(a),-317.1+86*np.sin(a)).buffer(r) for a,r in((1.16,36),(3.05,9))])
    row(out.difference(gate),3.3,4.2,7.6,.8);row(c.buffer(CR[2]+12.4,64).exterior.difference(gate),5.2,4.5,8.4,1.2)
    return np.array(O)
