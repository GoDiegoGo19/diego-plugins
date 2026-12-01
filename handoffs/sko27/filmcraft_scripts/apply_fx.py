import sys,json,subprocess
W=sys.argv[1]; MODE=sys.argv[2]  # plan | apply
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; TPS=254016000000; FR=TPS*1001/24000
def fc(cmd,args):
    p=subprocess.run([FC,"exec",cmd,json.dumps(args)],capture_output=True,text=True)
    if p.returncode!=0 or not p.stdout.strip(): return {"error":(p.stderr or p.stdout or "no output").strip()[:300]}
    d=json.loads(p.stdout); return d.get("result",d) if isinstance(d,dict) else {"ok":d}
fx=json.load(open(W+"/v003_fx.json"))
ids=[int(x) for x in open(W+"/seq_ids.txt").read().split()]
seqs={}
for i in ids:
    s=fc("sequence.inspect",{"item":i}); seqs.setdefault(s.get("name"),[]).append(s)
def find(name,kind,track,start=None,end=None):
    hits=[]
    for s in seqs.get(name,[]):
        for ti,t in enumerate(s["video" if kind=="video" else "audio"]):
            for it in t["items"]:
                a=it["start"]/TPS; b=it["end"]/TPS
                if (start is None or abs(a-start)<1.5/23.976) and (end is None or abs(b-end)<1.5/23.976):
                    hits.append((ti+1==track, s["id"], ti+1, it))
    same=[h for h in hits if h[0]]
    return same or hits
plan=[]; problems=[]
for m in fx["motion"]:
    h=find(m["seq"],"video",m["track"],m["start"],m["end"])
    if len(h)!=1: problems.append(("motion",m["seq"],m["track"],m["start"],len(h))); 
    for _,sid,tr,it in h[:1] if len(h)==1 else []:
        p=m["params"]; acts=[("scale",float(p["Scale"][0]))]
        if "Position" in p:
            x,y=[float(v) for v in p["Position"][0].split(":")]; acts.append(("position",[x*1920,y*1080]))
        for k,v in acts: plan.append(("effects.setParam",{"clip":it["clip"],"effect":"motion","param":k,"value":v},m["seq"],tr,it["name"],sid))
for t in fx["transitions"]:
    edge="in" if t["in"]=="true" else "out"
    h=find(t["seq"],t["kind"],t["track"],start=t["start"] if edge=="in" else None,end=t["end"] if edge=="out" else None)
    if len(h)!=1: problems.append(("trans",t["seq"],t["kind"],t["track"],t["start"],len(h),[(x[1],x[2]) for x in h]))
    for _,sid,tr,it in h[:1] if len(h)==1 else []:
        S=[x for x in seqs[t["seq"]] if x["id"]==sid][0]; fr=S["settings"]["frame_rate"]; frames=round((t["end"]-t["start"])*fr["num"]/fr["den"])
        trk=S["video" if t["kind"]=="video" else "audio"][tr-1]
        if any((x.get("to")==it["clip"] and edge=="in") or (x.get("from")==it["clip"] and edge=="out") for x in trk.get("transitions",[])): continue
        cmd="sequence.applyVideoTransition" if t["kind"]=="video" else "sequence.applyAudioTransition"
        eff="cross_dissolve" if t["kind"]=="video" else "constant_power"
        plan.append((cmd,{"clip":it["clip"],"effect":eff,"frames":frames,"edge":edge},t["seq"],tr,it["name"],sid))
print("planned",len(plan),"| unmatched",len(problems))
for p in problems: print("  ?",p)
seen=set(); dedup=[]
for p in plan:
    k=(p[0],p[1]["clip"],p[1].get("param"),p[1].get("edge"))
    if k in seen: print("  dropped duplicate",p[0],p[2],p[1]); continue
    seen.add(k); dedup.append(p)
plan=dedup
json.dump(plan,open(W+"/fx_plan.json","w"),indent=1)
if MODE=="apply":
    ok=0; errs=[]
    cur=None
    for cmd,args,seq,tr,name,sid in plan:
        if sid!=cur:
            r=fc("sequence.open",{"item":sid}); cur=sid
            if isinstance(r,dict) and r.get("error"): errs.append(("open",sid,r["error"])); continue
        r=fc(cmd,args)
        if isinstance(r,dict) and r.get("error"): errs.append((cmd,args,r["error"]))
        else: ok+=1
    print("applied",ok,"errors",len(errs))
    for e in errs: print("  !",e)
