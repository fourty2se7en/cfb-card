import json,glob,os
for f in glob.glob('/home/claude/season/nba/dec07/lu07/nba/*.json'):
    gid=os.path.basename(f)[:-5]; lu=json.load(open(f))
    p=f'/home/claude/season/nba/dec07/run/final/sports_nba_games__{gid}.json'
    if not os.path.exists(p): continue
    if gid.endswith('GSW-NOP'):
        A=lu['lineups']['away']; H=lu['lineups']['home']
        for x in A:
            if x['player']=='Stephen Curry': x['status']='Questionable'; x['note']='Coach Steve Kerr listed him questionable (oblique, out since Nov 11); reports have him returning on about a 30 minute limit'
        H[:]=[x for x in H if x['player']!='Dejounte Murray']
        if not any(x['player']=='Jalen Green' for x in H):
            H.append(dict(player='Jalen Green',pos='G',starter=False,status='Active',role='Rotation (acquired from PHX Dec 3; expected Pelicans debut)',note='Traded from Phoenix for Dejounte Murray on Dec 3; ESPN injury notes say he is expected to debut tonight'))
    d=json.load(open(p)); g=d.get('data',d); g['lineups']=lu['lineups']; g['lineups_source']=lu.get('lineups_source')
    if 'units' in lu: g['units']=lu['units']
    json.dump(d,open(p,'w'),indent=1)
print('lineups merged')
