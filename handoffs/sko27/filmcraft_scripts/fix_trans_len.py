import sys,json,subprocess
W=sys.argv[1]; FIX=sys.argv[2]=="fix"; FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; TPS=254016000000
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True)
    if p.returncode!=0: raise SystemExit(f"{c} failed: {p.stderr.strip()[:300]}")
    d=json.loads(p.stdout) if p.stdout.strip() else None
    return d.get("result",d) if isinstance(d,dict) else d
fx=json.load(open(W+"/v003_fx.json"))["transitions"]
seqs={}
for i in [int(x) for x in open(W+"/seq_ids.txt").read().split()]:
    s=fc("sequence.inspect",{"item":i}); seqs.setdefault(s["name"],[]).append(s)
ok=fixed=missing=0
for t in fx:
    hits=[]
    for s in seqs[t["seq"]]:
        fr=s["settings"]["frame_rate"]; fps=fr["num"]/fr["den"]
        trk=s[t["kind"]][t["track"]-1] if len(s[t["kind"]])>=t["track"] else {"transitions":[]}
        for x in trk.get("transitions",[]):
            a=x["start"]/TPS; b=a+x["duration"]/TPS
            edge_t = t["start"] if t["in"]=="true" else t["end"]
            if abs((a if t["in"]=="true" else b)-edge_t)<2/fps: hits.append((s,x,fps))
    if len(hits)!=1: print("?",t["seq"],t["kind"],t["track"],t["start"],"matches",len(hits)); missing+=1; continue
    s,x,fps=hits[0]; want=round((t["end"]-t["start"])*fps); have=round(x["duration"]/TPS*fps)
    a=x["start"]/TPS; wa=t["start"]
    line=f'{t["seq"][:38]:38} {t["kind"][0].upper()}{t["track"]:<2} {wa:6.2f}s  Premiere {want}f  FilmCraft {have}f  start {a:6.2f}s'
    if want==have and abs(a-wa)<0.5/fps: ok+=1; print("  ok ",line); continue
    print("  FIX",line)
    if FIX:
        fc("sequence.open",{"item":s["id"]})
        fc("sequence.setTransition",{"transition":x["id"],"frames":want,"align":"start" if t["in"]=="true" else "end"}); fixed+=1
print(f"ok {ok}  fixed {fixed}  unmatched {missing}")
