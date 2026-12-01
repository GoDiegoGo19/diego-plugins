# Affine from source (as FilmCraft places it at 100%: centred in 1920x1080, SAR applied) to export frame
import cv2,numpy as np,sys
exp,src,te,ts=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
def grab(p,t):
    c=cv2.VideoCapture(p); c.set(cv2.CAP_PROP_POS_MSEC,t*1000); ok,f=c.read(); return cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
e=grab(exp,te); s=grab(src,ts)
h,w=s.shape; canvas=np.zeros((1080,1920),np.uint8); y0=(1080-h)//2; x0=(1920-w)//2
canvas[max(0,y0):max(0,y0)+min(h,1080), max(0,x0):max(0,x0)+min(w,1920)]=s[:1080,:1920]
o=cv2.SIFT_create(4000); ks,ds=o.detectAndCompute(canvas,None); ke,de=o.detectAndCompute(e,None)
m=cv2.BFMatcher().knnMatch(ds,de,k=2); g=[a for a,b in m if a.distance<0.7*b.distance]
ps=np.float32([ks[a.queryIdx].pt for a in g]); pe=np.float32([ke[a.trainIdx].pt for a in g])
A,inl=cv2.estimateAffine2D(ps,pe,ransacReprojThreshold=2)
sx=A[0,0]; sy=A[1,1]; cx=A[0,0]*960+A[0,1]*540+A[0,2]; cy=A[1,0]*960+A[1,1]*540+A[1,2]
print(f'matches {len(g)} inliers {int(inl.sum())}  scaleX {sx:.4f} scaleY {sy:.4f} shear {A[0,1]:.4f},{A[1,0]:.4f}  centre->({cx:.1f},{cy:.1f})')
w2=cv2.warpAffine(canvas,A,(1920,1080)); print('residual',float(cv2.absdiff(w2,e)[100:980,100:1820].mean()), 'identity',float(cv2.absdiff(canvas,e)[100:980,100:1820].mean()))
