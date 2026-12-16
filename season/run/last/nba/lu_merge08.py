import json,glob,os
for f in glob.glob('/home/claude/season/nba/dec08/lu08/nba/*.json'):
    gid=os.path.basename(f)[:-5]; lu=json.load(open(f))
    p=f'/home/claude/season/nba/dec08/run/final/sports_nba_games__{gid}.json'
    if not os.path.exists(p): continue
    for side in ('away','home'):
        for x in lu['lineups'][side]:
            if x['player'] in ('Ty Jerome','Cedric Coward'): x['status']='Questionable'; x['note']=('Hamstring' if x['player']=='Ty Jerome' else 'Calf')+': listed questionable for the Spurs game in the ESPN injury report (played Dec 5 at Portland)'
    d=json.load(open(p)); g=d.get('data',d); g['lineups']=lu['lineups']; g['lineups_source']=lu.get('lineups_source')
    if 'units' in lu: g['units']=lu['units']
    json.dump(d,open(p,'w'),indent=1)
print('lineups merged')
