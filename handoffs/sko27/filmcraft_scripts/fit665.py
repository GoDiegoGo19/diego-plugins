# Fit scale + position of a source frame to an export frame (PIL only).
# Export pixel = source scaled by s about anchor (960,540), placed with position (px,py).
import sys
from PIL import Image, ImageChops, ImageStat
R=4  # work at 1/R res
def load(p): return Image.open(p).convert('L')
def render(src,s,px,py):
    w,h=src.size
    sw,sh=round(w*s/R),round(h*s/R)
    sc=src.resize((sw,sh),Image.BILINEAR)
    canvas=Image.new('L',(1920//R,1080//R),0)
    # top-left of scaled image = position - anchor*s
    x0=round((px-960*s)/R); y0=round((py-540*s)/R)
    canvas.paste(sc,(x0,y0))
    return canvas
def err(a,b,mask=None):
    return ImageStat.Stat(ImageChops.difference(a,b)).mean[0]
def fit(srcp,expp):
    src=load(srcp); exp=load(expp).resize((1920//R,1080//R),Image.BILINEAR)
    # ignore the title band (centre) by comparing only the top 35% and bottom 25%
    best=None
    for si in range(100,121,1):
        s=si/100
        for px in range(860,1061,8):
            for py in range(480,601,8):
                e=err(render(src,s,px,py),exp)
                if best is None or e<best[0]: best=(e,s,px,py)
    e,s,px,py=best
    for si in range(int(s*1000)-10,int(s*1000)+11,2):
        for x in range(px-8,px+9,2):
            for y in range(py-8,py+9,2):
                ee=err(render(src,si/1000,x,y),exp)
                if ee<best[0]: best=(ee,si/1000,x,y)
    base=err(render(src,1.0,960,540),exp)
    return best,base
if __name__=='__main__':
    print(sys.argv[1],sys.argv[2],fit(sys.argv[1],sys.argv[2]))
