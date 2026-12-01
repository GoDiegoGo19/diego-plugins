# For every enabled video clip in the v02 cuts: the smallest uniform scale that fills 1920x1080 (pixel aspect as interpreted), vs what's set.
import json,subprocess,re
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; T=254016000000
PAR={'16:15':547/500,'6:5':40/33}
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True); return json.loads(p.stdout) if p.stdout.strip() else None
info={}
def media(it):
    if it not in info:
        path=fc("media.status",{"item":it})[0]['path']
        if not path.lower().endswith(('.mp4','.mov','.mxf')): info[it]=None; return None
        w,h,s=subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=width,height,sample_aspect_ratio","-of","csv=p=0",path],capture_output=True,text=True).stdout.split('\n')[0].split(',')
        a,b=(s.split(':')+['1'])[:2] if s and s!='N/A' else ('1','1')
        info[it]=(int(w),int(h),PAR.get(s,int(a)/int(b)))
    return info[it]
fl=lambda v: float(re.findall(r'[-\d.]+',v)[0])
for sid in [8903,8904,8905]:
    fc("sequence.open",{"item":sid}); s=fc("sequence.inspect",{}); print('==',s['name'])
    for tr in s['video']:
        for c in tr['items']:
            if not c['enabled'] or c.get('item') is None: continue
            m=media(c['item'])
            if not m: continue
            w,h,par=m; dw=w*par
            mo={p:x for e in c['effects'] if e['effect']=='motion' for p,x in e['params'].items()}
            S=fl(mo['scale']['value']); px,py=[float(v) for v in re.findall(r'[xy]: ([-\d.]+)',mo['position']['value'])]
            need=100*max((1920+2*abs(px-960))/dw,(1080+2*abs(py-540))/h)
            kf=mo['scale']['keyframes'] or mo['position']['keyframes']
            if need>100.05 or S>100.05:
                flag='BARS' if S<need-0.05 else ('OVER' if S>need+0.5 else 'ok')
                print(f"  {flag:4s} {tr['name']:16s} {c['start']/T:6.2f}  {c['name'][:42]:42s} {w}x{h} par {par:.4f}  set {S:.2f}  need {need:.2f}{'  (keyframed)' if kf else ''}")
