import json,subprocess,sys,time
W=sys.argv[1]; FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; TPS=254016000000; F=TPS//25
S="/private/tmp/claude-501/-Volumes-IC-23-NENN-01-PROJECT-FILM-CRAFT/01e224c8-f817-4728-abd2-097d3b32f70a/scratchpad/"
dc=json.load(open(S+"diffcheck_rescan.json"))
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True)
    if p.returncode!=0: return {"error":p.stderr[:200]}
    d=json.loads(p.stdout) if p.stdout.strip() else None; return d.get("result",d) if isinstance(d,dict) else {}
out=open(W+"/diff_scan2.jsonl","a"); t0=time.time()
for d,v in dc.items():
    fc("sequence.open",{"item":v["sid"]})
    f0=v["start"]//F; f1=v["end"]//F
    for fr in range(f0,f1):
        r=fc("scopes.read",{"scopes":["histogram"],"frame":fr})
        if "error" in r: out.write(json.dumps(dict(day=d,frame=fr,error=r["error"]))+"\n"); continue
        y=r["histogram"]["y"]; tot=sum(y)
        mean=sum(i*c for i,c in enumerate(y))/tot
        lit=sum(y[24:])/tot          # pixels brighter than ~10% grey
        out.write(json.dumps(dict(day=d,frame=fr,mean=round(mean,2),lit=round(lit,4)))+"\n"); out.flush()
    print(d,"done",round(time.time()-t0),"s",flush=True)
