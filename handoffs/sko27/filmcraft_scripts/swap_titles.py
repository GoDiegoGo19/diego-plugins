import json,subprocess,sys,os
FC="/Volumes/IC_23/CLAUDE_WORK/FILMCRAFT_TOOLKIT/fc.sh"
def fc(c,a):
    p=subprocess.run([FC,"exec",c,json.dumps(a)],capture_output=True,text=True)
    if p.returncode: raise SystemExit(c+" "+json.dumps(a)[:200]+" "+p.stderr[:300])
    return json.loads(p.stdout) if p.stdout.strip() else None
OUT=sys.argv[1]
b=fc("file.newBin",{"name":os.path.basename(OUT),"parent":8879}); print('bin',b)
bid=b.get('bin',b.get('id')) if isinstance(b,dict) else b
names=sorted(os.listdir(OUT)); r=fc("file.import",{"paths":[OUT+'/'+n for n in names],"bin":bid}); print('import',json.dumps(r)[:300])
pj=fc("project.inspect",{}); pj=pj.get('result',pj)
new={}
def walk(o):
    if isinstance(o,dict):
        if o.get('id')==bid or o.get('name')==os.path.basename(OUT):
            for c in o.get('children',[]): new[c['name']]=c['item']
        for v in o.values():
            if isinstance(v,(list,dict)): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
walk(pj['root']); print('new items',new)
old={8892:'SKO27_TITLE_D1_Be_Bold.png',8893:'SKO27_TITLE_D2_Be_Prepared.png',8894:'SKO27_TITLE_D3_Be_Undeniable.png',8895:'SKO27_TITLE_D3_Built_to_Win.png',8918:'SKO27_TITLE_D3_Built_to_Win_line2.png'}
for sid in [501,520,525,8903,8904,8905]:
    fc("sequence.open",{"item":sid}); s=fc("sequence.inspect",{})
    for tr in s['video']:
        for c in tr['items']:
            if c.get('item') in old:
                fc("clip.replaceFromBin",{"clips":[c['clip']],"item":new[old[c['item']]]})
                print(s['name'],tr['name'],c['clip'],old[c['item']],'->',new[old[c['item']]])
