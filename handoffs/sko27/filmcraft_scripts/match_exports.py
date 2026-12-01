import sys,json,subprocess,os
import statistics
W=sys.argv[1]; FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; TPS=254016000000
R="/Volumes/IC_23/18_SKO_27/07_REVIEW/261118_SNEAK_PEEKS"
EXP={"D1":"DAY1_BE_BOLD_SneapPeak_v01.mp4","D2":"DAY2_BE_PREPARED_SneakPeak_v01.mp4","D3":"DAY3_BE_UNDENIABLE_SneakPeak_01.mp4"}
CAND={"D1":[501,688,492,493,494,642],"D2":[520,689,691,495,496,497,645],"D3":[525,711,690,692,498,499,500,648]}
TW,TH=32,18
def frames_all(p):  # every frame as 32x18 grey
    raw=subprocess.run(["ffmpeg","-nostdin","-v","error","-i",p,"-vf",f"crop=iw*0.6:ih*0.6,scale={TW}:{TH}","-pix_fmt","gray","-f","rawvideo","-"],capture_output=True).stdout
    N=TW*TH; return [raw[i:i+N] for i in range(0,len(raw)-N+1,N)]
def one(p,t):
    raw=subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",f"{t:.3f}","-i",p,"-frames:v","1","-vf",f"crop=iw*0.6:ih*0.6,scale={TW}:{TH}","-pix_fmt","gray","-f","rawvideo","-"],capture_output=True).stdout
    return raw if len(raw)==TW*TH else None
def fc(c,a):
    d=json.loads(subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True).stdout); return d.get("result",d) if isinstance(d,dict) else d
paths={}
def path(it):
    if it not in paths: paths[it]=fc("media.status",{"item":it})[0]["path"]
    return paths[it]
res={}
for day,ef in EXP.items():
    E=frames_all(os.path.join(R,ef)); n=len(E)
    for sid in CAND[day]:
        s=fc("sequence.inspect",{"item":sid}); scores=[]; samples=[]
        t=0.5
        while t<min(n/25,s["duration"]/TPS)-0.5:
            t+=1.0
            top=None
            for tr in s["video"]:
                for x in tr["items"]:
                    if x["start"]/TPS<=t<x["end"]/TPS and not x["name"].lower().endswith(".png"): top=x
            if not top: samples.append((t,None)); continue
            st=top["sourceIn"]/TPS+(t-top["start"]/TPS)*float(top.get("speed") or 1)
            samples.append((t,one(path(top["item"]),st)))
        best=None
        for off in range(-15,16):  # frames
            errs=[]
            for t,f in samples:
                i=int(round(t*25))+off
                if f is None or not (0<=i<n): continue
                errs.append(sum(abs(a-b) for a,b in zip(E[i],f))/len(f))
            if errs:
                sc=(statistics.median(errs),sum(1 for e in errs if e<12)/len(errs),off)
                if best is None or sc[0]<best[0]: best=sc
        res[f"{day}:{sid}"]=dict(name=s["name"],median_err=round(best[0],2),frac_match=round(best[1],3),offset_frames=best[2],samples=len(samples))
        print(day,sid,s["name"][:50],res[f"{day}:{sid}"],flush=True)
json.dump(res,open(W+"/export_match.json","w"),indent=1)
