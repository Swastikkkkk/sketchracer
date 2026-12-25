# python3 tools/thumbs.py <dir of pngs> <public/muj/thumb>
import sys,glob,os;from PIL import Image;d,o=sys.argv[1:];os.makedirs(o,exist_ok=True);t=0
for f in glob.glob(d+'/*.png'):
    im=Image.open(f).convert('RGB');w,h=im.size;n=w*9//16;y=int((h-n)*.72);p=o+'/'+os.path.basename(f)[:-3]+'webp';im.crop((0,y,w,y+n)).resize((800,450),Image.LANCZOS).save(p,quality=76,method=6);t+=os.path.getsize(p)
print(t//1024,'KB')
