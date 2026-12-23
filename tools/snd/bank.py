# Real engine recordings (CC0, freesound.org) -> banks of engine cycles. Each recording is unrolled along the crank: a fixed number of samples per cycle, sorted by revs, so the game can play the cycles recorded at the revs it needs.
# usage: python3 bank.py <dir with <id>.wav, 44.1 kHz mono> <out dir>
import numpy as np,wave,sys,json,struct
from scipy.signal import stft,butter,sosfiltfilt,filtfilt
from scipy.ndimage import gaussian_filter1d,map_coordinates
src,out=sys.argv[1:3]; SR=44100
# file, guide (seconds, Hz of the loudest order), that order per crank turn, scale: how much deeper than life it is played
S={'v12':('457560',[(.03,43),(.70,43),(.90,78),(1.5,115),(2.1,170),(2.7,215),(3.56,312)],3,1),
 'v12f':('457560',[(1.0,82),(1.5,115),(2.1,170),(2.7,215),(3.56,312)],2,1),
 'f360a':('241083',[(3.0,92),(3.6,75),(4.25,62)],4,1),'f360b':('241083',[(13.05,103),(14.0,100),(14.6,122),(15.2,146),(16.6,156)],4,1),
 'dyno':('496171',[(18.4,166),(20,190),(22,262),(24,360),(25.4,400)],4,1),
 'pors':('90404',[(2.75,48),(3.8,47),(4.4,72),(5,103),(5.95,130)],1.5,1.15),
 'maser':('585215',[(5.6,48),(7.9,49),(8.2,80),(8.6,135),(9.1,165),(9.55,208)],4,1.45),
 'mida':('119449',[(3,40),(6,40)],2,.62),'must':('205508',[(1.05,142),(1.7,137),(2.0,150),(2.5,205),(3.05,255)],4,1.32)}
CARS={'corsaro':['v12'],'falcata':['f360a','f360b','v12f'],'nocturne':['f360a','f360b','dyno'],'kaida':['pors'],'rampart':['maser'],'brute':['mida','must']}
def unroll(f,g,o,sc):
    w=wave.open(f'{src}/{f}.wav'); x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.
    t0,t1=g[0][0],g[-1][0]; a=int((t0-.15)*SR); a=max(a,0); x=x[a:int((t1+.15)*SR)]; T=np.arange(len(x))/SR+a/SR; gt,gf=np.array(g).T
    guide=np.exp(np.interp(T[::64],gt,np.log(gf)))
    # follow the ridge near the guide, then lock the phase to it
    fr,tt,Z=stft(x,SR,nperseg=4096,noverlap=4096-256,nfft=16384); P=abs(Z); tt=tt+a/SR; F=np.interp(tt,T[::64],guide); r=[]
    for k in range(len(tt)): m=(fr>F[k]*.84)&(fr<F[k]*1.18); p=P[m,k]; q=p**4; r.append((q*fr[m]).sum()/(q.sum()+1e-30))
    r=gaussian_filter1d(np.array(r),2.0); fi=np.interp(T,tt,r); ph=np.cumsum(fi)/SR
    for bw in (14,20): # what is left of the ridge after winding it back is its slow phase error
        z=x*np.exp(-2j*np.pi*ph); b,c=butter(2,bw/(SR/2)); z=filtfilt(b,c,z.real)+1j*filtfilt(b,c,z.imag); e=np.unwrap(np.angle(z))/(2*np.pi); e=gaussian_filter1d(e,SR*.012); ph=ph+e
    f2=np.gradient(gaussian_filter1d(ph,60))*SR; cyc=ph/(2*o); c0=np.ceil(np.interp(t0,T,cyc)); c1=np.floor(np.interp(t1,T,cyc)); n=int(c1-c0); rpm=np.interp(np.interp(c0+np.arange(n)+.5,cyc,T),T,gaussian_filter1d(f2,1500))*60/o
    hp=butter(2,28/(SR/2),'high',output='sos'); x=sosfiltfilt(hp,x)
    # recordings differ in microphone and distance: bring each part of the way to the same balance of lows and highs
    X=np.fft.rfft(x); fq=np.fft.rfftfreq(len(x),1/SR); pw=abs(X)**2; bd=[(28,120,-11),(120,400,-4),(400,1200,-4),(1200,3500,-9),(3500,9000,-17)]; lv=[10*np.log10(pw[(fq>=a)&(fq<b)].sum()/pw.sum()+1e-9) for a,b,_ in bd]; G=[np.clip((t-l)*.65,-10,13) for (_,_,t),l in zip(bd,lv)]
    x=np.fft.irfft(X*10**(np.interp(np.log(np.maximum(fq,20)),[np.log((a*b)**.5) for a,b,_ in bd],G)/20),len(x)); print('  balance',[round(v) for v in lv],'eq',[round(float(v)) for v in G])
    M=int(min(1536,max(512,np.ceil(17000*120/np.percentile(rpm,15)/128)*128)))
    at=np.interp(c0+np.arange(n*M)/M,cyc,np.arange(len(x))); y=map_coordinates(x,[at],order=3)
    # even level: the game sets the loudness
    e=np.sqrt(np.convolve(y*y,np.ones(M*3)/(M*3),'same'))+1e-5; y=y/gaussian_filter1d(e,M)
    # how alike neighbouring cycles are: 1 means perfectly aligned
    Y=y.reshape(n,M); co=np.mean([np.corrcoef(Y[i],Y[i+1])[0,1] for i in range(n-1)]); print(f'{f} cycles {n} M {M} rpm {rpm[0]*sc:.0f}..{rpm[-1]*sc:.0f} min {rpm.min()*sc:.0f} max {rpm.max()*sc:.0f} alike {co:.2f} err {np.ptp(e)if 0 else 0}')
    return y,rpm*sc,M,sc,n,co
C={k:unroll(*v) for k,v in S.items()}
for car,L in CARS.items():
    head=[]; pcm=[]; off=0
    for k in L:
        y,rpm,M,sc,n,co=C[k]; y=np.clip(y*.2,-1,1); head.append({'at':off,'m':M,'n':n,'k':sc,'q':round(float(max(0,co)),2),'rpm':[int(v) for v in rpm]}); pcm.append(np.clip(y*32767,-32767,32767).astype('<i2')); off+=len(y)
    h=json.dumps(head,separators=(',',':')).encode(); h+=b' '*((-len(h)-4)%4); d=struct.pack('<I',len(h))+h+np.concatenate(pcm).tobytes(); open(f'{out}/{car}.bin','wb').write(d); print(car,len(d)//1024,'KB')
