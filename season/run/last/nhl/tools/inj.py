import gzip,json,re
R='/home/claude/cfb-card/season/data/'
d=json.load(gzip.open(R+'espn/nhl/2026-11-30/injuries.json.gz'))
NM2={}
G=['OTT-NSH','CAR-NYR','CBJ-PIT','PHI-TOR','CHI-WPG','MTL-UTA']
import sys; sys.path.insert(0,'/home/claude/season/nhl/nov30'); import teams
full={v[1]:k for k,v in teams.TEAMS.items()}
byteam={}
for t in d['injuries']:
    code=next((c for n,c in full.items() if t['displayName'].endswith(n)),None)
    assert code, t['displayName']
    for i in t['injuries']:
        a=i['athlete']; pos=(a.get('position') or {}).get('abbreviation','')
        byteam.setdefault(code,[]).append(dict(team=code,player=a['displayName'],pos=pos,status=i['status'],note=i.get('shortComment') or i.get('longComment') or ''))
out={k:byteam.get(k.split('-')[0],[])+byteam.get(k.split('-')[1],[]) for k in G}
json.dump(out,open('/home/claude/season/nhl/nov30/w/inj.json','w'),indent=0)
sk=open(R+'nhl/2026-11-30/skaters_raw.txt').read()
for k,v in out.items():
    for x in v:
        if x['status'] in('Out','Injured Reserve','Suspension') :
            last=x['player'].split()[-1]
            m=re.search(rf"{x['team']}: .*",sk)
            hit=[p for p in (m.group(0).split(' | ') if m else []) if last in p]
            if hit: print(k,x['team'],x['player'],x['status'],'|',hit[0][:90])
