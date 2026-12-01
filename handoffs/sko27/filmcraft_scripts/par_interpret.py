# Undo per-clip width stretches; instead interpret footage the way Premiere does (16:15 -> 1.0940 D1/DV PAL, 6:5 -> 1.2121 D1/DV NTSC widescreen).
import json,subprocess
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"
PAR={'16:15':[547,500],'6:5':[40,33]}
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True)
    if p.returncode: raise SystemExit(c+" "+json.dumps(a)[:200]+" "+p.stderr[:300])
    return json.loads(p.stdout) if p.stdout.strip() else None
sar={}
def par(item):
    if item not in sar:
        path=fc("media.status",{"item":item})[0]['path']
        r=subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=sample_aspect_ratio","-of","csv=p=0",path],capture_output=True,text=True).stdout.split()
        sar[item]=r[0] if r else ''
    return sar[item]
items={}
for sid in [501,520,525,8903,8904,8905]:
    fc("sequence.open",{"item":sid}); s=fc("sequence.inspect",{}); n=0
    for tr in s['video']:
        if tr['name']=='DIFF_CHECK': continue
        for c in tr['items']:
            it=c.get('item')
            if it is None or par(it) not in PAR: continue
            items[it]=par(it)
            mo={p:x['value'] for e in c['effects'] if e['effect']=='motion' for p,x in e['params'].items()}
            if mo['uniform_scale']=='Bool(false)' or mo['scale_width']!='Float(100.0)':
                fc("effects.setParam",{"clip":c['clip'],"effect":"motion","param":"scale_width","value":100})
                fc("effects.setParam",{"clip":c['clip'],"effect":"motion","param":"uniform_scale","value":True}); n+=1
    print(s['name'],'motion restored on',n,'clips')
for k,v in PAR.items():
    its=[i for i,s in items.items() if s==k]
    if its: fc("clip.interpretFootage",{"items":its,"pixelAspect":v}); print(k,'->',v,'on',len(its),'footage items')
