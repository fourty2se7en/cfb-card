"""Dec 15 facts for write-ups: injuries (ESPN feed comments, games missed), season averages pts/reb/ast from repo ESPN box scores, team form."""
import gzip,json,glob,collections,datetime
MAP={'NY':'NYK','SA':'SAS','UTAH':'UTA','NO':'NOP','GS':'GSW','WSH':'WAS'}
TEAMS=['SAS','CLE','DEN','POR']
B='/home/claude/cfb-card/season/data/espn/nba/'
pl=collections.defaultdict(lambda: dict(gp=0,st=0,pts=0,reb=0,ast=0,mn=0,dates=[],team=None))
team_dates=collections.defaultdict(set); seen=set()
for f in sorted(glob.glob(B+'2026-1*/boxscores.json.gz')):
    for eid,e in json.load(gzip.open(f)).items():
        if e.get('status')!='STATUS_FINAL' or eid in seen: continue
        seen.add(eid); d=e.get('date') or f.split('/')[-2]
        for t in e.get('players',[]):
            ab=MAP.get(t['team']['abbreviation'],t['team']['abbreviation'])
            st=t['statistics'][0]; keys=st.get('keys') or st.get('names') or []
            team_dates[ab].add(eid)
            for a in st['athletes']:
                s=a.get('stats') or []
                if not s or s[0] in ('','--'): continue
                try:
                    v=dict(zip(keys,s)); mn=float(s[0])
                except Exception: continue
                if mn<=0: continue
                def g(k,alt):
                    for kk in (k,alt):
                        if kk in v:
                            try: return float(v[kk])
                            except: pass
                    return 0.0
                n=a['athlete']['displayName']; q=pl[(ab,n)]
                q['gp']+=1; q['st']+=1 if a.get('starter') else 0; q['mn']+=mn
                q['pts']+=g('points','PTS'); q['reb']+=g('rebounds','REB'); q['ast']+=g('assists','AST'); q['dates'].append(eid)
inj=json.load(gzip.open(B+'2026-12-15/injuries.json.gz'))
txt=json.dumps(inj)
out={'players':{},'injuries':[]}
for (ab,n),q in pl.items():
    if ab in TEAMS and q['gp']:
        out['players'][f'{ab}|{n}']=dict(gp=q['gp'],st=q['st'],mpg=round(q['mn']/q['gp'],1),ppg=round(q['pts']/q['gp'],1),rpg=round(q['reb']/q['gp'],1),apg=round(q['ast']/q['gp'],1))
# injuries list
def walk(o):
    if isinstance(o,dict):
        if 'athlete' in o and 'status' in o and isinstance(o.get('athlete'),dict) and 'displayName' in o['athlete']: yield o
        for v in o.values(): yield from walk(v)
    elif isinstance(o,list):
        for v in o: yield from walk(v)
for it in walk(inj):
    href=json.dumps(it['athlete'].get('links',[]))
    team=None
    for ab,slug in (('SAS','/sa/'),('CLE','/cle/'),('DEN','/den/'),('POR','/por/')):
        pass
    out['injuries'].append(dict(player=it['athlete']['displayName'],status=it.get('status'),short=it.get('shortComment'),long=it.get('longComment'),date=it.get('date'),detail=(it.get('details') or {}).get('fantasyStatus',{}).get('description')))
json.dump(out,open('/home/claude/season/nba/dec15/w/facts15.json','w'),indent=1)
for k,v in sorted(out['players'].items(), key=lambda x:-x[1]['mpg']):
    if v['mpg']>=20: print(k,v)
