import json,glob
INJ=json.load(open('w/inj.json'))
for f in glob.glob('out/sports__nhl__games__2026-12-07_*.json'):
    g=json.load(open(f)); k=f[-12:-5] if 'COL-NYI' not in f else 'COL-NYI'
    k=f.split('2026-12-07_')[1][:-5]
    if k!='COL-NYI':
        g['injuries']=[{'team':x['team'],'player':x['player'],'pos':x['pos'],'status':x['status'],'note':x['note'][:140]} for x in INJ.get(k,[])]
        g['notes']=[n.replace('Lines: Odds API median of books (Odds API median of books retired Nov 12).','Lines: Odds API median of books (texas222 retired Nov 12).') for n in g.get('notes',[])]
        for s in ('away','home'):
            t=g['trends'][s]
            if 'history_note' in t: t['history_note']='ats = puck line at the SBR closing number (+1.5/-1.5); ou = vs the SBR closing total. Month = December; week = Mon Dec 7 to Sun Dec 13 (no games yet); games after Nov 14 have no saved SBR close (ats and ou blank).'
    json.dump(g,open(f,'w'),indent=1)
print('ok')
