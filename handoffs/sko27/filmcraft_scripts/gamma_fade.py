# Replace a dissolve-to/from-black with per-frame opacity keyframes that reproduce Premiere's gamma-space fade
# in FilmCraft's linear-light compositor: opacity_fc = alpha_premiere ** 2.2
import json,subprocess,sys
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; T=254016000000; F=T//25
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True)
    if p.returncode: raise SystemExit(c+" "+json.dumps(a)+" "+p.stderr[:300])
    return json.loads(p.stdout) if p.stdout.strip() else None
# args: sid transitionId[,transitionId..] direction(out|in) f0 nframes gamma clip[,clip..]
sid=int(sys.argv[1]); trans=[int(x) for x in sys.argv[2].split(',') if x]; dirn=sys.argv[3]; f0=int(sys.argv[4]); n=int(sys.argv[5]); g=float(sys.argv[6]); clips=[int(x) for x in sys.argv[7].split(',')]
fc("sequence.open",{"item":sid})
if trans: fc("sequence.removeTransition",{"transitions":trans})
for c in clips:
    for k in range(-1,n+1):
        p=min(1,max(0,(k+0.5)/n)); a=(1-p) if dirn=='out' else p
        if k==-1: a=1.0 if dirn=='out' else 0.0
        if k==n: a=0.0 if dirn=='out' else 1.0
        fc("effects.setParam",{"clip":c,"effect":"opacity","param":"opacity","value":round(100*a**g,3),"time":(f0+k)*F,"keyframe":True})
print('done')
