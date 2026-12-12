import sys, json
sys.path.insert(0, '/home/claude/season/fbs/dec01p/root/odds'); import read as R
first = {}
for d in ['2026-12-04', '2026-12-05']:
    for k, g in R.build('fbs', d).items():
        o = g.get('open') or {}
        if o.get('spread_home') is None and o.get('total') is None: continue
        first.setdefault(k, dict(day=d, away=g['away'], home=g['home'], spread_home=o.get('spread_home'), total=o.get('total'), ml_home=o.get('ml_home'), ml_away=o.get('ml_away')))
json.dump(first, open('/home/claude/season/fbs/dec01p/r/odds_first_open.json', 'w'), indent=1)
print(len(first))
