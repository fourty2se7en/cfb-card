import pandas as pd, re, unicodedata
from pathlib import Path
W=Path('/home/claude/season/fbs/nov26')
TM=pd.read_csv(W/'repo/teams.csv').drop_duplicates('school')
G=pd.read_csv(W/'repo/games.csv'); G=G[(G.season==2026)]
G['d']=pd.to_datetime(G.startDate,utc=True).dt.tz_convert('America/Phoenix').dt.strftime('%Y-%m-%d')
G=G[G.d.isin(['2026-11-26','2026-11-27','2026-11-28'])]
mas={f"{r.school} {r.mascot}":r.school for r in TM.itertuples() if isinstance(r.mascot,str)}
def norm(s): return re.sub(r'[^a-z]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())
nm={norm(k):v for k,v in mas.items()}
AL={'miamiflhurricanes':'Miami','sanjosestatespartans':'San José State','ulmonroewarhawks':'UL Monroe','northcarolinastatewolfpack':'NC State','floridainternationalpanthers':'Florida International','delawarefightinbluehens':'Delaware','hawaiiwarriors':"Hawai'i",'samhoustonstatebearkats':'Sam Houston','appalachianstatemountaineers':'App State','louisianaragincajuns':'Louisiana','uconnhuskies':'UConn','massachusettsminutemen':'Massachusetts','umassminutemen':'Massachusetts'}
pairs={(r.awayTeam,r.homeTeam) for r in G.itertuples()}
teams={t for p in pairs for t in p}
rows=[l for l in (W/'an/splits_nov26.txt').read_text().split('#NCAAF',1)[1].splitlines()[1:] if l.strip()]
out=[];miss=[]
def find(full):
    k=norm(full)
    if k in AL: return AL[k]
    v=nm.get(k)
    if v: return v
    c=[t for t in teams if k.startswith(norm(t))]
    return max(c,key=len) if c else None
for l in rows:
    p=l.split('|'); a=find(p[2]); h=find(p[3])
    if not a or not h or (a,h) not in pairs: miss.append((p[2],p[3],a,h)); continue
    out.append(f"{a}@{h} {p[4]}")
(W/'rots_nov26.txt').write_text(';'.join(out))
print(len(out),len(rows),len(pairs)); print('MISS',miss)
print('no AN', sorted(pairs-{tuple(x.rsplit(' ',1)[0].split('@')) for x in out}))
