# What is known of the campus, by OpenStreetMap id. Floors and wall colours were written down from published photographs and from looking at the place; outlines, names and streets come from OpenStreetMap
OCHRE,CORAL,YELLOW,BRICK,BUFF=18,20,22,23,16 # numbers in the paint list, see src/ncr/places.js
OLDSET=[YELLOW,CORAL,BRICK,CORAL,YELLOW,BUFF];NEWSET=[YELLOW,CORAL,YELLOW,CORAL,BUFF]
CAMPUSAREA=['495716022','1158554635']
ROADS={'758426673':'Manipal University Road','160118929':'Vinayak Marg','758426672':'Dahmi Kalan Road'}
WIDTH={'758426673':9.0,'160118929':7.4}
DIRT={'160118929':-190} # beyond this the tar is gone
# modelled one by one in models.py: AB1, AB2, AB3, lecture halls, administration, knowledge centre, old mess
MODELS=['1165313085','1165312335','1244851612','1359652183','1158522861','1581553392','1162173991']
# OSM draws the food stalls as one big shape: the ground stays open and the two real roofs come from the satellite picture. The rest here are the small gate houses that models.py builds
SKIP=['1359652338','1158936648']
SHEDS=[[(-46,-22),(8,-26),(48,84),(4,84)],[(50,142),(92,128),(114,192),(66,200)]] # car parks under solar roofs
HOSTELS={'1141643440':dict(L=19),'1158516081':dict(L=17),'1568303891':dict(L=16,floors=8,paint=NEWSET),'1568303897':dict(L=16,floors=8,paint=NEWSET,step=1),'1568303899':dict(L=16,floors=8,paint=NEWSET,step=1)}
NAMES={'1141643440':'B7 Block','1151360713':'B2 Block','1158516081':'B4 Block','1158516082':'B5 Block','1158515143':'B6 Block','1158512990':'G4 Block','1158514978':'G3 Block','1158514979':'G2 Block','15765627':'G1 Block','1141643445':'Mess and Gym','1356153775':'Blue Dove','1159753599':'Faculty Apartments','1164410983':'Faculty Apartments','1164291981':'Faculty Apartments','15777926':'Laundry and GHS Library','1158191366':'Boxing and MMA'}
CAMPUS={**{i:dict(paint=17,cls='apartments',seed=22) for i in('1159753599','1164410983','1164291981')},'1141643445':dict(paint=OCHRE,cls='university',seed=30),'1356153775':dict(paint=OCHRE,cls='university',seed=40,h=13.5),'1164291057':dict(paint=OCHRE,cls='industrial',seed=9),'1159010179':dict(paint=OCHRE,cls='university',seed=12,h=5),'15777926':dict(paint=BUFF,cls='university',seed=50),'1158936647':dict(paint=9,cls='shed')}
# built after the footprint sets were made and not in OSM yet: outlines read off Sentinel-2 (about 8 m exact), eight to ten floors counted from the road. In campus grid metres (along, across)
def grid(P): c,s=.9354,-.3535;return [(u*c-v*s,u*s+v*c) for u,v in P]
EXTRA=[dict(p=grid([(-276,-192),(-160,-192),(-160,-174),(-258,-174),(-258,-152),(-183,-152),(-183,-134),(-276,-134)]),floors=9,step=1,L=17,paint=NEWSET,id=1),dict(p=grid([(-48,-109),(-26,-109),(-26,-97),(-48,-97)]),h=4,paint=OCHRE,name='Nothing Before Coffee'),dict(p=grid([(-14,-106),(8,-106),(8,-94),(-14,-94)]),h=4,paint=OCHRE)]
GATES=[(6.2,120.9),(244.2,207.8),(-26.5,134.2)]

# the places everyone goes to. Positions from OpenStreetMap (Baba, Janak, Highway King) and from the published addresses; hot() stands each at the edge of its street, front to the street
import numpy as np,shapely as _s
HK=(692,1362)
HOT=[('Baba Ki Thadi','thadi',-72,-42,7.5),('Janak Ki Thadi','janak',-168,-389,11),('Baba Ki Thadi, Dahmi Kalan','thadi',38,924,7.5),('Stoa','stoa',-15,883,15),('Highland','bar',-185,-580,13),
 # the row on Dahmi Kalan Road: both stand 13.5 m from its middle, left and right of one party wall
 ('Mystery Machine 0.2','mm2',196.3,1039.7,11),('The Liquor Shop','theka',182.3,1027.6,11.4),('D-Town','dtown',230,1017,18),('Mystery Machine','mm',-148,-378.3,11.5),('CrossRoads Cafe','cross',508.8,544.4,9)]
def hot(E):
    O=[]
    for n,k,x,z,r in HOT:
        p=_s.Point(x,z);e=min((e for e in E if e[2] in(3,4,5,6)),key=lambda e:_s.LineString(e[8]).distance(p));l=_s.LineString(e[8]);s=l.project(p);q=l.interpolate(s);v=np.array([x-q.x,z-q.y]);d=np.hypot(*v);a=l.interpolate(max(0,s-2));b=l.interpolate(s+2);t=np.array([b.x-a.x,b.y-a.y]);t/=np.hypot(*t);m=np.array([-t[1],t[0]]);m=m if m@v>0 else -m;w=max(d,e[6]/2+r*.62+2.2);w=min(w,e[6]/2+r+14);O.append((n,k,q.x+m[0]*w,q.y+m[1]*w,r))
    return O
SHOPS=[(n,c,x,z) for c,L in {'cafe':[('Cafe DR Khokha',630,-408),('Jaipur Cafe',51,434),('Du Cafe',515,560),('Tejasvi Cafe',632,-437),('Sukoon Cafe',807,-613),('CraveOnn',856,-563),('Pioneer Cafe',786,-379),('Brew & Bunk Cafe',130,473),('The Jungle Courtyard',124,449),('The Yumzee Cafe',258,-98)],'restaurant':[('Chill Out Restaurant',-155,-456),('Temptation Jaipur',-164,-522),('Burger Farm',-50,129),('Home Pizza',90,586),('Kumawat Paratha Junction',110,534),('New New York Pizzeria',130,473),('Paratha Junction A to Z',474,-292),('Bulbul Food Court',123,418)],'hotel':[('Townhouse Highway King',627,334)]}.items() for n,x,z in L]
