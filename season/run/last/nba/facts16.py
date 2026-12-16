"""Dec 16 facts for write-ups: injuries (ESPN feed comments, games missed), season averages pts/reb/ast from repo ESPN box scores, team form."""
import gzip,json,glob,collections,re
MAP={'NY':'NYK','SA':'SAS','UTAH':'UTA','NO':'NOP','GS':'GSW','WSH':'WAS'}
B='/home/claude/cfb-card/season/data/espn/nba/'
pl=collections.defaultdict(lambda: dict(gp=0,st=0,pts=0,reb=0,ast=0,mn=0,dates=[]))
team_games=collections.defaultdict(list); seen=set()
for f in sorted(glob.glob(B+'2026-1*/boxscores.json.gz')):
    day=f.split('/')[-2]
    for eid,e in json.load(gzip.open(f)).items():
        if e.get('status')!='STATUS_FINAL' or eid in seen: continue
        seen.add(eid)
        for t in e.get('players',[]):
            ab=MAP.get(t['team']['abbreviation'],t['team']['abbreviation'])
            st=t['statistics'][0]; keys=st.get('keys') or st.get('names') or []
            team_games[ab].append((day,eid))
            for a in st['athletes']:
                s=a.get('stats') or []
                if not s or s[0] in ('','--'): continue
                v=dict(zip(keys,s))
                try: mn=float(s[0])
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
                q['pts']+=g('points','PTS'); q['reb']+=g('rebounds','REB'); q['ast']+=g('assists','AST'); q['dates'].append((day,eid))
out={'players':{},'injuries':[],'missed':{}}
for (ab,n),q in pl.items():
    if q['gp']: out['players'][f'{ab}|{n}']=dict(gp=q['gp'],st=q['st'],mpg=round(q['mn']/q['gp'],1),ppg=round(q['pts']/q['gp'],1),rpg=round(q['reb']/q['gp'],1),apg=round(q['ast']/q['gp'],1))
inj=json.load(gzip.open(B+'2026-12-16/injuries.json.gz'))
ESPN=MAP
for t in inj.get('injuries',[]):
    for i in t.get('injuries',[]):
        ab=i.get('athlete',{}).get('team',{}).get('abbreviation'); ab=ESPN.get(ab,ab); n=i['athlete']['displayName']
        out['injuries'].append(dict(team=ab,player=n,status=i.get('status'),short=i.get('shortComment'),long=i.get('longComment'),date=i.get('date')))
        tg=sorted(set(team_games.get(ab,[]))); q=pl.get((ab,n))
        if not q: out['missed'][f'{ab}|{n}']=dict(last=None,missed=None,team_games=len(tg)); continue
        last=max(q['dates']); miss=sum(1 for x in tg if x>last)
        out['missed'][f'{ab}|{n}']=dict(last=last[0],missed=miss,team_games=len(tg))
json.dump(out,open('/home/claude/season/nba/dec16/w/facts16.json','w'),indent=1)
print(len(out['players']),len(out['injuries']),len(out['missed']))
