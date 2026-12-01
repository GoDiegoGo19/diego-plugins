import xml.etree.ElementTree as ET,json
r=ET.parse('v003_raw.xml').getroot()
byid={el.get('ObjectID') or el.get('ObjectUID'):el for el in r.iter() if el.get('ObjectID') or el.get('ObjectUID')}
T=254016000000
def refs(el):
    for c in el.iter():
        for a in ('ObjectRef','ObjectURef'):
            if c.get(a) in byid: yield byid[c.get(a)]
out={}
for s in r.iter('Sequence'):
    nm=s.findtext('Name')
    if nm not in('DAY1_BE_BOLD_ASSEMBLY_v01','DAY2_BE_PREPARED_ASSEMBLY_v01','DAY3_BE_UNDENIABLE_ASSEMBLY_65s_FULL'): continue
    tg=next(e for e in refs(s) if e.tag=='AudioTrackGroup')
    rows=[]
    for ti,t in enumerate([e for e in refs(tg) if e.tag=='AudioClipTrack']):
        muted=t.findtext('.//IsMuted'); tvol=None
        for k,itref in enumerate(t.find('.//TrackItems') or []):
            it=byid.get(itref.get('ObjectRef'))
            if it is None or it.tag!='AudioClipTrackItem': continue
            st=int(it.findtext('.//Start') or 0); en=int(it.findtext('.//End'))
            chain=byid[it.find('.//Components').get('ObjectRef')]
            comps=[]
            for c in refs(chain):
                if not c.tag.endswith('Component'): continue
                dn=c.findtext('.//DisplayName') or c.findtext('.//MatchName')
                params={}
                for p in c.iter('Param'):
                    pe=byid.get(p.get('ObjectRef'))
                    if pe is None: continue
                    pn=pe.findtext('Name') or ''
                    kf=pe.findtext('Keyframes'); sv=pe.findtext('StartKeyframe'); cv=pe.findtext('CurrentValue')
                    params[pn]={'cur':cv,'start':(sv or '')[:60],'kf':(kf[:300] if kf else None)}
                comps.append((dn,params))
            sub=byid[it.find('.//SubClip').get('ObjectRef')]; clip=byid[sub.find('.//Clip').get('ObjectRef')] if sub.find('.//Clip') is not None else None
            name=sub.findtext('Name')
            rows.append(dict(track=ti+1,start=round(st/T,3),end=round(en/T,3),name=(name or '')[:40],muted_track=muted,disabled=it.findtext('.//IsMuted'),comps=comps))
    out[nm]=rows
json.dump(out,open('audio_dump.json','w'),indent=1)
for nm,rows in out.items():
    print('==',nm,len(rows),'audio items')
    for rw in rows:
        notes=[]
        for dn,ps in rw['comps']:
            for pn,v in ps.items():
                if v['kf'] or (v['cur'] not in (None,'') ): notes.append(f"{dn}.{pn}={v['cur']}{' KF' if v['kf'] else ''}")
        print(f" A{rw['track']} {rw['start']:6.2f}-{rw['end']:6.2f} {rw['name'][:32]:32s} dis={rw['disabled']} {[c[0] for c in rw['comps']]} {notes[:6]}")
