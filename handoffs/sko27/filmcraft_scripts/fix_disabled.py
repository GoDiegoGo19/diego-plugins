import sys,os,re,json,subprocess
LIB,W,MODE=sys.argv[1],sys.argv[2],sys.argv[3]; sys.path.insert(0,LIB)
from prwrite.cli import _load_project
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; TPS=254016000000; F=TPS/25
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True)
    if p.returncode!=0: raise SystemExit(f"{c} failed: {p.stderr[:200]}")
    d=json.loads(p.stdout) if p.stdout.strip() else None; return d.get("result",d) if isinstance(d,dict) else d
raw=open(W+"/v003_raw.xml").read()
muted=set(re.findall(r'<(?:Video|Audio)ClipTrackItem ObjectID="(\d+)"[^>]*>(?:(?!</(?:Video|Audio)ClipTrackItem>).)*?<IsMuted>true</IsMuted>',raw,re.S))
print("disabled clips in v003:",len(muted))
P=_load_project(os.path.join(W,"SKO27_BY_DAY_261128_R1_v003.prproj"))
seqs=P.sequences if isinstance(P.sequences,list) else list(P.sequences.values())
src={}
for s in seqs:
    L=[(k[0],it.start.ticks,it.end.ticks,it.in_.ticks,it.name) for k in ("video_tracks","audio_tracks") for t in getattr(s,k) for it in t.items if it.oid in muted]
    src.setdefault(s.name,[]).append(L)
V02={"DAY1_BE_BOLD_ASSEMBLY_v02":"DAY1_BE_BOLD_ASSEMBLY_v01","DAY2_BE_PREPARED_ASSEMBLY_v02":"DAY2_BE_PREPARED_ASSEMBLY_v01","DAY3_BE_UNDENIABLE_ASSEMBLY_65s_FULL_v02":"DAY3_BE_UNDENIABLE_ASSEMBLY_65s_FULL"}
ids=[int(x) for x in open(W+"/seq_ids.txt").read().split()]+[8903,8904,8905]
byname={}
for i in ids:
    s=fc("sequence.inspect",{"item":i}); byname.setdefault(s["name"],[]).append(s)
# DAY3 65s FULL: the first copy (525) is the exported one; v02 came from 525
todo=[]; unmatched=[]
for name,lst in byname.items():
    base=V02.get(name,name)
    for idx,s in enumerate(lst):
        Ls=src.get(base,[])
        if not Ls: continue
        L=Ls[0] if name in V02 else (Ls[idx] if idx<len(Ls) else [])
        live=[(k[0],x) for k in ("video","audio") for t in s[k] for x in t["items"]]
        for k,S,E,I,nm in L:
            m=[x for kk,x in live if kk==k and abs(x["start"]-S)<=F and abs(x["end"]-E)<=F and abs(x["sourceIn"]-I)<=F]
            if len(m)>=1:
                for x in m[:1]:
                    if x["enabled"]: todo.append((s["id"],s["name"],x["clip"],k,round(S/TPS,2),nm[:40]))
            else: unmatched.append((s["name"],k,round(S/TPS,2),nm[:40]))
print("to disable:",len(todo),"| unmatched:",len(unmatched))
for u in unmatched: print("  ?",u)
import collections; print(collections.Counter(t[1] for t in todo).most_common())
if MODE=="apply":
    cur=None
    for sid,sn,clip,k,st,nm in todo:
        if sid!=cur: fc("sequence.open",{"item":sid}); cur=sid
        fc("clip.enable",{"clips":[clip]})
    bad=0
    for sid in sorted({t[0] for t in todo}):
        s=fc("sequence.inspect",{"item":sid}); en={x["clip"]:x["enabled"] for k in ("video","audio") for t in s[k] for x in t["items"]}
        for t in todo:
            if t[0]==sid and en[t[2]]: bad+=1; print("still enabled",t)
    print("disabled now:",len(todo)-bad,"of",len(todo))
