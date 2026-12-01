import json,subprocess,sys
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True); return json.loads(p.stdout) if p.stdout.strip() else None
def mean(fr):
    r=fc("scopes.read",{"scopes":["histogram"],"frame":fr}); r=r.get("result",r); h=r["histogram"]
    return [sum(i*c for i,c in enumerate(h[k]))/sum(h[k]) for k in 'rgb']
for sid,dtr,dcl,f0,f1 in [(501,8928,8929,2,21),(501,8928,8929,1632,1647),(525,8932,8933,1521,1553)]:
    fc("sequence.open",{"item":sid}); fr=list(range(f0,f1+1))
    fc("effects.setParam",{"clip":dcl,"effect":"opacity","param":"blend","value":0}); E={f:mean(f) for f in fr}
    fc("timeline.setTrack",{"track":dtr,"enabled":False}); M={f:mean(f) for f in fr}
    fc("timeline.setTrack",{"track":dtr,"enabled":True}); fc("effects.setParam",{"clip":dcl,"effect":"opacity","param":"blend","value":19})
    err=[max(abs(a-b) for a,b in zip(M[f],E[f])) for f in fr]
    print(sid,f0,f1,'max per-channel mean error %.2f  avg %.2f'%(max(err),sum(err)/len(err)))
