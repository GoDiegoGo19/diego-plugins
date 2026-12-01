import cv2,numpy as np,sys,json
from PIL import Image,ImageDraw,ImageFont
S='/Volumes/IC_23/18_SKO_27/02_SOURCE/261119_DAY_SORT/DAY3_BE_UNDENIABLE/ACT3/665226_Portrait_Team_Employee_Work_By_VITALY_GARIEV_Artlist_HD.mp4'
E='/Volumes/IC_23/18_SKO_27/07_REVIEW/261118_SNEAK_PEEKS/DAY3_BE_UNDENIABLE_SneakPeak_01.mp4'
def grab(p,t):
    c=cv2.VideoCapture(p); c.set(cv2.CAP_PROP_POS_MSEC,t*1000); return c.read()[1]
e=cv2.cvtColor(grab(E,57.0),cv2.COLOR_BGR2RGB).astype(np.float32); s=grab(S,57.0-55.92)
A=np.float32([[1.094,0,960-960*1.094],[0,1,0]]); bg=cv2.cvtColor(cv2.warpAffine(s,A,(1920,1080)),cv2.COLOR_BGR2RGB).astype(np.float32)
Y0,Y1,X0,X1=440,600,600,1340
FD='/Users/diegorodriguez/Library/Fonts/'
def render(text,font,size,track,stroke,cx,cy):
    f=ImageFont.truetype(FD+font,size)
    # measure with tracking
    ws=[f.getlength(ch) for ch in text]; W=sum(ws)+track*(len(text)-1)
    asc=f.getbbox('B')  # cap box
    capc=(asc[1]+asc[3])/2
    im=Image.new('L',(1920,1080),0); d=ImageDraw.Draw(im)
    x=cx-W/2
    for ch,w in zip(text,ws):
        d.text((x,cy-capc),ch,font=f,fill=255,stroke_width=stroke,stroke_fill=255); x+=w+track
    return np.asarray(im,np.float32)[:,:,None]/255
def cost(p):
    a=render('Be Prepared',*p)
    comp=255*a+bg*(1-a)
    return float(np.abs(comp[Y0:Y1,X0:X1]-e[Y0:Y1,X0:X1]).mean())
best=None
for font in ['Montserrat-SemiBold.ttf','Montserrat-Bold.ttf']:
    for size in range(92,121,4):
        for track in [-2,0,2,4]:
            for stroke in [0,1,2]:
                p=(font,size,track,stroke,979,510); c=cost(p)
                if best is None or c<best[0]: best=(c,p)
print('coarse',best,flush=True)
c,p=best; p=list(p)
# coordinate refine on size,track,stroke,cx,cy
steps={1:[1],2:[0.5],3:[1],4:[2,1],5:[2,1]}
improved=True
while improved:
    improved=False
    for i,sts in steps.items():
        for st in sts:
            for sg in (1,-1):
                q=list(p); q[i]=q[i]+sg*st
                if i==3 and q[i]<0: continue
                cc=cost(tuple(q))
                if cc<c-1e-3: c,p=cc,q; improved=True
print('fine',c,p)
json.dump(p,open('title_fit.json','w'))
print('current png cost (SemiBold96?)',cost(('Montserrat-SemiBold.ttf',96,0,0,979,510)))
