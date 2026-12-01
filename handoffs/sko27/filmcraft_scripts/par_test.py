import json,subprocess
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; T=254016000000; K=1.0940/(16/15)
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True)
    if p.returncode: raise SystemExit(c+" "+p.stderr[:300])
    return json.loads(p.stdout) if p.stdout.strip() else None
def mean(fr):
    r=fc("scopes.read",{"scopes":["histogram"],"frame":fr}); r=r.get("result",r); y=r["histogram"]["y"]; return round(sum(i*c for i,c in enumerate(y))/sum(y),2)
clips={'D1':(501,[1264,1265,1279,1283]),'D2':(520,[1378,1387,1390]),'D3':(525,[1420,1429,1432,1434,1446])}
dec={}
for d,(sid,ids) in clips.items():
    fc("sequence.open",{"item":sid}); s=fc("sequence.inspect",{})
    for tr in s['video']:
        for c in tr['items']:
            if c['clip'] not in ids: continue
            f0=c['start']*25//T; f1=c['end']*25//T; frs=[f0+(f1-f0)//3, f0+2*(f1-f0)//3]
            set_=lambda u,w:[fc("effects.setParam",{"clip":c['clip'],"effect":"motion","param":"uniform_scale","value":u}),fc("effects.setParam",{"clip":c['clip'],"effect":"motion","param":"scale_width","value":w})]
            set_(True,100); m0=[mean(f) for f in frs]
            set_(False,round(100*K,3)); m1=[mean(f) for f in frs]
            keep = sum(m1)<sum(m0)
            if not keep: set_(True,100)
            dec[c['clip']]=keep
            print(d,c['clip'],c['name'][:40],'default',m0,'stretched',m1,'-> STRETCH' if keep else '-> default',flush=True)
json.dump(dec,open('par_decisions.json','w'))
