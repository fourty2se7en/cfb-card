"""Dec 1 preview (Week 13): t222.txt built straight from the repo ESPN scoreboard_ahead events (Phoenix kickoff, team names)
with the DraftKings line from dk_today.txt and the Action Network rotation numbers (an_rots.txt). LAC@TB and CAR@MIN: DraftKings
has not posted (TB and CAR play Monday night), so no t222 row; model.py falls back to the nflverse schedule line."""
import json, gzip
from datetime import datetime, timedelta, timezone
W='/home/claude/season/nfl/dec04'; E='/home/claude/cfb-card/season/data/espn/nfl'
PHX=timezone(timedelta(hours=-7)); AL={'WSH':'WAS','LAR':'LA'}
rot={x.split()[0]:x.split()[1] for x in open(W+'/an_rots.txt').read().split(';')}
dk={}
for r in open(W+'/dk_today.txt').read().splitlines()[1].split(';'):
    f=r.split(); dk[f[1]]=f
fm=lambda x: x if str(x).startswith(('+','-')) else '+'+str(x)
out=[]; seen=set()
for day in ('2026-12-06','2026-12-07'):
    try: d=json.load(gzip.open(f'{E}/{day}/scoreboard_ahead.json.gz'))
    except FileNotFoundError: continue
    for e in sorted(d['events'], key=lambda e:e['date']):
        if e['id'] in seen: continue
        seen.add(e['id']); c=e['competitions'][0]
        A=next(x for x in c['competitors'] if x['homeAway']=='away')['team']; H=next(x for x in c['competitors'] if x['homeAway']=='home')['team']
        a,h=AL.get(A['abbreviation'],A['abbreviation']),AL.get(H['abbreviation'],H['abbreviation'])
        g=f'{a}@{h}'
        if g not in dk: print('no DK line', g); continue
        f=dk[g]; t=datetime.fromisoformat(e['date'].replace('Z','+00:00')).astimezone(PHX)
        dt=t.strftime('%b ')+str(t.day); tm=t.strftime('%I:%M %p').lstrip('0'); ra=int(rot[g])
        hs=float(f[3]); tot=f[5]
        out.append(','.join([dt,tm,str(ra),A['displayName'],f"{fm(f'{-hs:g}')}{fm(f[10])}",f'Ov {tot}{fm(f[12])}',fm(f[8])]))
        out.append(','.join([dt,tm,str(ra+1),H['displayName'],f"{fm(f'{hs:g}')}{fm(f[11])}",f'Un {tot}{fm(f[13])}',fm(f[9])]))
open(W+'/t222.txt','w').write('# ESPN DraftKings line (one book): repo ESPN scoreboard_ahead DraftKings, pull 7:43 AM Phoenix Dec 4 (The Odds API has no NFL read since Dec 3 7:13 AM; its now pulls cover games within 30 hours); kickoff times from ESPN, rotations from Action Network\n'+';'.join(out)+'\n')
print(len(out)//2,'games'); print(';'.join(out)[:500])
