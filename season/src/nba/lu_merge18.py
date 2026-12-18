import json,glob,os,re
F=json.load(open('/home/claude/season/nba/dec18/w/facts18.json'))
R='(ESPN injury report Dec 18)'
ST={}
for i in F['injuries']:
    s=(i.get('short') or '').lower(); st=i['status']
    w='Doubtful' if 'doubtful' in s else 'Questionable' if 'questionable' in s else 'Probable' if 'probable' in s or 'available' in s else ('Out' if st=='Out' else 'Questionable')
    if st=='Out' and w in('Questionable','Probable') and 'questionable' not in s and 'probable' not in s: w='Out'
    m=F['missed'].get(f"{i['team']}|{i['player']}") or {}
    mt=('has not played this season' if m.get('last') is None else (f"missed the last {m['missed']} games" if m['missed']!=1 else "missed the last game") if m.get('missed') else 'played the last game')
    ST[i['player']]=(w,f"{w}, {mt} {R}")
n=0
for f in glob.glob('/home/claude/season/nba/dec18/lu18/nba/*.json'):
    gid=os.path.basename(f)[:-5]; lu=json.load(open(f))
    p=f'/home/claude/season/nba/dec18/run/final/sports_nba_games__{gid}.json'
    if not os.path.exists(p): continue
    d=json.load(open(p)); g=d.get('data',d)
    TRADED={'Rui Hachimura','Derrick Jones Jr.','Kris Dunn'}  # Dec 17 LAC to DEN trade
    for sd in ('away','home'):
        lu['lineups'][sd]=[x for x in lu['lineups'][sd] if x['player'] not in TRADED]
        if lu['lineups'][sd] and sum(1 for x in lu['lineups'][sd] if x.get('starter'))<5:
            for x in sorted([y for y in lu['lineups'][sd] if not y.get('starter')],key=lambda y:-(y.get('rating') or 0))[:5-sum(1 for y in lu['lineups'][sd] if y.get('starter'))]: x['starter']=True
    for side in ('away','home'):
        for x in lu['lineups'][side]:
            if x['player'] in ST: x['status'],x['note']=ST[x['player']]
        bench=[x for x in lu['lineups'][side] if not x.get('starter') and x.get('status') not in ('Out','Doubtful')]
        for x in lu['lineups'][side]:
            if x.get('starter') and x.get('status') in ('Out','Doubtful') and not x.get('backup') and bench:
                b=max(bench,key=lambda y:(y.get('rating') or 0)); x['backup']=b['player']; x['backup_rating']=b.get('rating'); bench.remove(b)
    g['lineups']=lu['lineups']; g['lineups_source']=lu.get('lineups_source')
    if 'units' in lu: g['units']=lu['units']
    json.dump(d,open(p,'w'),indent=1); n+=1
print('lineups merged',n)
