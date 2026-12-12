"""Dec 8 end-of-week re-check: add Weeks 10-13 DraftKings open and close (ESPN scoreboard odds in the cfb-card repo) to hist/dk_parts.txt."""
import json, gzip, glob, os
W = '/home/claude/season/nfl/dec08'; E = '/home/claude/cfb-card/season/data/espn/nfl'
AL = {'WSH': 'WAS', 'LAR': 'LA'}
have = {(x.split()[0], x.split()[1]) for x in open(f'{W}/hist/dk_parts.txt').read().replace('\n', '').split(';') if x.strip()}
best = {}
for day in sorted(os.listdir(E)):
    if not ('2026-11-08' <= day <= '2026-12-08'): continue
    for fn in ('scoreboard_ahead', 'scoreboard', 'scoreboard_final'):
        p = f'{E}/{day}/{fn}.json.gz'
        if not os.path.exists(p): continue
        for e in json.load(gzip.open(p))['events']:
            wk = (e.get('week') or {}).get('number'); c = e['competitions'][0]
            if not wk or not (10 <= wk <= 13): continue
            od = [x for x in c.get('odds') or [] if 'Draft' in x['provider']['name']]
            if not od: continue
            a = next(x for x in c['competitors'] if x['homeAway'] == 'away')['team']['abbreviation']
            h = next(x for x in c['competitors'] if x['homeAway'] == 'home')['team']['abbreviation']
            k = (str(wk), f'{AL.get(a, a)}@{AL.get(h, h)}')
            o = od[0]; g = lambda x, kk: (x or {}).get(kk, {}) or {}
            ps, ml, tt = o['pointSpread'], o['moneyline'], o['total']
            r = [k[0], k[1], g(ps['home'], 'open').get('line'), g(ps['home'], 'close').get('line'),
                 g(tt['over'], 'open').get('line', '').lstrip('ou'), g(tt['over'], 'close').get('line', '').lstrip('ou'),
                 g(ml['away'], 'open').get('odds'), g(ml['home'], 'open').get('odds'), g(ml['away'], 'close').get('odds'), g(ml['home'], 'close').get('odds'),
                 g(ps['away'], 'close').get('odds'), g(ps['home'], 'close').get('odds'), g(tt['over'], 'close').get('odds'), g(tt['under'], 'close').get('odds')]
            if None in r[2:6] or '' in r[2:6]: continue
            best[k] = r   # later files (closer to kickoff, finals) overwrite earlier reads
new = [' '.join(str(v) for v in r) for k, r in sorted(best.items(), key=lambda kv: (int(kv[0][0]), kv[0][1])) if k not in have]
txt = open(f'{W}/hist/dk_parts.txt').read().rstrip().rstrip(';')
open(f'{W}/hist/dk_parts.txt', 'w').write(txt + ';' + ';'.join(new) + '\n')
from collections import Counter
print(len(new), 'rows added', Counter(k[0] for k in best if k not in have))
