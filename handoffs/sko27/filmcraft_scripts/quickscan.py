import json,subprocess,sys
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True)
    return json.loads(p.stdout) if p.returncode==0 and p.stdout.strip() else {"error":p.stderr[:200]}
sid=int(sys.argv[1]); frames=[int(x) for x in sys.argv[2].split(',')]
fc("sequence.open",{"item":sid})
for a in sys.argv[3:]:
    fc("effects.setParam",json.loads(a))
res=[]
for fr in frames:
    r=fc("scopes.read",{"scopes":["histogram"],"frame":fr}); r=r.get("result",r)
    y=r["histogram"]["y"]; t=sum(y); res.append((fr,round(sum(i*c for i,c in enumerate(y))/t,2)))
print(res)
