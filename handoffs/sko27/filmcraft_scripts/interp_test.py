import json,subprocess,sys
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True)
    if p.returncode: return {"error":p.stderr[:200]}
    return json.loads(p.stdout) if p.stdout.strip() else {}
def mean(fr):
    r=fc("scopes.read",{"scopes":["histogram"],"frame":fr}); r=r.get("result",r); y=r["histogram"]["y"]; return round(sum(i*c for i,c in enumerate(y))/sum(y),2)
sid=int(sys.argv[1]); clip=int(sys.argv[2]); frs=[int(x) for x in sys.argv[3].split(',')]
fc("sequence.open",{"item":sid})
res={}
for m in ["frameSampling","frameBlending","opticalFlow"]:
    r=fc("clip.timeInterpolation."+m,{"clips":[clip]})
    if "error" in r: print(m,r); continue
    res[m]=[mean(f) for f in frs]; print(m,res[m],round(sum(res[m])/len(frs),2),flush=True)
best=min(res,key=lambda k:sum(res[k])); fc("clip.timeInterpolation."+best,{"clips":[clip]}); print('KEEP',best)
