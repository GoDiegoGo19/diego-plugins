import numpy as np,subprocess,json,sys,os
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; SR=48000; LAG=0.0213; T=254016000000
EXP={501:("DAY1_BE_BOLD_SneapPeak_v01.mp4",0.0),520:("DAY2_BE_PREPARED_SneakPeak_v01.mp4",0.64),525:("DAY3_BE_UNDENIABLE_SneakPeak_01.mp4",0.0)}
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True)
    if p.returncode: raise SystemExit(c+p.stderr[:300])
    return json.loads(p.stdout) if p.stdout.strip() else None
def full(p): return np.frombuffer(subprocess.run(["ffmpeg","-nostdin","-v","error","-i",p,"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2)
sid=int(sys.argv[1]); tag=sys.argv[2]; W=os.getcwd()+'/audio_null'
fc("sequence.open",{"item":sid}); s=fc("sequence.inspect",{})
tracks=[(tr['id'],tr['name'],tr['muted']) for tr in s['audio'] if any(c['enabled'] for c in tr['items'])]
stems={}
for tid,tn,_ in tracks:
    for oid,_,_ in tracks: fc("timeline.setTrack",{"track":oid,"muted":oid!=tid})
    p=f"{W}/{tag}_{sid}_{tn.replace(' ','')}.wav"; fc("file.exportMedia",{"path":p,"format":"wav","sequence":sid,"range":"entire","wait":True}); stems[tn]=full(p)
for tid,_,m in tracks: fc("timeline.setTrack",{"track":tid,"muted":m})
ep,off=EXP[sid]; ex=full("/Volumes/IC_23/18_SKO_27/07_REVIEW/261118_SNEAK_PEEKS/"+ep)
names=list(stems); s0=int(round((off-LAG)*SR)); n=len(ex)
def seg(x,sh):
    a=s0+sh; y=x[max(0,a):a+n]; 
    if a<0: y=np.vstack([np.zeros((-a,2),np.float32),y])
    return np.vstack([y,np.zeros((n-len(y),2),np.float32)])[:n]
for ch in (0,1):
    best=None
    for sh in range(-4,5):
        A=np.stack([seg(stems[k],sh)[:,ch] for k in names]+[seg(stems[k],sh)[:,1-ch] for k in names],1)
        g,*_=np.linalg.lstsq(A,ex[:,ch],rcond=None); r=ex[:,ch]-A@g
        nd=10*np.log10((r**2).mean()/(ex[:,ch]**2).mean())
        if best is None or nd<best[0]: best=(nd,sh,g)
    nd,sh,g=best
    print(f"export ch{ch}: best shift {sh} samples, null after fit {nd:.1f} dB")
    for i,k in enumerate(names): print(f"    {k} same-ch gain {20*np.log10(abs(g[i])+1e-9):+.2f} dB   cross-ch {20*np.log10(abs(g[i+len(names)])+1e-9):+.2f} dB")
