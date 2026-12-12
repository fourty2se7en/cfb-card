import json,glob,os
for f in glob.glob('/home/claude/season/nba/dec05/lu05/nba/*.json'):
    gid=os.path.basename(f)[:-5]; lu=json.load(open(f))
    p=f'/home/claude/season/nba/dec05/run/final/sports_nba_games__{gid}.json'
    if not os.path.exists(p): continue
    d=json.load(open(p)); g=d.get('data',d); g['lineups']=lu['lineups']; g['lineups_source']=lu.get('lineups_source'); json.dump(d,open(p,'w'),indent=1)
print('lineups merged')
