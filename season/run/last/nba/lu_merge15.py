import json,glob,os
R='(ESPN injury report Dec 15)'
Q={'Dylan Harper':'Ankle: questionable, sat Dec 13 '+R,'Toumani Camara':'Illness: questionable, played all 25 games '+R}
OUT={'Damian Lillard':'Calf: doubtful, missed the last 7 games '+R,'Jrue Holiday':'Shoulder: ruled out, missed the last 3 games '+R,
     "De'Aaron Fox":'Hamstring: out several weeks (Shams Charania, ESPN) '+R,'Keldon Johnson':'Hamstring: out at least a few weeks (Shams Charania, ESPN) '+R,
     'Luke Kornet':'Personal: ruled out '+R,'Spencer Jones':'Thumb: out, specialist visit next week (Vic Lombardi) '+R}
n=0
for f in glob.glob('/home/claude/season/nba/dec15/lu15/nba/*.json'):
    gid=os.path.basename(f)[:-5]; lu=json.load(open(f))
    p=f'/home/claude/season/nba/dec15/run/final/sports_nba_games__{gid}.json'
    if not os.path.exists(p): continue
    d=json.load(open(p)); g=d.get('data',d)
    for side in ('away','home'):
        for x in lu['lineups'][side]:
            if x['player'] in Q and x.get('status')!='Out': x['status']='Questionable'; x['note']=Q[x['player']]
            if x['player'] in OUT: x['status']='Doubtful' if 'doubtful' in OUT[x['player']] else 'Out'; x['note']=OUT[x['player']]
    g['lineups']=lu['lineups']; g['lineups_source']=lu.get('lineups_source')
    if 'units' in lu: g['units']=lu['units']
    json.dump(d,open(p,'w'),indent=1); n+=1
print('lineups merged',n)
