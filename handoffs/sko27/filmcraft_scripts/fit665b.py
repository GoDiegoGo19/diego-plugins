from PIL import Image, ImageChops, ImageStat
import glob
R=4
src=[Image.open(p).convert('L') for p in sorted(glob.glob('fit665/all/*.png'))]
exp=[Image.open(p).convert('L') for p in sorted(glob.glob('fit665/exp/*.png'))]
def render(im,s,px,py):
    sc=im.resize((round(480*s),round(270*s)),Image.BILINEAR)
    c=Image.new('L',(480,270),0); c.paste(sc,(round((px-960*s)/R),round((py-540*s)/R))); return c
def err(a,b):
    d=ImageChops.difference(a,b)
    return (ImageStat.Stat(d.crop((0,0,480,105))).mean[0]*105+ImageStat.Stat(d.crop((0,150,480,270))).mean[0]*120)/225
def fit(e,j0,j1):
    best=None
    for j in range(j0,j1):
        for si in range(100,124,2):
            s=si/100
            for px in range(900,1021,16):
                for py in range(440,681,16):
                    v=err(render(src[j],s,px,py),e)
                    if best is None or v<best[0]: best=(v,j,s,px,py)
    v,j,s,px,py=best
    for jj in range(max(0,j-2),min(len(src),j+3)):
        for si in range(int(s*1000)-20,int(s*1000)+21,4):
            for x in range(px-16,px+17,4):
                for y in range(py-16,py+17,4):
                    vv=err(render(src[jj],si/1000,x,y),e)
                    if vv<best[0]: best=(vv,jj,si/1000,x,y)
    return best
import sys
for k in [int(a) for a in sys.argv[1:]]:
    e=exp[k]
    # time scan at fixed guess
    sc=sorted((err(render(src[j],1.09,960,560),e),j) for j in range(len(src)))[:3]
    j=sc[0][1]
    print('exp frame',k,'time-scan best',sc, 'fit',fit(e,max(0,j-3),min(len(src),j+4)),flush=True)
