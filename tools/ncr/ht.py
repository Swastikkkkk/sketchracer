import urllib.request,re,s2sphere as s2
def ls(prefix,delim='/'):
    out=[];mk=''
    while 1:
        u=f'https://storage.googleapis.com/open-buildings-temporal-data/?prefix={prefix}&delimiter={delim}&max-keys=1000&marker={mk}'; x=urllib.request.urlopen(u,timeout=60).read().decode(); out+=re.findall(r'<Prefix>([^<]+)</Prefix></CommonPrefixes>',x)+[(k,int(z)) for k,z in re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)',x)]
        m=re.search(r'<NextMarker>([^<]+)',x)
        if not m: break
        mk=m.group(1)
    return out
P=ls('v1/'); print(P[:5])
T=ls('v1/geotiffs/'); T=[t for t in T if isinstance(t,str)]; print(len(T),T[:3]); 
toks={t.split('/')[2].split('_')[0] for t in T}; print(len(toks), sorted({len(t) for t in toks}))
r=s2.RegionCoverer(); r.min_level=1; r.max_level=8; r.max_cells=60
rect=s2.LatLngRect.from_point_pair(s2.LatLng.from_degrees(28.32,76.84),s2.LatLng.from_degrees(28.90,77.60)); cov=r.get_covering(rect)
hit=set()
for t in toks:
    try: c=s2.CellId.from_token(t)
    except Exception: continue
    if any(c.intersects(x) for x in cov): hit.add(t)
print('hit',hit)
for t in hit:
    for d in sorted(x for x in T if f'/{t}_' in x)[-1:]:
        F=[f for f in ls(d) if not isinstance(f,str)]; print(d,len(F),sum(z for _,z in F)//10**6,'MB'); open('ht_files.txt','a').write('\n'.join(k for k,_ in F)+'\n')
