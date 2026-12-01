import json,subprocess
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"; T=254016000000
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True); return json.loads(p.stdout)
rows=[json.loads(l) for l in open('diff_scan2.jsonl')]
sids={'D1':501,'D2':520,'D3':525}
out={}
for d,sid in sids.items():
    fc("sequence.open",{"item":sid}); s=fc("sequence.inspect",{})
    json.dump(s,open(f'{d}_inspect_now.json','w'))
    bad=[r['frame'] for r in rows if r['day']==d and r.get('mean',0)>5]
    runs=[]
    for f in bad:
        if runs and f-runs[-1][1]<=2: runs[-1][1]=f
        else: runs.append([f,f])
    for a,b in runs:
        m=(a+b)//2; t=m*T//25
        stack=[]
        for i,tr in enumerate(s['video']):
            if tr['name']=='DIFF_CHECK' or not tr.get('enabled',True): continue
            for c in tr['items']:
                if c.get('enabled') and c['start']<=t<c['end']:
                    mo={p:x['value'] for e in c['effects'] if e['effect']=='motion' for p,x in e['params'].items() if p in('scale','scale_width','uniform_scale','position')}
                    op={p:x['value'] for e in c['effects'] if e['effect']=='opacity' for p,x in e['params'].items()}
                    kf=sum(x['keyframes'] for e in c['effects'] for x in e['params'].values())
                    stack.append(dict(track=tr['name'],clip=c['clip'],item=c.get('item'),name=c['name'][:50],start=round(c['start']/T,2),end=round(c['end']/T,2),sin=round(c['sourceIn']/T,3),speed=c['speed'],kf=kf,motion=mo,opacity=op.get('opacity')))
        trans=[ (tr['name'],x) for tr in s['video'] for x in tr.get('transitions',[]) if isinstance(x,dict) and x.get('start',-1)<=t<=x.get('end',-1)]
        print(d,f'{a/25:.2f}-{(b+1)/25:.2f}')
        for st in stack: print('    ',st)
        if trans: print('     TRANS',trans)
