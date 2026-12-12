import gzip,json,glob
MAP={'NY':'NYK','SA':'SAS','UTAH':'UTA','NO':'NOP','GS':'GSW','WSH':'WAS'}
P={}
def num(x):
    try: return float(x)
    except: return 0.0
for f in sorted(glob.glob('/home/claude/cfb-card/season/data/espn/nba/2026-1*/boxscores.json.gz')):
    d=f.split('/')[-2]
    for e in json.load(gzip.open(f)).values():
        if e.get('status')!='STATUS_FINAL': continue
        ab={c['home_away']:MAP.get(c['abbr'],c['abbr']) for c in e['competitors']}
        for t in e.get('players',[]):
            T=MAP.get(t['team']['abbreviation'],t['team']['abbreviation']); home=T==ab['home']; opp=ab['away'] if home else ab['home']
            st=t['statistics'][0]; K=st['keys']
            for a in st['athletes']:
                s=a.get('stats') or []
                if not s or s[0] in ('','--') or num(s[0])<=0: continue
                v=dict(zip(K,s)); ath=a['athlete']; pid=ath['id']
                q=P.setdefault(pid,dict(id=pid,name=ath['displayName'],pos=(ath.get('position') or {}).get('abbreviation',''),games=[]))
                q['games'].append(dict(date=d,eid=e['id'],team=T,opp=opp,home=home,starter=bool(a.get('starter')),min=num(v['minutes']),pts=num(v['points']),reb=num(v['rebounds']),ast=num(v['assists']),
                    t3m=int(num(v['threePointFieldGoalsMade-threePointFieldGoalsAttempted'].split('-')[0])),stl=num(v['steals']),blk=num(v['blocks']),to=num(v['turnovers'])))
json.dump(dict(built='nov22 local from repo box scores',source='repo ESPN box scores',slate=[],players=P),gzip.open('w/player_logs.json.gz','wt'))
print(len(P))
