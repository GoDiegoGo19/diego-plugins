# Solve, per window, export_audio ≈ Σ g_track · stem_track  (stems rebuilt from FilmCraft's audio clips at unity gain)
import numpy as np,json,subprocess,sys
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; T=254016000000; SR=16000
EXP={501:("/Volumes/IC_23/18_SKO_27/07_REVIEW/261118_SNEAK_PEEKS/DAY1_BE_BOLD_SneapPeak_v01.mp4",0.0),
     520:("/Volumes/IC_23/18_SKO_27/07_REVIEW/261118_SNEAK_PEEKS/DAY2_BE_PREPARED_SneakPeak_v01.mp4",0.64),
     525:("/Volumes/IC_23/18_SKO_27/07_REVIEW/261118_SNEAK_PEEKS/DAY3_BE_UNDENIABLE_SneakPeak_01.mp4",0.0)}
def fc(c,a): return json.loads(subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True).stdout)
def dec(path,ss=0,t=None):
    cmd=["ffmpeg","-nostdin","-v","error","-ss",str(ss),"-i",path]+(["-t",str(t)] if t else [])+["-ac","1","-ar",str(SR),"-f","f32le","-"]
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32)
sid=int(sys.argv[1]); W=float(sys.argv[2]) if len(sys.argv)>2 else 2.0
ep,off=EXP[sid]; fc("sequence.open",{"item":sid}); s=fc("sequence.inspect",{})
dur=s['duration']/T; N=int(dur*SR)+SR
LAG=float(sys.argv[3]) if len(sys.argv)>3 else 0.0213
ex=np.zeros(N,np.float32); e=dec(ep); i0=int((off-LAG)*SR); e=e[max(0,-i0):]; i0=max(0,i0); ex[i0:i0+len(e)]=e[:N-i0]
stems={}; paths={}
for tr in s['audio']:
    for c in tr['items']:
        if not c['enabled'] or tr.get('muted'): continue
        it=c['item']
        if it not in paths: paths[it]=fc("media.status",{"item":it})[0]['path']
        st,en,si,sp=c['start']/T,c['end']/T,c['sourceIn']/T,c['speed']
        x=dec(paths[it],si,(en-st)*sp)
        a=int(st*SR); n=min(len(x),N-a)
        stems.setdefault(tr['name'],np.zeros(N,np.float32))[a:a+n]+=x[:n]
names=sorted(stems); print('tracks',names)
db=lambda g: 20*np.log10(abs(g)) if abs(g)>1e-6 else -99
w=int(W*SR); rows=[]
for k in range(0,int(dur*SR)-w,w):
    A=np.stack([stems[n][k:k+w] for n in names],1); y=ex[k:k+w]
    act=[j for j in range(len(names)) if np.sqrt((A[:,j]**2).mean())>1e-3]
    if not act: continue
    g,res,*_=np.linalg.lstsq(A[:,act],y,rcond=None)
    fit=A[:,act]@g; r=np.sqrt(((y-fit)**2).mean())/max(1e-9,np.sqrt((y**2).mean()))
    rows.append((k/SR,{names[j]:round(db(gg),1) for j,gg in zip(act,g)},round(float(r),3)))
for t,gs,r in rows: print(f"{t:6.1f}s  {gs}  resid {r}")
