import sys, json
sys.path.insert(0, '/home/claude/cfb-card/odds'); import read as R
first = {}
for d in ['2026-11-19','2026-11-20','2026-11-21','2026-11-22','2026-11-23','2026-11-24','2026-11-25','2026-11-26','2026-11-27']:
    try: b = R.build('fbs', d)
    except Exception as e: print(d, e); continue
    for k, g in b.items():
        if not g['commence'].startswith(('2026-11-28','2026-11-29')): continue
        o = g.get('open') or {}
        if o.get('spread_home') is None and o.get('total') is None: continue
        if k not in first: first[k] = dict(day=d, away=g['away'], home=g['home'], spread_home=o.get('spread_home'), total=o.get('total'))
json.dump(first, open('/home/claude/season/fbs/nov28/r/odds_first_open.json', 'w'), indent=1)
print(len(first))
