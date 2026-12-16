import json,glob,os
for f in glob.glob('/home/claude/season/nba/dec11/lu11/nba/*.json'):
    gid=os.path.basename(f)[:-5]; lu=json.load(open(f))
    p=f'/home/claude/season/nba/dec11/run/final/sports_nba_games__{gid}.json'
    if not os.path.exists(p): continue
    for side in ('away','home'):
        for x in lu['lineups'][side]:
            if x['player'] in ('Victor Wembanyama','Dylan Harper'): x['status']='Questionable'; x['note']=('Left knee contusion' if x['player']=='Victor Wembanyama' else 'Right ankle sprain')+': listed questionable for the NBA Cup final in the ESPN injury report (hurt in the Dec 8 semifinal at Memphis)'
    d=json.load(open(p)); g=d.get('data',d); g['lineups']=lu['lineups']; g['lineups_source']=lu.get('lineups_source')
    if 'units' in lu: g['units']=lu['units']
    json.dump(d,open(p,'w'),indent=1)
print('lineups merged')
