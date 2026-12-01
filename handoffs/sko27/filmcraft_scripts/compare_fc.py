import sys,json,glob,os,collections
sys.path.insert(0,sys.argv[1]); W=sys.argv[2]
from prwrite.cli import _load_project
P=_load_project(os.path.join(W,"SKO27_BY_DAY_261128_R1_v003.prproj"))
TPS=254016000000
def mitems(s):
    out=[]
    for kind in ("video_tracks","audio_tracks"):
        for t in getattr(s,kind) or []:
            for it in t.items:
                st=getattr(it,"start",None); st=getattr(st,"ticks",st); en=getattr(it,"end",None); en=getattr(en,"ticks",en)
                out.append((kind[0],round((st or 0)/TPS,2),round(((en or 0)-(st or 0))/TPS,2)))
    return out
seqs=P.sequences if isinstance(P.sequences,list) else list(P.sequences.values())
src=collections.defaultdict(list)
for s in seqs: src[s.name].append(mitems(s))
fc=collections.defaultdict(list)
for f in glob.glob(os.path.join(W,"fc_seq_*.json")):
    d=json.load(open(f)); it=[]
    for kind in ("video","audio"):
        for t in d.get(kind,[]):
            for i in t["items"]: it.append((kind[0],round(i["start"]/TPS,2),round(i["duration"]/TPS,2)))
    fc[d["name"]].append((it,len(d.get("video",[])),len(d.get("audio",[]))))
names=set(src)|set(fc); exact=0; diffs=[]
for n in sorted(names):
    a=[sorted(x) for x in src.get(n,[])]; b=[sorted(x[0]) for x in fc.get(n,[])]
    if sorted(map(str,a))==sorted(map(str,b)): exact+=1
    else:
        sa=sum(len(x) for x in a); sb=sum(len(x) for x in b)
        diffs.append((n,len(a),len(b),sa,sb))
print("sequence names",len(names),"| exact match (every clip start+length)",exact,"| differ",len(diffs))
for d in diffs[:25]: print("  DIFF",d)
