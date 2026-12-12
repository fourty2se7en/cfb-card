import sys, json
sys.path.insert(0, '/home/claude/cfb-card/odds'); import read as R
first = {}
for d in ['2026-11-28','2026-11-29','2026-11-30','2026-12-01','2026-12-02','2026-12-03','2026-12-04','2026-12-05']:
    for k, g in R.build('fbs', d).items():
        if not ('2026-12-04' <= g['commence'][:10] <= '2026-12-06'): continue
        o = g.get('open') or {}
        if o.get('spread_home') is None and o.get('total') is None: continue
        first.setdefault(k, dict(day=d, open_at=g.get('open_at'), away=g['away'], home=g['home'], spread_home=o.get('spread_home'), total=o.get('total'), ml_home=o.get('ml_home'), ml_away=o.get('ml_away')))
json.dump(first, open('/home/claude/season/fbs/dec05/r/odds_first_open.json', 'w'), indent=1)
print(len(first)); [print(v) for v in first.values()]
