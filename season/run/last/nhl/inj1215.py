import gzip,json,re,sys
R='/home/claude/cfb-card/season/data/'
W='/home/claude/season/nhl/dec15/'
d=json.load(gzip.open(R+'espn/nhl/2026-12-15/injuries.json.gz'))
G=['FLA-BOS','CGY-BUF','NYR-NJD','TBL-PIT','CAR-CBJ','LAK-DET','WPG-STL','SEA-NSH','TOR-MIN','NYI-UTA','WSH-DAL']
sys.path.insert(0,W); import teams
full={v[1]:k for k,v in teams.TEAMS.items()}
byteam={}
for t in d['injuries']:
    code=next((c for n,c in full.items() if t['displayName'].endswith(n)),None)
    for i in t['injuries']:
        a=i['athlete']; pos=(a.get('position') or {}).get('abbreviation','')
        byteam.setdefault(code,[]).append(dict(team=code,player=a['displayName'],pos=pos,status=i['status'],note=i.get('shortComment') or i.get('longComment') or '', date=i.get('date')))
out={k:byteam.get(k.split('-')[0],[])+byteam.get(k.split('-')[1],[]) for k in G}
json.dump(out,open(W+'w/inj.json','w'),indent=0)
sk=open(W+'w/pull/skaters_raw_1215.txt').read()
for k,v in out.items():
    for x in v:
        last=x['player'].split()[-1]
        m=re.search(rf"^{x['team']}: .*",sk,re.M)
        hit=[p for p in (m.group(0).split(' | ') if m else []) if last in p]
        print(k,x['team'],x['player'],x['status'],x.get('date','')[:10],'|',(hit[0][:60] if hit else ''),'|',x['note'][:90])
