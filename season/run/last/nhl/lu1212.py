import json,glob
GJ=json.load(open('w/goalies_dec12.json'))['games']
ST={}
for k,v in GJ.items():
    for s in ('away','home'): ST[v[s][0]]=f"{v[s][1]} ({v[s][2]})"
for f in sorted(glob.glob('lu12/nhl/*.json')):
    lu=json.load(open(f)); k=f.split('/')[-1]
    for s in ('away','home'):
        for p in lu['lineups'][s]:
            if p['pos']=='G' and p.get('starter') and p['player'].split()[-1] in ST: p['status']=ST[p['player'].split()[-1]]
    o='out/sports__nhl__games__'+k; g=json.load(open(o)); g['lineups']=lu['lineups']; g['lineups_source']=lu.get('lineups_source')
    if 'units' in lu: g['units']=lu['units']
    json.dump(g,open(o,'w'),indent=1)
print('ok')
