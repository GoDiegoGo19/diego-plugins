# Match Premiere's PAR handling: Premiere shows 16:15 media at 1.0940 (D1/DV PAL); FilmCraft at 1.0667.
# For every enabled/disabled clip whose media is 16:15, set non-uniform scale: height=S, width=S*1.025625.
import json,subprocess,sys
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"
KS={'16:15':1.0940/(16/15),'6:5':(1.0*1.21212)/1.2}  # Premiere snaps these to D1/DV PAL (1.0940) and D1/DV NTSC widescreen (1.2121)
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True)
    if p.returncode: raise SystemExit(c+" "+p.stderr[:300])
    return json.loads(p.stdout) if p.stdout.strip() else None
apply='--apply' in sys.argv
sar={}
def par(item):
    if item not in sar:
        path=fc("media.status",{"item":item})[0]['path']
        r=subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=sample_aspect_ratio","-of","csv=p=0",path],capture_output=True,text=True).stdout.strip().split('\n')[0]
        sar[item]=r
    return sar[item]
tot=0
for sid in [501,520,525,8903,8904,8905]:
    fc("sequence.open",{"item":sid}); s=fc("sequence.inspect",{})
    n=0;skip=[]
    for tr in s['video']:
        if tr['name']=='DIFF_CHECK': continue
        for c in tr['items']:
            it=c.get('item')
            if it is None or par(it) not in KS: continue
            K=KS[par(it)]
            mo={p:x for e in c['effects'] if e['effect']=='motion' for p,x in e['params'].items()}
            if mo['scale']['keyframes'] or mo['scale_width']['keyframes']: skip.append(c['clip']); continue
            S=float(mo['scale']['value'][6:-1]); W=round(S*K,3)
            if mo['uniform_scale']['value']=='Bool(false)' and abs(float(mo['scale_width']['value'][6:-1])-W)<0.01: continue
            if apply:
                fc("effects.setParam",{"clip":c['clip'],"effect":"motion","param":"uniform_scale","value":False})
                fc("effects.setParam",{"clip":c['clip'],"effect":"motion","param":"scale","value":S})
                fc("effects.setParam",{"clip":c['clip'],"effect":"motion","param":"scale_width","value":W})
            n+=1
    tot+=n; print(s['name'],'16:15 clips set:',n,'skipped (keyframed scale):',skip)
print('total',tot,'applied' if apply else '(dry run)')
