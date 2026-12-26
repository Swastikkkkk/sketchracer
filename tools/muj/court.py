# Paints the last ground plots (GHSP and COLP of grounds.py; the ones before them stay as they are) into the tiles without building them again: python3 court.py publicdir. Run beside osm/ and roads.pkl, after a change to those two lists
import sys,os,json,gzip,struct,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from osm import read;from grounds import plots,GHSP,COLP
P=sys.argv[1];sys.argv=sys.argv[:2];N,NT,W,Wd,R=read();L=plots(N,W,Wd);n=len(GHSP)+len(COLP);X=json.load(open(P+'/extra.json'));o=X['plots'];g=L[len(L)-n];k=next((i for i,a in enumerate(o) if a[:2]==g[:2]),len(o));L=o[:3]+[L[3]]+o[4:35]+[L[35]]+o[36:k]+L[len(L)-n:];X['plots']=L;json.dump(X,open(P+'/extra.json','w'),separators=(',',':'),ensure_ascii=False)
for k in json.load(open(P+'/tiles.json')):
    ix,iz=map(int,k.split('_'));f=f'{P}/{k}.bin';b=bytearray(gzip.decompress(open(f,'rb').read()));o=8+4+struct.unpack_from('<I',b,8)[0];m=struct.unpack_from('<I',b,o)[0];o+=4;assert m==512*512;G=np.frombuffer(bytes(b[o:o+m]),np.uint8).reshape(512,512).copy();old=G.copy()
    gx,gz=np.meshgrid(np.arange(512)*2+1.+ix*1024,np.arange(512)*2+1.+iz*1024);B0=np.full(G.shape,-9.);x,z,c,s,w,h,r,ty=L[3];ISL=(np.abs((gx-x)*c+(gz-z)*s)<w+1)&(np.abs(-(gx-x)*s+(gz-z)*c)<h+1) # the island of the Main Gate stays green
    for i in[35]+list(range(len(L)-n,len(L))): # 35 is the oval court before the Old Mess
        x,z,c,s,w,h,r,ty=L[i];u,v=(gx-x)*c+(gz-z)*s,-(gx-x)*s+(gz-z)*c;q=np.minimum(w-np.abs(u),h-np.abs(v));t=(q>-1.5)&(q>B0)&~(ISL&(i>=len(L)-len(COLP)));G[t]=(32 if int(ty)==0 else 128)+i;B0[t]=q[t]
    for i in(4,5): x,z,c,s,w,h,r,ty=L[i];u,v=(gx-x)*c+(gz-z)*s,-(gx-x)*s+(gz-z)*c;q=np.minimum(w-np.abs(u),h-np.abs(v));t=(q>-1.5)&(q>B0)&((G<31)|np.isin(G,(132,133)));G[t]=128+i;B0[t]=q[t] # the boulevard: two boxes, and its green islands on top
    x,z,c,s,w,h,r,ty=L[35];u,v=(gx-x)*c+(gz-z)*s,-(gx-x)*s+(gz-z)*c;G[np.minimum(w-np.abs(u),h-np.abs(v))>-1.45]=128+35 # every cell the oval court touches is its own
    ga,gb=gx*.9354-gz*.3535,gx*.3535+gz*.9354;G[(ga>128)&(ga<174)&(gb>131)&(gb<136)&(G==132)]=0 # nothing of the boulevard sticks out behind the oval court
    for i in(1,2,3): x,z,c,s,w,h,r,ty=L[i];G[(np.abs((gx-x)*c+(gz-z)*s)<w+1)&(np.abs(-(gx-x)*s+(gz-z)*c)<h+1)]=32+i
    if (G!=old).any(): b[o:o+m]=G.tobytes();open(f,'wb').write(gzip.compress(bytes(b),9,mtime=0));print(k,int((G!=old).sum()),'cells')
