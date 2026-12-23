# ground layers, asphalt, grass cards. run from the folder holding ph/
import cv2,numpy as np,sys,os
sys.path.insert(0,'/home/claude/sketchracer/tools')
O='/home/claude/sketchracer/public/a/tex/'
def sv(n,im,q=80): cv2.imwrite(O+n+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q])
def lay(out,src,mean,sat=1.,contrast=1.):
    i=(cv2.imread(f'ph/{src}/Diffuse.jpg')/255.)**2.2;l=i@np.array([.07,.72,.21]);i=l[...,None]+(i-l[...,None])*sat;m=i.mean((0,1));i=m+(i-m)*contrast;i=i/np.maximum(i.mean((0,1)),1e-3)*np.array(mean[::-1]);sv(out+'_d',(np.clip(i,0,1)**(1/2.2)*255+.5).astype(np.uint8));sv(out+'_n',cv2.imread(f'ph/{src}/nor_gl.jpg'),82)
lay('grass','leafy_grass',(.085,.125,.032),.9,1.0); lay('forest','forest_leaves_02',(.115,.092,.045),.8,.9); lay('rock','rock_face_03',(.20,.195,.18),.35,1.0); lay('gravel','gravel_floor',(.30,.275,.23),.6,1)
lay('drygrass','withered_grass',(.27,.215,.105),1,.9); lay('soil','rocky_trail',(.24,.19,.125),1,1); lay('cliff','marble_cliff_01',(.36,.30,.22),.8,.8)
lay('sand','sandstone_cracks',(.44,.235,.125),1,.9); lay('dirt','rocky_trail',(.36,.21,.13),.9,1); lay('redrock','cliff_side',(.40,.165,.082),1,1)
# asphalt: r=albedo g=roughness-ish macro from a second scan, plus normal
a=cv2.imread('ph/asphalt_track/Diffuse.jpg',0).astype(np.float32);b=cv2.imread('ph/asphalt_04/Diffuse.jpg',0).astype(np.float32);c=cv2.imread('ph/worn_asphalt/Diffuse.jpg',0).astype(np.float32)
nz=lambda x,s:np.clip((x-x.mean())/x.std()*s+128,0,255);sv('asphalt_d',np.dstack([nz(c,34),nz(b,40),nz(a,38)]).astype(np.uint8),85);sv('asphalt_n',cv2.imread('ph/asphalt_track/nor_gl.jpg'),85)
