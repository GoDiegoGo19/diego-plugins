import numpy as np,sys
exec(open('audio_gain.py').read().split("names=sorted")[0])
names=sorted(stems)
for n in names:
    st=stems[n]
    for a in (5,20,40):
        if a*SR+4*SR>N: continue
        seg=ex[a*SR:(a+4)*SR]; best=None
        ref=st[(a)*SR-SR//2:(a+4)*SR+SR//2]
        if np.sqrt((ref**2).mean())<1e-3: continue
        c=np.correlate(ref,seg,'valid'); k=int(np.argmax(np.abs(c))); lag=(k-SR//2)/SR
        nc=abs(c[k])/np.sqrt((seg**2).sum()*(ref[k:k+len(seg)]**2).sum()+1e-12)
        print(n,a,'lag %.4fs'%lag,'norm corr %.2f'%nc)
