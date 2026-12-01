# For export frames in a clip, find which source frame (native fps) matches best.
import cv2,numpy as np,sys,json,subprocess
exp,src,tl_start,tl_end,sin,speed=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),float(sys.argv[6])
stretch=float(sys.argv[7]) if len(sys.argv)>7 else 1.0
def frames(path,t0,t1):
    cap=cv2.VideoCapture(path); fps=cap.get(cv2.CAP_PROP_FPS); cap.set(cv2.CAP_PROP_POS_MSEC,max(0,t0)*1000)
    out=[]
    while True:
        t=cap.get(cv2.CAP_PROP_POS_MSEC)/1000; ok,f=cap.read()
        if not ok or t>t1: break
        g=cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(240,135),interpolation=cv2.INTER_AREA).astype(np.float32)
        out.append((round(t*fps),g))
    return fps,out
efps,E=frames(exp,tl_start,tl_end-0.001)
s0=sin-0.5; s1=sin+(tl_end-tl_start)*speed+0.5
sfps,S=frames(src,s0,s1)
if stretch!=1.0:
    M=np.float32([[stretch,0,120-120*stretch],[0,1,0]]); S=[(i,cv2.warpAffine(g,M,(240,135))) for i,g in S]
print('export fps',efps,'source fps',sfps,'frames',len(E),len(S))
for n,(ei,g) in enumerate(E):
    te=ei/efps; expect=(sin+(te-tl_start)*speed)*sfps
    errs=[(float(np.abs(g-s).mean()),si) for si,s in S]
    errs.sort(); b=errs[0]
    print(f'{te:6.2f} expect {expect:7.2f}  best {b[1]:4d} err {b[0]:5.2f}  2nd {errs[1][1]} {errs[1][0]:5.2f}')
