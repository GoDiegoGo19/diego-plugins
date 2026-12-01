import cv2,numpy as np,json
from PIL import Image,ImageDraw,ImageFont
exec(open('fit_title.py').read().split("def render")[0])
SS=4
def render(text,font,size,track,stroke,cx,cy,W_=1920,H_=1080):
    f=ImageFont.truetype(FD+font,round(size*SS))
    ws=[f.getlength(ch) for ch in text]; W=sum(ws)+track*SS*(len(text)-1)
    bb=f.getbbox('B'); capc=(bb[1]+bb[3])/2
    im=Image.new('L',(W_*SS,H_*SS),0); d=ImageDraw.Draw(im); x=cx*SS-W/2
    for ch,w in zip(text,ws):
        d.text((x,cy*SS-capc),ch,font=f,fill=255,stroke_width=round(stroke*SS),stroke_fill=255); x+=w+track*SS
    im=im.resize((W_,H_),Image.LANCZOS)
    return np.asarray(im,np.float32)[:,:,None]/255
def cost(p):
    a=render('Be Prepared',*p); comp=255*a+bg*(1-a)
    return float(np.abs(comp[Y0:Y1,X0:X1]-e[Y0:Y1,X0:X1]).mean())
p=['Montserrat-SemiBold.ttf',97.0,0.0,1.0,975.0,510.0]; c=cost(p); print('start',c,flush=True)
for st in [(1,1.0),(2,0.5),(3,0.25),(4,1.0),(5,1.0),(1,0.5),(2,0.25),(3,0.25),(4,0.5),(5,0.5),(1,0.25),(4,0.25),(5,0.25)]:
    i,d=st; improved=True
    while improved:
        improved=False
        for sg in (1,-1):
            q=list(p); q[i]+=sg*d
            if i==3 and q[i]<0: continue
            cc=cost(q)
            if cc<c-1e-3: c,p=cc,q; improved=True; break
    print(st,round(c,3),p,flush=True)
for font in ['Montserrat-Bold.ttf','Montserrat-Medium.ttf']:
    q=list(p); q[0]=font; print(font,cost(q))
json.dump(p,open('title_fit.json','w'))
