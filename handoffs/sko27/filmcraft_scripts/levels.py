import xml.etree.ElementTree as ET,math,sys
r=ET.parse(sys.argv[1]).getroot(); T=254016000000
byid={el.get('ObjectID') or el.get('ObjectUID'):el for el in r.iter() if el.get('ObjectID') or el.get('ObjectUID')}
def refs(el):
    for c in el.iter():
        for a in ('ObjectRef','ObjectURef'):
            if c.get(a) in byid: yield byid[c.get(a)]
def db(v):
    try: return round(20*math.log10(float(v)/0.177827941),2)
    except: return v
def chain(cid):
    out=[]
    ch=byid.get(cid)
    if ch is None: return out
    for c in refs(ch):
        for p in c.iter('Param'):
            pe=byid.get(p.get('ObjectRef'))
            if pe is None or pe.findtext('Name') not in('Level','Volume'): continue
            cv=pe.findtext('CurrentValue'); kf=pe.findtext('Keyframes')
            if cv or kf: out.append((pe.findtext('Name'),db(cv) if cv else None,'KF' if kf else ''))
    return out
want=sys.argv[2:] or ['DAY1_BE_BOLD_ASSEMBLY_v01','DAY2_BE_PREPARED_ASSEMBLY_v01','DAY3_BE_UNDENIABLE_ASSEMBLY_65s_FULL']
seen=set()
for s in r.iter('Sequence'):
    nm=s.findtext('Name')
    if nm not in want or nm in seen: continue
    seen.add(nm); tg=next(e for e in refs(s) if e.tag=='AudioTrackGroup'); print('==',nm)
    tracks=[byid[t.get('ObjectURef')] for t in tg.find('.//Tracks')]+[byid[tg.find('MasterTrack').get('ObjectRef')]]
    for i,t in enumerate(tracks):
        at=t.find('.//AudioTrack'); tl=chain(at.find('.//Components').get('ObjectRef')) if at is not None else []
        items=[]
        ti=t.find('.//TrackItems')
        for x in (ti if ti is not None else []):
            it=byid.get(x.get('ObjectRef'))
            if it is None or it.tag!='AudioClipTrackItem': continue
            nmx=byid[it.find('.//SubClip').get('ObjectRef')].findtext('Name') or ''
            lv=chain(it.find('.//Components').get('ObjectRef'))
            items.append((round(int(it.findtext('.//Start') or 0)/T,2),nmx[:22],lv))
        if items or tl:
            lab='MASTER' if i==len(tracks)-1 else 'A%d'%(i+1)
            levels=sorted(set(str(l) for _,_,l in items))
            print('  ',lab,'fader',tl,'| clips',len(items),'| clip levels',levels[:4],'|',items[0][1] if items else '')
