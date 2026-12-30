# What is known of the campus, by OpenStreetMap id. Floors and wall colours were written down from published photographs and from looking at the place; outlines, names and streets come from OpenStreetMap
OCHRE,CORAL,YELLOW,BRICK,BUFF=18,20,22,23,16 # numbers in the paint list, see src/ncr/places.js
OLDSET=[YELLOW,CORAL,BRICK,CORAL,YELLOW,BUFF];NEWSET=[YELLOW,CORAL,YELLOW,CORAL,BUFF]
CAMPUSAREA=['495716022','1158554635']
ROADS={'758426673':'Manipal University Road','160118929':'Vinayak Marg','758426672':'Dahmi Kalan Road'}
WIDTH={'758426673':9.0,'160118929':7.4}
DIRT={'160118929':-190} # beyond this the tar is gone
# modelled one by one in models.py: AB1, AB2, AB3, lecture halls, administration, knowledge centre, old mess
MODELS=['1165313085','1165312335','1244851612','1359652183','1158522861','1581553392','1162173991','1141643445','1356153775'] # the last two are the messes of the hostels, see ghs.py; both names are on the map, with a gym each and three floors
# OSM draws the food stalls as one big shape: the ground stays open and the two real roofs come from the satellite picture. The rest here are the small gate houses that models.py builds
SKIP=['1359652338','1158936648','1159010179']
GONE=['1159010179','1141643444','1154143679'] # the pool of the hostels, its roof and the path to it: a tower stands there on the picture of 2026
SHEDS=[[(-46,-22),(8,-26),(48,84),(4,84)],[(50,142),(92,128),(114,192),(66,200)]] # car parks under solar roofs
HOSTELS={'1141643440':dict(L=19,paint=[OCHRE,CORAL]),'1158516081':dict(L=17),'1568303891':dict(L=16,floors=8,paint=NEWSET),'1568303897':dict(L=16,floors=8,paint=NEWSET,step=1),'1568303899':dict(L=16,floors=8,paint=NEWSET,step=1)}
NAMES={'1141643440':'B7 Block','1151360713':'B2 Block','1158516081':'B4 Block','1158516082':'B5 Block','1158515143':'B6 Block','1158512990':'G4 Block','1158514978':'G3 Block','1158514979':'G2 Block','15765627':'G1 Block','1141643445':'Mess and Gym','1356153775':'Blue Dove','1159753599':'Faculty Apartments','1164410983':'Faculty Apartments','1164291981':'Faculty Apartments','15777926':'Laundry and GHS Library','1158191366':'Boxing and MMA'}
CAMPUS={**{i:dict(paint=17,cls='apartments',seed=22) for i in('1159753599','1164410983','1164291981')},'1141643445':dict(paint=OCHRE,cls='university',seed=30),'1356153775':dict(paint=OCHRE,cls='university',seed=40,h=13.5),'1164291057':dict(paint=OCHRE,cls='industrial',seed=9),'1159010179':dict(paint=OCHRE,cls='university',seed=12,h=5),'15777926':dict(paint=BUFF,cls='university',seed=50),'1158936647':dict(paint=9,cls='shed')}
# built after the footprint sets were made and not in OSM yet: outlines read off Sentinel-2 (about 8 m exact), eight to ten floors counted from the road. In campus grid metres (along, across)
def grid(P): c,s=.9354,-.3535;return [(u*c-v*s,u*s+v*c) for u,v in P]
EXTRA=[dict(p=grid([(-276,-192),(-160,-192),(-160,-174),(-258,-174),(-258,-152),(-183,-152),(-183,-134),(-276,-134)]),floors=9,step=1,L=17,paint=NEWSET,id=1)]
# the hostel blocks behind Joggers Park, base outlines off the satellite picture of 2026 (about 3 m exact), floors counted from shadows and from Manipal University Road, where their coral, yellow and ochre show over the trees. 'model': built in ghs.py
TOWERS=[YELLOW,CORAL,OCHRE,CORAL]
EXTRA+=[dict(p=p,floors=f,L=17,paint=TOWERS,id=i) for i,f,p in((2,(9,10),[(-138.7,270.8),(-125.8,266.1),(-113.4,301.2),(-162.9,321.5),(-166.6,308.3),(-130.6,294.3)]),(3,(9,9),[(-248.6,301.8),(-213.4,288.9),(-208.2,302.4),(-243.5,316.8)]),(4,(10,10),[(-242.3,332),(-207.8,317.3),(-187.9,370.2),(-200.4,374.7),(-215.1,337.2),(-237.9,344.5)]),(5,(10,10),[(-235.7,360.7),(-221,355.5),(-208.5,390.1),(-187.9,382.7),(-181.3,396.7),(-216.6,410.7)]))]
GHSE=[(-214.4,421.8),(-171,407.1),(-162.9,427.7),(-207.8,443.1)];GHSF=[(-203.8,276.3),(-173.7,265.7),(-161.9,290.2),(-196.5,304.2)];GHSG=[(-187,318.6),(-174.4,312),(-170,324.5),(-180.3,329.6)];GHSH=[grid([(-320,353),(-292,353),(-292,371),(-320,371)]),grid([(-334,352),(-322,352),(-322,367),(-334,367)])] # services, the annex of the turf building, the red canopy, two low flat roofs
EXTRA+=[dict(p=p,model=1) for p in(GHSE,GHSF,*GHSH)]
GATES=[(6.2,120.9),(244.2,207.8),(-26.5,134.2)]

# the places everyone goes to. Positions from OpenStreetMap (Baba, Janak, Highway King) and from the published addresses; hot() stands each at the edge of its street, front to the street
import numpy as np,shapely as _s
HK=(692,1362)
# name, kind, a point of its front line, how far that front stands from the middle of the street. All read off street panoramas of April 2026: bearings from two or three standpoints each. The streets of the map run up to 8 m
# beside where the panoramas put them, so only the distance to the street and the place along it are taken over
HOT=[('Janak Ki Thadi','janak',-172.4,-384.6,9.6,12),('Baba Ki Thadi, Dahmi Kalan','thadi',38,924,None,7.5),('Stoa','stoa',-10.6,886.6,7.4,12),('Highland','bar',-197,-571.5,10,20),('The Liquor Shop and Mystery Machine 0.2','row',198.4,1032,10.2,13),('D-Town','dtown',232.6,1025.3,17.5,18),('Mystery Machine','mm',-148,-393,14.5,13),('CrossRoads Cafe','cross',510.5,547,7,13)]
# the ground each takes up: from left to right seen from the street, and from the back to the front
ZONE={'stoa':(-5,24,-31,3),'bar':(-20.5,29,-42,5),'row':(-12,16,-9,5.5),'dtown':(-28,34,-14,12.5),'mm':(-13,14,-24,9.5),'janak':(-7.5,22,-6,4.5),'cross':(-20,13,-21,4),'thadi':(-6,6,-4,5)}
# Highway King on the expressway: middle of the front, width, and the edge of the paved forecourt
HKF=[(682,1368.6),(741,1347.0)];HKP=[(664,1415),(654,1368),(676,1352),(768,1322),(800,1360),(806,1398),(700,1439),(674,1450)]
def hot(E):
    O=[]
    for n,k,x,z,D,r in HOT:
        p=_s.Point(x,z);e=min((e for e in E if e[2] in(3,4,5,6)),key=lambda e:_s.LineString(e[8]).distance(p));l=_s.LineString(e[8]);s=l.project(p);q=l.interpolate(s);v=np.array([x-q.x,z-q.y]);d=np.hypot(*v);a=l.interpolate(max(0,s-2));b=l.interpolate(s+2);t=np.array([b.x-a.x,b.y-a.y]);t/=np.hypot(*t);m=np.array([-t[1],t[0]]);m=m if m@v>0 else -m;w=D or min(max(d,e[6]/2+r*.62+2.2),e[6]/2+r+14);O.append((n,k,q.x+m[0]*w,q.y+m[1]*w,r))
    return O
def face(E,x,z): p=_s.Point(x,z);l=min((_s.LineString(e[8]) for e in E if e[2] in(3,4,5,6)),key=lambda l:l.distance(p));q=l.interpolate(l.project(p));return float(np.degrees(np.arctan2(q.x-x,q.y-z)))
def zones(E,pad=0):
    Z=[]
    for n,k,x,z,r in hot(E): a=np.radians(face(E,x,z));u=np.array([np.cos(a),-np.sin(a)]);f=np.array([np.sin(a),np.cos(a)]);x0,x1,b0,b1=ZONE[k];Z.append(_s.Polygon([np.array([x,z])+u*i+f*j for i,j in((x0-pad,b0-pad),(x1+pad,b0-pad),(x1+pad,b1),(x0-pad,b1))]))
    return Z+[_s.Polygon(HKP)]
NEEMS=[(129.4,420.0,9),(131.3,426.9,8),(135.3,431.4,9),(126.9,414.9,6),(134.6,456.6,8),(105.4,564.6,9),(125.2,575.2,7),(139.5,560.5,7),(142.5,567.5,8),(149,563,7),(147,574.5,8),(155,570,7),(138,549,7),(221.0,1018.8,9)] # over the stalls at the junction
SHOPS=[(n,c,x,z) for c,L in {'cafe':[('Cafe DR Khokha',630,-408),('Jaipur Cafe',51,434),('Du Cafe',515,560),('Tejasvi Cafe',632,-437),('Sukoon Cafe',807,-613),('CraveOnn',856,-563),('Pioneer Cafe',786,-379),('The Yumzee Cafe',258,-98)],'restaurant':[('Chill Out Restaurant',-155,-456),('Temptation Jaipur',-164,-522),('Burger Farm',-50,129),('Home Pizza',90,586),('Kumawat Paratha Junction',110,534),('Paratha Junction A to Z',474,-292)],'hotel':[('Townhouse Highway King',627,334)]}.items() for n,x,z in L]
