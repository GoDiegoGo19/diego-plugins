import sys,os,json,subprocess
LIB,W=sys.argv[1],sys.argv[2]; sys.path.insert(0,LIB)
from prwrite.cli import _load_project
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; TPS=254016000000; F=TPS/25
MAIN=("DAY1_BE_BOLD_ASSEMBLY_v01","DAY2_BE_PREPARED_ASSEMBLY_v01","DAY3_BE_UNDENIABLE_ASSEMBLY_65s_FULL")
def tk(x): return getattr(x,"ticks",x) or 0
P=_load_project(os.path.join(W,"SKO27_BY_DAY_261128_R1_v003.prproj"))
seqs=P.sequences if isinstance(P.sequences,list) else list(P.sequences.values())
src={}
for s in seqs:
    if s.name in MAIN: src.setdefault(s.name,[]).append([(k[0],tk(it.start),tk(it.end),tk(it.in_),it.name) for k in ("video_tracks","audio_tracks") for t in getattr(s,k) for it in t.items])
live={}
for i in [int(x) for x in open(W+"/seq_ids.txt").read().split()]:
    d=json.loads(subprocess.run([FC,"exec","sequence.inspect",json.dumps({"item":i})],capture_output=True,text=True).stdout); d=d.get("result",d)
    if d["name"] in MAIN: live.setdefault(d["name"],[]).append((i,[(k[0],x["start"],x["end"],x["sourceIn"],x["clip"],x["name"]) for k in ("video","audio") for t in d[k] for x in t["items"]]))
for n in MAIN:
    for L,(sid,B) in zip(src[n],live[n]):
        pool=list(B); exact=0; diffs=[]; miss=[]
        for k,S,E,I,nm in L:
            m=next((x for x in pool if x[0]==k and (x[1],x[2],x[3])==(S,E,I)),None)
            if m: pool.remove(m); exact+=1; continue
            m=min((x for x in pool if x[0]==k),key=lambda x:abs(x[1]-S)+abs(x[2]-E),default=None)
            if m and abs(m[1]-S)+abs(m[2]-E)<3*F: pool.remove(m); diffs.append((k,nm[:34],round(S/F,3),round(E/F,3),round(I/F,3),round(m[1]/F,3),round(m[2]/F,3),round(m[3]/F,3),m[4]))
            else: miss.append((k,nm[:34],round(S/F,3),round(E/F,3)))
        print(f"{n} ({sid}): {exact}/{len(L)} tick-exact | differ {len(diffs)} | missing {len(miss)} | FilmCraft-only {len(pool)}")
        for d in diffs: print("   differ",d)
        for m in miss: print("   missing",m)
        for p in pool: print("   extra",p[0],p[5][:40],round(p[1]/F,3),round(p[2]/F,3))
