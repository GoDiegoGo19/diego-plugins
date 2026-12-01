import sys,json,subprocess,math
W=sys.argv[1]; FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"
def fc(c,a):
    d=json.loads(subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True).stdout); return d.get("result",d) if isinstance(d,dict) else d
dims={}; plan=[]
for sid in [int(x) for x in sys.argv[2].split(",")]:
    s=fc("sequence.inspect",{"item":sid})
    for ti,t in enumerate(s["video"]):
        for x in t["items"]:
            if x["name"].lower().endswith(".png"): continue
            it=x["item"]
            if it not in dims:
                p=fc("media.status",{"item":it})[0]["path"]
                o=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height:stream_side_data=rotation","-of","json",p],capture_output=True,text=True).stdout
                st=json.loads(o)["streams"][0]; w,h=st["width"],st["height"]
                rot=any(abs(int(sd.get("rotation",0)))==90 for sd in st.get("side_data_list",[]))
                dims[it]=(h,w) if rot else (w,h)
            w,h=dims[it]
            mot=[e for e in x["effects"] if e["effect"]=="motion"][0]["params"]
            sc=float(mot["scale"]["value"].split("(")[1].rstrip(")"))
            need=max(1920/w,1080/h)*100
            if sc+0.005<need:
                plan.append(dict(sid=sid,seq=s["name"],track=ti+1,clip=x["clip"],start=round(x["start"]/254016000000,2),w=w,h=h,scale=sc,new=math.ceil(need*100)/100,name=x["name"]))
json.dump(plan,open(W+"/bars_plan.json","w"),indent=1)
import collections
print("unique media",len(dims),"sizes",collections.Counter(dims.values()).most_common(12))
for p in plan: print(f'{p["sid"]} V{p["track"]} {p["start"]:6.2f} {p["w"]}x{p["h"]} {p["scale"]} -> {p["new"]}  {p["name"][:55]}')
print("to punch in:",len(plan))
