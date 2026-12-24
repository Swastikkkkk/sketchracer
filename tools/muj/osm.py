import re
# Live OpenStreetMap extract of the campus (osm/map.osm from api.openstreetmap.org/api/0.6/map) in local metres: x east, z south, from the middle of the campus
import xml.etree.ElementTree as ET,numpy as np
from pyproj import Transformer
LON,LAT=75.5638,26.84265;T=Transformer.from_crs(4326,32643,always_xy=True);OX,OY=T.transform(LON,LAT)
def read(f='osm2/map.osm'):
    r=ET.parse(f).getroot();N={};NT={}
    for n in r.iter('node'):
        x,y=T.transform(float(n.get('lon')),float(n.get('lat')));N[n.get('id')]=(x-OX,OY-y);t={k.get('k'):k.get('v') for k in n.findall('tag')}
        if t: NT[n.get('id')]=t
    W=[(w.get('id'),{k.get('k'):k.get('v') for k in w.findall('tag') if not(k.get('k')=='name' and re.search('sund[ae]r ?one',k.get('v'),re.I))},[a.get('ref') for a in w.findall('nd') if a.get('ref') in N]) for w in r.iter('way')];Wd={w[0]:w for w in W}
    R=[(q.get('id'),{k.get('k'):k.get('v') for k in q.findall('tag')},[(m.get('type'),m.get('ref'),m.get('role')) for m in q.findall('member')]) for q in r.iter('relation')];return N,NT,W,Wd,R
