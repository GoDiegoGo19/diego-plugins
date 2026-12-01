from PIL import Image, ImageChops, ImageStat
s0=Image.open('fit665/s80.png').convert('L'); e=Image.open('fit665/e80.png').convert('L')
# compare only regions away from title: top band and bottom band, at half res
H=2
e2=e.resize((960,540),Image.BILINEAR)
def render(s,px,py):
    sc=s0.resize((round(1920*s/H),round(1080*s/H)),Image.BICUBIC)
    c=Image.new('L',(960,540),0); c.paste(sc,(round((px-960*s)/H),round((py-540*s)/H))); return c
def err(a):
    d=ImageChops.difference(a,e2)
    return (ImageStat.Stat(d.crop((20,20,940,200))).mean[0]+ImageStat.Stat(d.crop((20,300,940,520))).mean[0])/2
best=None
for si in range(1060,1121,5):
    for px in range(930,991,6):
        for py in range(520,601,6):
            v=err(render(si/1000,px,py))
            if best is None or v<best[0]: best=(v,si/1000,px,py)
print('coarse',best,flush=True)
v,s,px,py=best
for si in range(int(s*1000)-6,int(s*1000)+7,1):
    for x in range(px-6,px+7,2):
        for y in range(py-6,py+7,2):
            vv=err(render(si/1000,x,y))
            if vv<best[0]: best=(vv,si/1000,x,y)
print('fine',best)
print('identity',err(render(1.0,960,540)))
