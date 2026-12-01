import sys,json,subprocess
W,G=sys.argv[1],sys.argv[2]; FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; TPS=254016000000
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True)
    if p.returncode!=0: raise SystemExit(f"{c} {a} failed: {p.stderr.strip()[:300]}")
    d=json.loads(p.stdout) if p.stdout.strip() else None
    return d.get("result",d) if isinstance(d,dict) else d
items={k:v[0] for k,v in json.load(open(W+"/r1_items.json")).items()}
# (seq id, note, cell, timeline in, out)  -- slots are the shots the reviewers saw at each note TC
PLAN0={501:[("V1-N02","D1-W15",51.24,52.24),("V1-N03","D1-W16",53.24,54.20),("V1-N03","D1-W19",57.40,57.80)],
      520:[("V2-N01","D2-T04",15.92,17.36),("V2-N02","D2-A01",22.24,24.88),("V2-N03","D2-D07",27.92,29.64),("V2-N04","D2-T03",39.08,41.80)],
      525:[("V3-N01","D3-A01",4.40,5.60),("V3-N01","D3-P04",5.60,6.80)]}
M={int(k):v for k,v in json.load(open(sys.argv[3])).items()}; PLAN={M[k]:v for k,v in PLAN0.items()}
F=TPS/25; snap=lambda s: round(s*25)*F
log=[]
for sid,rows in PLAN.items():
    fc("sequence.open",{"item":sid}); trk="new"
    for note,cell,a,b in rows:
        item,name,dur=items[cell]; t0,t1=snap(a),snap(b)
        src=snap(min(dur*0.25, max(0,dur-(b-a)-0.2)))
        fc("timeline.place",{"item":item,"track":trk,"time":int(t0),"duration":int(t1-t0),"sourceIn":int(src),"audio":False})
        s=fc("sequence.inspect",{"item":sid})
        hit=[(ti+1,t["id"],x) for ti,t in enumerate(s["video"]) for x in t["items"] if x["item"]==item and abs(x["start"]-t0)<F/2]
        ti,tid,x=hit[0]; trk=tid
        log.append((s["name"],note,cell,f"V{ti}",round(x['start']/TPS,2),round(x['end']/TPS,2),x["clip"],name))
    fc("timeline.setTrack",{"track":trk,"name":"R1_SWAPS"})
print(json.dumps(log,indent=0))
json.dump(log,open(W+"/r1_swaps_log.json","w"))
