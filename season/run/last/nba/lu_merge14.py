import json,glob,os
R='(ESPN injury report Dec 14)'
Q={'Kyrie Irving':'Thumb: day to day '+R,'Kyle Kuzma':'Groin: day to day '+R,'Jalen Brunson':'Wrist: day to day '+R,
   'Draymond Green':'Shoulder: day to day '+R,'Kyshawn George':'Wrist: day to day '+R,'Pelle Larsson':'Ankle: day to day '+R,
   'Terrence Shannon Jr.':'Wrist: day to day '+R,'Khaman Maluach':'Ankle: day to day '+R,'Gary Payton II':'Knee: day to day '+R,
   'Dominick Barlow':'Knee: day to day '+R,'Joan Beringer':'Knee: day to day '+R}
# Dec 11 trade (ESPN transactions): NOP acquired Michael Porter Jr. and Terance Mann from BKN for Trey Murphy III and Jordan Poole.
TRADE={'Michael Porter Jr.':('BKN','NOP'),'Terance Mann':('BKN','NOP'),'Trey Murphy III':('NOP','BKN'),'Jordan Poole':('NOP','BKN')}
n=0; moved=[]; POOL={}; FILES={}
for f in glob.glob('/home/claude/season/nba/dec14/lu14/nba/*.json'):
    gid=os.path.basename(f)[:-5]; lu=json.load(open(f))
    p=f'/home/claude/season/nba/dec14/run/final/sports_nba_games__{gid}.json'
    if not os.path.exists(p): continue
    d=json.load(open(p)); g=d.get('data',d)
    for side in ('away','home'):
        for x in lu['lineups'][side]:
            if x['player'] in Q and x.get('status') not in ('Out',): x['status']='Questionable'; x['note']=Q[x['player']]
    # trade: drop traded players from their old team; the game with the new team gets them added only if present in that file
    for side in ('away','home'):
        code=g[side]['code'] if isinstance(g.get(side),dict) else None
        keep=[]
        for x in lu['lineups'][side]:
            t=TRADE.get(x['player'])
            if t and code==t[0]: moved.append((gid,x['player'],'removed from '+code)); POOL[x['player']]=x; continue
            keep.append(x)
        lu['lineups'][side]=keep
    g['lineups']=lu['lineups']; g['lineups_source']=lu.get('lineups_source')
    if 'units' in lu: g['units']=lu['units']
    FILES[p]=d; n+=1
print('lineups merged',n,moved)

for p,d in FILES.items():
    g=d.get('data',d)
    for side in ('away','home'):
        code=g[side]['code']
        for nm,(src,dst) in TRADE.items():
            if dst==code and nm in POOL and not any(x['player']==nm for x in g['lineups'][side]):
                x=dict(POOL[nm]); x['starter']=False; x['status']=x.get('status') or 'Active'
                x['note']=f'Acquired from {src} in the Dec 11 trade (ESPN transactions); first game with {code}, role not yet set'
                x.pop('backup',None); x.pop('backup_rating',None)
                g['lineups'][side].append(x); moved.append((p.split('__')[1],nm,'added to '+code))
        L=g['lineups'][side]; st=sum(1 for x in L if x.get('starter'))
        if st<5:
            cand=[x for x in L if not x.get('starter') and x['player'] in TRADE and x.get('status') not in ('Out',)]
            for x in cand[:5-st]:
                x['starter']=True; x['note']=(x.get('note') or 'Acquired in the Dec 11 trade (ESPN transactions); role not yet set').replace('role not yet set','expected to start in the spot of the traded starter'); moved.append((p.split('__')[1],x['player'],'starter'))
    json.dump(d,open(p,'w'),indent=1)
print(moved)
