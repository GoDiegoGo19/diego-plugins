import json,subprocess,sys
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True)
    if p.returncode: raise SystemExit(p.stderr[:300])
    return json.loads(p.stdout) if p.stdout.strip() else None
sid,clip=int(sys.argv[1]),int(sys.argv[2]); frs=[int(x) for x in sys.argv[3].split(',')]; t0=float(sys.argv[4])
fc("sequence.open",{"item":sid})
def cost(t,ti):
    fc("effects.setParam",{"clip":clip,"effect":"lumetri","param":"temperature","value":t})
    fc("effects.setParam",{"clip":clip,"effect":"lumetri","param":"tint","value":ti})
    s=0
    for f in frs:
        h=fc("scopes.read",{"scopes":["histogram"],"frame":f}); h=h.get("result",h)["histogram"]
        for k in 'rgb': y=h[k]; s+=sum(i*c for i,c in enumerate(y))/sum(y)
    return s/len(frs)
best=(cost(t0,0),t0,0.0); step=[20.0,10.0]
for _ in range(14):
    imp=False
    for dt,dti in [(step[0],0),(-step[0],0),(0,step[1]),(0,-step[1])]:
        t=max(-100,min(100,best[1]+dt)); ti=max(-100,min(100,best[2]+dti))
        c=cost(t,ti)
        if c<best[0]-1e-3: best=(c,t,ti); imp=True
    if not imp: step=[s/2 for s in step]
    if step[0]<1: break
cost(best[1],best[2]); print('clip',clip,'rgb sum',round(best[0],2),'temperature',best[1],'tint',best[2])
