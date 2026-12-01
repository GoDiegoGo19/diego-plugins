import sys,json,subprocess,glob,os
W,G=sys.argv[1],sys.argv[2]; FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; TPS=254016000000
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True)
    if p.returncode!=0: raise SystemExit(f"{c} failed: {p.stderr.strip()[:300]}")
    d=json.loads(p.stdout) if p.stdout.strip() else None
    return d.get("result",d) if isinstance(d,dict) else d
paths=sorted(glob.glob(G+"/*.png"))
ids=dict(zip([os.path.basename(p)[:-4] for p in paths],[8892,8893,8894,8895])); print(ids)
plan=json.load(open(W+"/fx_plan.json"))
d3=[p[5] for p in plan if p[2].startswith("DAY3_BE_UNDENIABLE_ASSEMBLY_65s_FULL")][0]
seqids={}
for i in [int(x) for x in open(W+"/seq_ids.txt").read().split()]:
    s=fc("sequence.inspect",{"item":i}); seqids.setdefault(s["name"],[]).append(i)
jobs=[("DAY1_BE_BOLD_ASSEMBLY_v01",seqids["DAY1_BE_BOLD_ASSEMBLY_v01"][0],"SKO27_TITLE_D1_Be_Bold",11,59.24,65.88,12),
      ("DAY2_BE_PREPARED_ASSEMBLY_v01",seqids["DAY2_BE_PREPARED_ASSEMBLY_v01"][0],"SKO27_TITLE_D2_Be_Prepared",5,54.32,59.72,0),
      ("DAY3_BE_UNDENIABLE_ASSEMBLY_65s_FULL",d3,"SKO27_TITLE_D3_Be_Undeniable",5,55.92,62.12,30)]
for name,sid,item,trk,a,b,dis in jobs:
    fc("sequence.open",{"item":sid}); s=fc("sequence.inspect",{"item":sid})
    vt=s["video"]; t0,t1=round(a*TPS),round(b*TPS)
    free=lambda t: all(it["end"]<=t0 or it["start"]>=t1 for it in t["items"])
    track=f"V{trk}" if len(vt)>=trk and free(vt[trk-1]) else next((f"V{i+1}" for i in range(trk-1,len(vt)) if free(vt[i])),"new")
    fc("timeline.place",{"item":ids[item],"track":track,"time":t0,"duration":t1-t0,"audio":False})
    s=fc("sequence.inspect",{"item":sid})
    clip=[(ti+1,it) for ti,t in enumerate(s["video"]) for it in t["items"] if it["item"]==ids[item]][0]
    if dis: fc("sequence.applyVideoTransition",{"clip":clip[1]["clip"],"effect":"cross_dissolve","frames":dis,"edge":"out"})
    print(f"{name}: {item} on V{clip[0]} {clip[1]['start']/TPS:.2f}-{clip[1]['end']/TPS:.2f}s", f"+{dis}f dissolve out" if dis else "")
