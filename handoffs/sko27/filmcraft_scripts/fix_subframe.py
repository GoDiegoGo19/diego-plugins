import sys,os,json,subprocess,time
LIB,W=sys.argv[1],sys.argv[2]; ONLY=[int(x) for x in sys.argv[3].split(",")] if len(sys.argv)>3 and sys.argv[3]!="all" else None
sys.path.insert(0,LIB)
from prwrite.cli import _load_project
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; TPS=254016000000; F=TPS/25
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True)
    if p.returncode!=0: return {"error":p.stderr.strip()[:200]}
    d=json.loads(p.stdout) if p.stdout.strip() else {}
    return d.get("result",d) if isinstance(d,dict) else d
def tk(x): return getattr(x,"ticks",x) or 0
P=_load_project(os.path.join(W,"SKO27_BY_DAY_261128_R1_v003.prproj"))
seqs=P.sequences if isinstance(P.sequences,list) else list(P.sequences.values())
src={}
for s in seqs:
    L=[(k[0],tk(it.start),tk(it.end),tk(it.in_)) for k in ("video_tracks","audio_tracks") for t in getattr(s,k) for it in t.items]
    src.setdefault(s.name,[]).append(L)
ids=[int(x) for x in open(W+"/seq_ids.txt").read().split()]
names={}
for i in ids: names[i]=fc("sequence.inspect",{"item":i})["name"]
order={}
for i in ids: order.setdefault(names[i],[]).append(i)
log=open(W+"/fix_subframe_log.txt","a"); tot=bad=0
def find(d,cid):
    for k in ("video","audio"):
        for t in d[k]:
            for x in t["items"]:
                if x["clip"]==cid: return t["id"],x
    return None,None
for n,sids in order.items():
    for L,sid in zip(src.get(n,[]),sids):
        if ONLY and sid not in ONLY: continue
        d=fc("sequence.inspect",{"item":sid}); fr=d["settings"]["frame_rate"]
        if fr["num"]/fr["den"]!=25: continue
        live=[(k[0],x) for k in ("video","audio") for t in d[k] for x in t["items"]]
        pool=list(live); jobs=[]
        for k,S,E,I in L:
            m=next((x for x in pool if x[0]==k and x[1]["start"]==S and x[1]["end"]==E),None)
            if m: pool.remove(m); continue
            m=next((x for x in pool if x[0]==k and abs(x[1]["start"]-S)<=F and abs(x[1]["end"]-E)<=F),None)
            if m: pool.remove(m); jobs.append((S,E,I,m[1]["clip"]))
        if not jobs: continue
        fc("sequence.open",{"item":sid})
        for S,E,I,cid in sorted(jobs,reverse=True):
            d=fc("sequence.inspect",{"item":sid}); tid,x=find(d,cid)
            if x is None: bad+=1; continue
            if x["end"]-x["start"]!=E-S:
                fc("timeline.trim",{"clip":cid,"edge":"out","mode":"regular","delta":(x["start"]+E-S)-x["end"]})
            if x["start"]!=S:
                fc("timeline.move",{"moves":[{"clip":cid,"track":tid,"time":S}],"insert":False,"linked":False})
            d=fc("sequence.inspect",{"item":sid}); tid,x=find(d,cid)
            if x["sourceIn"]!=I:
                fc("timeline.slip",{"clip":cid,"delta":I-x["sourceIn"]})
                d=fc("sequence.inspect",{"item":sid}); tid,x=find(d,cid)
            good=(x["start"],x["end"])==(S,E)
            tot+=1; bad+=0 if good else 1
            log.write(f'{n}\t{sid}\t{cid}\t{x["name"][:40]}\t{S/F:.3f}-{E/F:.3f}\tsrcIn want {I/F:.3f} got {x["sourceIn"]/F:.3f}\t{"OK" if good else "MISS"}\n')
        print(f"{n} ({sid}): {len(jobs)} clips", flush=True)
print("done",tot,"not exact",bad)
