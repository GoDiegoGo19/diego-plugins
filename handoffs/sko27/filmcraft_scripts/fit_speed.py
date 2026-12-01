import cv2,numpy as np,json,subprocess,sys
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; T=254016000000
EXP={'D1':"/Volumes/IC_23/18_SKO_27/07_REVIEW/261118_SNEAK_PEEKS/DAY1_BE_BOLD_SneapPeak_v01.mp4",'D2':"/Volumes/IC_23/18_SKO_27/07_REVIEW/261118_SNEAK_PEEKS/DAY2_BE_PREPARED_SneakPeak_v01.mp4",'D3':"/Volumes/IC_23/18_SKO_27/07_REVIEW/261118_SNEAK_PEEKS/DAY3_BE_UNDENIABLE_SneakPeak_01.mp4"}
OFF={'D1':0.0,'D2':0.64,'D3':0.0}   # export time = seq time - OFF? (D2 export layer starts at 0.64)
def path(i): return json.loads(subprocess.run([FC,"exec","media.status",json.dumps({"item":i})],capture_output=True,text=True).stdout)[0]['path']
def read(p,t0,t1,w=160,h=90):
    c=cv2.VideoCapture(p); fps=c.get(cv2.CAP_PROP_FPS); c.set(cv2.CAP_PROP_POS_MSEC,max(0,t0)*1000); out=[]
    while True:
        ok,f=c.read()
        if not ok: break
        t=c.get(cv2.CAP_PROP_POS_MSEC)/1000-1/fps
        if t>t1: break
        H,Wd=f.shape[:2]
        if H!=1080: pad=np.zeros((1080,1920,3),np.uint8); y=(1080-H)//2; pad[y:y+H,:Wd]=f; f=pad
        out.append((t,cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)))
    return fps,out
res=[]
for d,sid in [('D1',501),('D2',520),('D3',525)]:
    s=json.load(open(f'{d}_inspect_now.json'))
    for tr in s['video']:
        if tr['name']=='DIFF_CHECK': continue
        for c in tr['items']:
            if not c['enabled'] or abs(c['speed']-1)<1e-4: continue
            st,en,sin,sp=c['start']/T,c['end']/T,c['sourceIn']/T,c['speed']
            p=path(c['item'])
            dur=en-st; a=st+0.15*dur; b=en-0.15*dur
            _,E=read(EXP[d],a-OFF[d],b-OFF[d])
            sfps,S=read(p,max(0,sin-1.5),sin+dur*max(sp,1.0)+1.5)
            pts=[]
            for te,g in E[::2]:
                errs=[(float(np.abs(g-x).mean()),ts) for ts,x in S]; e0,ts=min(errs)
                pts.append((te+OFF[d]-st,ts,e0))
            X=np.array([p_[0] for p_ in pts]); Y=np.array([p_[1] for p_ in pts]); Er=np.array([p_[2] for p_ in pts])
            k,b0=np.polyfit(X,Y,1); r=np.abs(Y-(k*X+b0))
            m=r<2/sfps
            if m.sum()>3: k,b0=np.polyfit(X[m],Y[m],1)
            row=dict(day=d,sid=sid,track=tr['name'],clip=c['clip'],name=c['name'][:40],start=round(st,3),fc_speed=round(sp,4),fc_in=round(sin,3),fit_speed=round(float(k),4),fit_in=round(float(b0),3),src_fps=round(sfps,3),med_err=round(float(np.median(Er)),2),n=int(m.sum()),of=len(pts))
            res.append(row); print(row,flush=True)
json.dump(res,open('speed_fit.json','w'),indent=1)
