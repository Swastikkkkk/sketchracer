# where the two gates stand: on the campus road that OSM lets through the wall, nine metres off the middle of the street, square to the street
def at(name,p,other,off):
    ln=min((shapely.LineString(e[8]) for e in E if e[7]==name),key=lambda l:l.distance(shapely.Point(p)));s=ln.project(shapely.Point(p));a,c=ln.interpolate(s-6),ln.interpolate(s+6);t=np.array([c.x-a.x,c.y-a.y]);t/=np.hypot(*t);n=np.array([-t[1],t[0]]);n=n if n@(np.array(other)-p)>0 else -n;q=np.array(ln.interpolate(s).coords[0])
    k=np.array(other)-p;k=k/abs(k@n);m=np.array(p)+k*off;return m[0],m[1],float(np.degrees(np.arctan2(-n[0],-n[1])))
GX,GZ,GR=at('Manipal University Road',np.array([-2.,126.]),(6.,121.),10.2)
VX,VZ,VR=at('Vinayak Marg',np.array([251.,217.]),(240.,202.),10.2)
print('gates',round(GX,1),round(GZ,1),round(GR),round(VX,1),round(VZ,1),round(VR))
