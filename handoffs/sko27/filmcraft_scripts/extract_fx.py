import sys,json,xml.etree.ElementTree as ET
W=sys.argv[1]; TPS=254016000000
root=ET.parse(W+"/v003_raw.xml").getroot()
by={}
for el in root:
    k=el.get("ObjectID") or el.get("ObjectUID")
    if k: by[k]=el
def ref(e): return by.get(e.get("ObjectRef") or e.get("ObjectURef")) if e is not None else None
def txt(e,p,d=None):
    x=e.find(p); return x.text if x is not None and x.text is not None else d
DEF={"Position":"0.5:0.5","Scale":"100","Scale Width":"100","Rotation":"0","Anchor Point":"0.5:0.5","Uniform Scale":"true","Anti-flicker Filter":"0","Crop Left":"0","Crop Top":"0","Crop Right":"0","Crop Bottom":"0"}
def pval(p):
    cv=txt(p,"CurrentValue"); kf=txt(p,"StartKeyframe")
    v=cv if cv is not None else (kf.split(",")[1] if kf else None)
    return v, p.find("Keyframes") is not None
out={"motion":[],"other_fx":[],"transitions":[]}
for seq in [e for e in root if e.tag=="Sequence"]:
    sname=txt(seq,"Name") or txt(seq,".//Name")
    for kind,tg_tag in (("video","VideoTrackGroup"),("audio","AudioTrackGroup")):
        tgs=[ref(t) for t in seq.iter() if t.tag=="Second"]
        for tg in tgs:
            if tg is None or tg.tag!=tg_tag: continue
            for ti,tr in enumerate(tg.find("TrackGroup/Tracks")):
                trk=ref(tr)
                if trk is None: continue
                ti_items=trk.find("ClipTrack/ClipItems/TrackItems")
                trans=trk.find("ClipTrack/TransitionItems/TrackItems")
                for grp in (ti_items,trans):
                    if grp is None: continue
                    for r in grp:
                        it=ref(r)
                        if it is None: continue
                        st=int(txt(it,".//TrackItem/Start","0")); en=int(txt(it,".//TrackItem/End","0"))
                        if "Transition" in it.tag:
                            out["transitions"].append({"seq":sname,"kind":kind,"track":ti+1,"start":st/TPS,"end":en/TPS,"name":txt(it,".//DisplayName"),"match":txt(it,".//MatchName"),"in":txt(it,".//HasIncomingClip"),"outgoing":txt(it,".//HasOutgoingClip"),"align":txt(it,".//Alignment")})
                            continue
                        ch=ref(it.find("ClipTrackItem/ComponentOwner/Components"))
                        if ch is None: continue
                        for c in ch.iter():
                            comp=ref(c) if c.get("ObjectRef") else None
                            if comp is None or "FilterComponent" not in comp.tag: continue
                            mn=txt(comp,"MatchName"); dn=txt(comp,"Component/DisplayName")
                            if mn in ("AE.ADBE Motion",):
                                ch_p={}
                                for p in comp.find("Component/Params") or []:
                                    pe=ref(p); 
                                    if pe is None: continue
                                    n=txt(pe,"Name"); v,kf=pval(pe)
                                    if n in DEF and (kf or (v is not None and str(v).rstrip(".")!=DEF[n] and not (n.startswith(("Position","Anchor")) and v in ("0.5:0.5",)))): ch_p[n]=(v,kf)
                                if ch_p: out["motion"].append({"seq":sname,"kind":kind,"track":ti+1,"start":st/TPS,"end":en/TPS,"params":ch_p})
                            elif mn not in ("AE.ADBE Opacity","AE.ADBE Time Remapping") and kind=="video":
                                out["other_fx"].append({"seq":sname,"track":ti+1,"start":round(st/TPS,2),"fx":dn or mn})
json.dump(out,open(W+"/v003_fx.json","w"),indent=1)
print("motion items",len(out["motion"]),"| transitions",len(out["transitions"]),"| other video fx",len(out["other_fx"]))
import collections
print("motion params:",collections.Counter(k for m in out["motion"] for k in m["params"]).most_common())
print("scale values:",collections.Counter(m["params"].get("Scale",("-",))[0] for m in out["motion"]).most_common(8))
print("transitions:",collections.Counter((t["kind"],t["name"]) for t in out["transitions"]).most_common())
print("other fx:",collections.Counter(f["fx"] for f in out["other_fx"]).most_common(8))
