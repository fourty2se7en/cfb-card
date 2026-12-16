import json,glob,os
for f in glob.glob('/home/claude/season/nba/dec06/lu06/nba/*.json'):
    gid=os.path.basename(f)[:-5]; lu=json.load(open(f))
    p=f'/home/claude/season/nba/dec06/run/final/sports_nba_games__{gid}.json'
    if not os.path.exists(p): continue
    if gid.endswith('PHX-HOU'):
        A=lu['lineups']['away']; g=[x for x in A if x['player']=='Jalen Green']
        A[:]=[x for x in A if x['player']!='Jalen Green']
        for x in A:
            if x['player']=='Collin Gillespie': x['starter']=True; x['role']='Starter (Jalen Green traded to New Orleans Dec 3)'
    d=json.load(open(p)); g=d.get('data',d); g['lineups']=lu['lineups']; g['lineups_source']=lu.get('lineups_source')
    if 'units' in lu: g['units']=lu['units']
    json.dump(d,open(p,'w'),indent=1)
print('lineups merged')
