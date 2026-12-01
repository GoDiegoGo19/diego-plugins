import sys,json,subprocess,re
W=sys.argv[1]; FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; TPS=254016000000
def fc(c,a):
    d=json.loads(subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True).stdout); return d.get("result",d) if isinstance(d,dict) else d
paths={}; probe={}; out=[]
for sid in (501,520,525,711):
    s=fc("sequence.inspect",{"item":sid})
    for ti,t in enumerate(s["video"]):
        for x in t["items"]:
            if x["name"].lower().endswith(".png"): continue
            it=x["item"]
            if it not in paths:
                st=fc("media.status",{"item":it}); paths[it]=st[0]["path"] if isinstance(st,list) and st else None
            p=paths[it]
            if not p: continue
            if p not in probe:
                o=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","csv=p=0",p],capture_output=True,text=True).stdout.strip().split(",")
                probe[p]=(int(o[0]),int(o[1])) if len(o)==2 and o[0].isdigit() else None
            w,h=probe[p] or (0,0)
            dur=(x["end"]-x["start"])/TPS*float(x.get("speed") or 1)
            boxes=[]
            for f in (0.2,0.5,0.8):
                t0=x["sourceIn"]/TPS+dur*f
                e=subprocess.run(["ffmpeg","-nostdin","-hide_banner","-ss",f"{t0:.3f}","-i",p,"-frames:v","3","-vf","cropdetect=limit=0.09:round=2:reset=0","-f","null","-"],capture_output=True,text=True).stderr
                m=re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)",e)
                if m: boxes.append(tuple(map(int,m[-1])))
            if not boxes: continue
            # largest active area across samples (dark content shrinks the box; bars do not grow)
            cw=max(b[0] for b in boxes); ch=max(b[1] for b in boxes)
            mot=[e for e in x["effects"] if e["effect"]=="motion"][0]["params"]
            sc=float(re.findall(r"[\d.]+",mot["scale"]["value"])[0])
            out.append(dict(seq=s["name"],sid=sid,track=ti+1,clip=x["clip"],name=x["name"],start=round(x["start"]/TPS,2),end=round(x["end"]/TPS,2),w=w,h=h,active_w=cw,active_h=ch,scale=sc,pos=mot["position"]["value"]))
    print(s["name"],sid,"done",flush=True)
json.dump(out,open(W+"/bars_scan.json","w"),indent=1)
print("clips scanned",len(out))
