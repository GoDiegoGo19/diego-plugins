import sys,json,os,subprocess,collections
sys.path.insert(0,sys.argv[1]); W=sys.argv[2]
from prwrite.cli import _load_project
P=_load_project(os.path.join(W,"SKO27_BY_DAY_261128_R1_v003.prproj"))
TPS=254016000000; FPS=25; FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"
def tk(x): return getattr(x,"ticks",x) or 0
def fr(t): return round(t/TPS*FPS)
seqs=P.sequences if isinstance(P.sequences,list) else list(P.sequences.values())
it0=seqs[0].video_tracks[0].items[0]; print("prwrite item fields:",[k for k in vars(it0) if not k.startswith("_")])
src={}
for s in seqs:
    L=[]
    for kind in ("video_tracks","audio_tracks"):
        for t in getattr(s,kind) or []:
            for it in t.items: L.append((kind[0],fr(tk(it.start)),fr(tk(it.end))))
    src.setdefault(s.name,[]).append(sorted(L))
live={}
for i in [int(x) for x in open(W+"/seq_ids.txt").read().split()]:
    d=json.loads(subprocess.run([FC,"exec","sequence.inspect",json.dumps({"item":i})],capture_output=True,text=True).stdout); d=d.get("result",d)
    L=[(k[0],fr(x["start"]),fr(x["end"]),x["clip"],x.get("name","")) for k in ("video","audio") for t in d[k] for x in t["items"]]
    live.setdefault(d["name"],[]).append((i,L))
exact=0; rep=[]
for n in src:
    for a,(sid,b) in zip(src[n],live.get(n,[])):
        pool=list(b); off=[]; miss=[]
        for k,s,e in a:
            m=next((x for x in pool if x[0]==k and x[1]==s and x[2]==e),None)
            if m: pool.remove(m); continue
            m=next((x for x in pool if x[0]==k and abs(x[1]-s)<=1 and abs(x[2]-e)<=1),None)
            if m: pool.remove(m); off.append((k,s,e,m[1],m[2],m[3],m[4][:40]))
            else: miss.append((k,s,e))
        if not off and not miss and not pool: exact+=1
        else: rep.append((n,sid,off,miss,[(x[0],x[1],x[2],x[4][:40]) for x in pool]))
print("sequences matching frame-exact:",exact,"of",sum(len(v) for v in src.values()))
for n,sid,off,miss,extra in rep:
    print(f"  {n} (id {sid}): 1-frame off {len(off)}, missing {len(miss)}, extra {len(extra)}")
    for o in off[:6]: print("     off", o)
    for m in miss[:4]: print("     missing", m)
    for x in extra[:4]: print("     extra", x)
json.dump(rep,open(W+"/exact_report.json","w"))
