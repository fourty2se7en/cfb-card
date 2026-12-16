import json,glob,gzip
SKL=json.load(gzip.open('/home/claude/cfb-card/season/data/nhl/2026-12-16/skater_logs.json.gz'))['skaters']
INJ=json.load(open('w/inj.json'))
def _toi(x):
    try: m,s_=str(x).split(':'); return int(m)+int(s_)/60
    except Exception: return 0
def _comp(c):
    t=sum(_toi(g.get('toi')) for g in c['log']); return (sum(g['pts'] for g in c['log'])+0.15*sum(g['sog'] for g in c['log']))*60/t if t>=30 else None
_ALL=sorted(v for L in SKL.values() for c in L for v in [_comp(c)] if v is not None)
def _rate(c):
    v=_comp(c)
    return None if v is None else max(1,min(99,round(100*sum(1 for x in _ALL if x<=v)/len(_ALL))))
GJ=json.load(open('w/goalies_dec16.json'))['games']
ST={}
for k,v in GJ.items():
    for s in ('away','home'): ST[v[s][0]]=f"{v[s][1]} ({v[s][2]})"
for f in sorted(glob.glob('lu16/nhl/*.json')):
    lu=json.load(open(f)); k=f.split('/')[-1]
    for s in ('away','home'):
        for p in lu['lineups'][s]:
            if p['pos']=='G' and p.get('starter') and p['player'].split()[-1] in ST: p['status']=ST[p['player'].split()[-1]]
    # next man up: a dressed skater listed Out leaves the 18; add the same position player with the most recent game from the repo skater logs
    for s in ('away','home'):
        L=lu['lineups'][s]; t=k[11:-5].split('-')[0 if s=='away' else 1]
        for p in [p for p in L if p['pos']!='G' and not p.get('starter') and str(p.get('status','')).lower().startswith(('out','injured'))]:
            names={q['player'] for q in L}
            cands=[c for c in SKL.get(t,[]) if c['name'] not in names and (c['pos']=='D')==(p['pos']=='D') and c['log'] and not any(c['last']==x['player'].split()[-1] and x['status'] in ('Out','Injured Reserve') for x in INJ.get(k[11:-5],[]))]
            if cands:
                c=max(cands,key=lambda c:(c['log'][-1]['date'],c['season']['gp']))
                L.append({'player':c['name'],'pos':c['pos'],'starter':True,'status':'Expected','rating':_rate(c),'strengths':[],'note':f"rating = league percentile of points and shots per 60 (repo skater logs); replaces {p['player']} (out); last game {c['log'][-1]['date']}, {c['season']['gp']} GP"})
                p['backup']=c['name']
    o='out/sports__nhl__games__'+k; g=json.load(open(o)); g['lineups']=lu['lineups']; g['lineups_source']=lu.get('lineups_source')
    if 'units' in lu: g['units']=lu['units']
    json.dump(g,open(o,'w'),indent=1)
print('ok')
