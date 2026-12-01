# Per-frame opacity calibration so FilmCraft's fade matches the client export's brightness, frame by frame.
# args: sid diffTrack diffClip clips(csv) f0 f1 [iters]
import json,subprocess,sys,math
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; T=254016000000; F=T//25
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True)
    if p.returncode: raise SystemExit(c+" "+json.dumps(a)+" "+p.stderr[:300])
    return json.loads(p.stdout) if p.stdout.strip() else None
def mean(fr):
    r=fc("scopes.read",{"scopes":["histogram"],"frame":fr}); r=r.get("result",r); y=r["histogram"]["y"]; return sum(i*c for i,c in enumerate(y))/sum(y)
sid,dtr,dcl=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); clips=[int(x) for x in sys.argv[4].split(',')]; f0,f1=int(sys.argv[5]),int(sys.argv[6]); iters=int(sys.argv[7]) if len(sys.argv)>7 else 4
fc("sequence.open",{"item":sid}); frames=list(range(f0,f1+1))
def opac_at(c,fr):
    s=fc("sequence.inspect",{})
fc("effects.setParam",{"clip":dcl,"effect":"opacity","param":"blend","value":0})
E_={f:mean(f) for f in frames}
fc("timeline.setTrack",{"track":dtr,"enabled":False})
o={f:None for f in frames}
# start from current: read current by assuming gamma keyframes; we just measure full-opacity reference by setting 100
import os
prev=f'calib_{sid}_{f0}.json'
full={}
for f in ([] if os.path.exists(prev) else frames):
    for c in clips: fc("effects.setParam",{"clip":c,"effect":"opacity","param":"opacity","value":100,"time":f*F,"keyframe":True})
if os.path.exists(prev): o={int(k):v for k,v in json.load(open(prev)).items()}
else:
  for f in frames: full[f]=mean(f)
  for f in frames:
    r=E_[f]/full[f] if full[f]>0.5 else 0
    o[f]=100*max(0,min(1,r))**2.2
G=1.0 if os.path.exists(prev) else 2.0
for it in range(iters):
    for f in frames:
        for c in clips: fc("effects.setParam",{"clip":c,"effect":"opacity","param":"opacity","value":round(o[f],3),"time":f*F,"keyframe":True})
    err=[]
    for f in frames:
        m=mean(f); e=E_[f]
        err.append(round(m-e,2))
        if m>0.3 and e>0.3: o[f]=max(0,min(100,o[f]*(e/m)**G))
        elif e<=0.3: o[f]=0
    print('iter',it,'max abs err',max(map(abs,err)),err,flush=True)
fc("timeline.setTrack",{"track":dtr,"enabled":True})
fc("effects.setParam",{"clip":dcl,"effect":"opacity","param":"blend","value":19})
json.dump({str(k):v for k,v in o.items()},open(f'calib_{sid}_{f0}.json','w'))
