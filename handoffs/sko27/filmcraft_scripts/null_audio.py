# Null test: FilmCraft audio render vs client export audio. Prints residual (export - render) in dB below export, per channel, per window.
import numpy as np,subprocess,sys
SR=48000; LAG=1024/48000
EXP={'501':("DAY1_BE_BOLD_SneapPeak_v01.mp4",0.0),'520':("DAY2_BE_PREPARED_SneakPeak_v01.mp4",0.64),'525':("DAY3_BE_UNDENIABLE_SneakPeak_01.mp4",0.0)}
def full(p):
    return np.frombuffer(subprocess.run(["ffmpeg","-nostdin","-v","error","-i",p,"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2)
sid=sys.argv[1]; ren=full(sys.argv[2]); ep,off=EXP[sid]
ex=full("/Volumes/IC_23/18_SKO_27/07_REVIEW/261118_SNEAK_PEEKS/"+ep)
# export sample i corresponds to seq time i/SR + off - LAG
s0=int(round((off-LAG)*SR))
R=ren[s0:s0+len(ex)] if s0>=0 else np.vstack([np.zeros((-s0,2),np.float32),ren])[:len(ex)]
n=min(len(R),len(ex)); R,E=R[:n],ex[:n]
# fine lag check
c=np.correlate(E[SR*5:SR*15,0],R[SR*5-200:SR*15+200,0],'valid'); print('residual lag samples',200-int(np.argmax(c)))
db=lambda a,b: 10*np.log10((a**2).mean()/max(1e-20,(b**2).mean())) if (b**2).mean()>1e-12 else float('nan')
for ch in (0,1):
    print('ch',ch,'overall null %.1f dB'%db(E[:,ch]-R[:,ch],E[:,ch]),'| export %.1f dBFS render %.1f dBFS'%(10*np.log10((E[:,ch]**2).mean()+1e-20),10*np.log10((R[:,ch]**2).mean()+1e-20)))
W=SR*int(sys.argv[3]) if len(sys.argv)>3 else SR*4
for k in range(0,n-W,W):
    print('  %5.1fs'%(k/SR+off),' '.join('ch%d %6.1f'%(ch,db(E[k:k+W,ch]-R[k:k+W,ch],E[k:k+W,ch])) for ch in (0,1)))
