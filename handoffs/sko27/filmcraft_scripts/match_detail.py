import sys,json,subprocess,os,statistics
W=sys.argv[1]; FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; TPS=254016000000
R="/Volumes/IC_23/18_SKO_27/07_REVIEW/261118_SNEAK_PEEKS"; TW,TH=32,18; N=TW*TH
JOBS=[("DAY1_BE_BOLD_SneapPeak_v01.mp4",501),("DAY2_BE_PREPARED_SneakPeak_v01.mp4",520),("DAY3_BE_UNDENIABLE_SneakPeak_01.mp4",525)]
VF=f"crop=iw*0.5:ih*0.5,scale={TW}:{TH}"
def norm(b):
    v=list(b); m=sum(v)/len(v); sd=(sum((x-m)**2 for x in v)/len(v))**.5 or 1; return [(x-m)/sd for x in v]
def allf(p):
    raw=subprocess.run(["ffmpeg","-nostdin","-v","error","-i",p,"-vf",VF,"-pix_fmt","gray","-f","rawvideo","-"],capture_output=True).stdout
    return [norm(raw[i:i+N]) for i in range(0,len(raw)-N+1,N)]
def one(p,t):
    raw=subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",f"{t:.3f}","-i",p,"-frames:v","1","-vf",VF,"-pix_fmt","gray","-f","rawvideo","-"],capture_output=True).stdout
    return norm(raw) if len(raw)==N else None
def fc(c,a):
    d=json.loads(subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True).stdout); return d.get("result",d) if isinstance(d,dict) else d
paths={}
def path(it):
    if it not in paths: paths[it]=fc("media.status",{"item":it})[0]["path"]
    return paths[it]
out={}
for ef,sid in JOBS:
    E=allf(os.path.join(R,ef)); n=len(E); s=fc("sequence.inspect",{"item":sid}); smp=[]
    t=0.3
    while t<min(n/25,s["duration"]/TPS)-0.3:
        top=None
        for tr in s["video"]:
            for x in tr["items"]:
                if x["start"]/TPS<=t<x["end"]/TPS and x["enabled"] and not x["name"].lower().endswith(".png"): top=x
        f=None
        if top: f=one(path(top["item"]),top["sourceIn"]/TPS+(t-top["start"]/TPS)*float(top.get("speed") or 1))
        smp.append((round(t,2),f,top["name"][:50] if top else "-")); t+=0.5
    def err(a,b): return sum(abs(x-y) for x,y in zip(a,b))/N
    best=None
    for off in range(-50,51):
        e=[err(E[int(round(t*25))+off],f) for t,f,_ in smp if f and 0<=int(round(t*25))+off<n]
        m=statistics.median(e)
        if best is None or m<best[0]: best=(m,off)
    off=best[1]; rows=[]
    for t,f,nm in smp:
        i=int(round(t*25))+off
        if f and 0<=i<n:
            e=err(E[i],f); local=min(err(E[j],f) for j in range(max(0,i-12),min(n,i+13)))
            rows.append((t,round(e,2),round(local,2),nm))
    good=sum(1 for r in rows if r[1]<0.35); near=sum(1 for r in rows if r[1]>=0.35 and r[2]<0.35)
    print(f"== {s['name']} vs {ef}: offset {off} frames | exact {good}/{len(rows)} | same shot within ±12f {near} | different {len(rows)-good-near}")
    cur=None
    for t,e,l,nm in rows:
        if e>=0.35:
            tag="near" if l<0.35 else "DIFF"
            print(f"   {t:6.2f}s {tag} err {e} local {l}  {nm}")
    out[sid]=dict(offset=off,rows=rows)
json.dump(out,open(W+"/match_detail.json","w"))
