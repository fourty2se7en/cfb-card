import gzip,json,re,sys
R='/home/claude/cfb-card/season/data/'
W='/home/claude/season/nhl/dec12/'
d=json.load(gzip.open(R+'espn/nhl/2026-12-12/injuries.json.gz'))
G=['NJD-BOS','MTL-CBJ','PIT-TBL','WPG-MIN','ANA-BUF','VGK-TOR','EDM-OTT','FLA-DET','UTA-CHI','STL-DAL','WSH-COL','NSH-SEA','VAN-LAK']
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
sk=open(W+'w/pull/skaters_raw_1212.txt').read()
for k,v in out.items():
    for x in v:
        last=x['player'].split()[-1]
        m=re.search(rf"^{x['team']}: .*",sk,re.M)
        hit=[p for p in (m.group(0).split(' | ') if m else []) if last in p]
        print(k,x['team'],x['player'],x['status'],x.get('date','')[:10],'|',(hit[0][:60] if hit else ''),'|',x['note'][:90])
