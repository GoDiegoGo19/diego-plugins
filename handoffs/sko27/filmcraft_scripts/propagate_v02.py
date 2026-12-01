import json,subprocess
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; F=10160640000
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True)
    if p.returncode: raise SystemExit(c+" "+json.dumps(a)[:200]+" "+p.stderr[:300])
    return json.loads(p.stdout) if p.stdout.strip() else None
def kf(clip,o):
    for f,v in sorted(o.items()): fc("effects.setParam",{"clip":clip,"effect":"opacity","param":"opacity","value":round(v,3),"time":int(f)*F,"keyframe":True})
fin={int(k):v for k,v in json.load(open('calib_501_2.json')).items()}; fin[3]=1.53; fin[21]=100.0
fout1={int(k):v for k,v in json.load(open('calib_501_1632.json')).items()}
fout3={int(k):v for k,v in json.load(open('calib_525_1521.json')).items()}
# v01: settle fade-in tail
fc("sequence.open",{"item":501}); kf(1253,{21:100.0})
# D1 v02
fc("sequence.open",{"item":8903}); fc("sequence.removeTransition",{"transitions":[8884,8885,8897]})
kf(1253,fin); kf(1291,fout1); kf(8896,fout1)
fc("effects.apply",{"clips":[1309],"effect":"lumetri"}); fc("effects.apply",{"clips":[1291],"effect":"lumetri"})
for c,t,ti in [(1309,-86.25,-11.25),(1291,64.5,13.75)]:
    fc("effects.setParam",{"clip":c,"effect":"lumetri","param":"temperature","value":t}); fc("effects.setParam",{"clip":c,"effect":"lumetri","param":"tint","value":ti})
# D3 v02
fc("sequence.open",{"item":8905}); fc("sequence.removeTransition",{"transitions":[8891,8900,8921]})
for c in (1441,8899,8920): kf(c,fout3)
print('ok')
