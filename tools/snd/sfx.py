# Tyre squeal, road, air, loose ground and crashes from CC0 recordings (freesound.org) -> public/a/eng/sfx.bin. Loops are joined with a crossfade and held at an even level.
import numpy as np,wave,sys,json,struct
from scipy.signal import butter,sosfiltfilt,resample_poly
from scipy.ndimage import gaussian_filter1d
src,out=sys.argv[1:3]
def rd(f,a,b): w=wave.open(f'{src}/{f}.wav'); x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.; return x[int(a*44100):int(b*44100)]
def loop(x,sr,lo,hi,X=.6,lev=.16,even=.12):
    s=butter(2,[lo,hi],'band',fs=44100,output='sos'); x=sosfiltfilt(s,x); e=np.sqrt(gaussian_filter1d(x*x,44100*even)); x=x/(e+1e-5); n=int(X*44100); t=np.linspace(0,np.pi/2,n); y=x[:-n].copy(); y[:n]=x[:n]*np.sin(t)+x[-n:]*np.cos(t); y=resample_poly(y,sr,44100); y=y*lev/np.sqrt((y*y).mean()); return np.tanh(y*1.2)/1.2,sr
def shot(x,sr,lo,pk=.9): x=sosfiltfilt(butter(2,lo,'high',fs=44100,output='sos'),x); n=len(x); x[:60]*=np.linspace(0,1,60); k=n//4; x[n-k:]*=np.linspace(1,0,k)**2; x=resample_poly(x,sr,44100); return x*pk/abs(x).max(),sr
S={'squeal':loop(rd('71739',3.6,12.6),24000,520,9000,1.2,.17,.25),'road':loop(rd('383476',8,14.6),16000,35,3500),'air':loop(rd('685233',2,9.6),22050,220,8000),'dirt':loop(rd('685233',12,18.6),22050,70,9000,.6,.17,.5),'crash':shot(rd('237375',.40,2.6),32000,45),'knock':shot(rd('726486',.05,.75),32000,60)}
h={};p=[];o=0
for k,(x,sr) in S.items(): h[k]=[o,len(x),sr]; o+=len(x); p.append(np.clip(x*32767,-32767,32767).astype('<i2')); print(k,len(x)/sr,'s peak',round(float(abs(x).max()),2))
j=json.dumps(h).encode(); j+=b' '*((-len(j)-4)%4); d=struct.pack('<I',len(j))+j+np.concatenate(p).tobytes(); open(out,'wb').write(d); print(len(d)//1024,'KB')
