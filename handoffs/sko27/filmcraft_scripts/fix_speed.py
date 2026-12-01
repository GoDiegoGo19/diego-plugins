# Premiere played these at 100% (only 3 real speed changes in v003). Set true speed, keep start/end/sourceIn.
import json,subprocess,sys
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; T=254016000000
REAL={'168969':251,'6010455':150,'6526960':80}
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True)
    if p.returncode: raise SystemExit(c+" "+json.dumps(a)+" "+p.stderr[:300])
    return json.loads(p.stdout) if p.stdout.strip() else None
apply='--apply' in sys.argv
def snap():
    s=fc("sequence.inspect",{}); return {(k,c['clip']):(c['start'],c['end'],c['sourceIn'],c['speed']) for k in('video','audio') for tr in s[k] for c in tr['items']},s
for sid in [501,520,525,8903,8904,8905]:
    fc("sequence.open",{"item":sid}); before,s=snap(); todo=[]
    for tr in s['video']:
        if tr['name']=='DIFF_CHECK': continue
        for c in tr['items']:
            want=next((v for k,v in REAL.items() if c['name'].startswith(k)),100)
            if abs(c['speed']*100-want)>0.01: todo.append((c['clip'],c['name'][:34],round(c['speed'],4),want))
    print(s['name'],len(todo),'clips'); 
    if not apply: 
        for t in todo: print('   ',t)
        continue
    for clip,nm,sp,want in todo:
        st,en,si,_=before[('video',clip)]
        fc("clip.speedDuration",{"clips":[clip],"speed":want,"ripple":False})
        now,_=snap(); n=now[('video',clip)]
        if n[1]!=en: fc("timeline.trim",{"clip":clip,"edge":"out","mode":"regular","delta":en-n[1]})
    after,_=snap()
    bad=[(k,before[k],after.get(k)) for k in before if k[0]=='video' and (before[k][0],before[k][1],before[k][2])!=(after.get(k) or (0,0,0))[:3]]
    moved_audio=[(k,before[k],after.get(k)) for k in before if k[0]=='audio' and before[k]!=after.get(k)]
    print('   changed timing:',len(bad),bad[:3],' audio changed:',len(moved_audio),moved_audio[:3])
