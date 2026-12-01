import sys,json,glob,os,collections
sys.path.insert(0,sys.argv[1]); W=sys.argv[2]
from prwrite.cli import _load_project
P=_load_project(os.path.join(W,"SKO27_BY_DAY_261128_R1_v003.prproj"))
TPS=254016000000; TOL=0.05
def tk(x): return getattr(x,"ticks",x) or 0
seqs=P.sequences if isinstance(P.sequences,list) else list(P.sequences.values())
src={}
for s in seqs:
    L=[]
    for kind in ("video_tracks","audio_tracks"):
        for t in getattr(s,kind) or []:
            for it in t.items: L.append((kind[0],tk(it.start)/TPS,(tk(it.end)-tk(it.start))/TPS))
    src.setdefault(s.name,[]).append(L)
fc={}
for f in glob.glob(os.path.join(W,"fc_seq_*.json")):
    d=json.load(open(f)); L=[]
    for kind in ("video","audio"):
        for t in d.get(kind,[]):
            for i in t["items"]: L.append((kind[0],i["start"]/TPS,i["duration"]/TPS,i.get("name","")))
    fc.setdefault(d["name"],[]).append(L)
ok=0; bad=[]
for n in src:
    for a,b in zip(src[n],fc.get(n,[])):
        unmatched=[]; pool=list(b)
        for k,s,du in a:
            m=next((x for x in pool if x[0]==k and abs(x[1]-s)<=TOL and abs(x[2]-du)<=TOL),None)
            if m: pool.remove(m)
            else: unmatched.append((k,round(s,3),round(du,3)))
        if not unmatched and not pool: ok+=1
        else: bad.append((n,len(unmatched),len(pool),unmatched[:3],[(x[0],round(x[1],3),round(x[2],3),x[3][:30]) for x in pool[:3]]))
print("sequences matching within 1 frame:",ok,"of",sum(len(v) for v in src.values()))
for b in bad: print(" ",b[0],"| src-only",b[1],"| fc-only",b[2]); print("     src:",b[3]); print("     fc :",b[4])
