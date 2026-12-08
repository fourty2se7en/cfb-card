"""Dec 8 (Trina: missing data and games on the card). Small gap/<sport>.json files with only the ledger docs the hub does not
hold (pending_hub), so the page fills them in fast, before the big snapshot loads (snapshots are 10 to 26 MB and can be slow or
fail on a phone). Older docs are trimmed to what Results, Today and the games list need; the snapshot replaces them in full later.

    python3 season/gap_build.py <out dir> <YYYY-MM-DD today>
"""
import sys, json, datetime as dt
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import ledger as L

out = Path(sys.argv[1]); today = sys.argv[2]
cut = (dt.date.fromisoformat(today) - dt.timedelta(days=3)).isoformat()
COLL = {'picks': 'picks', 'games': 'games', 'preview': 'pv', 'backtest': 'bt', 'picks_bg': 'bg'}
HEAVY_GAME = ['trends', 'lineups', 'units', 'splits', 'reasons', 'sharp', 'experts', 'experts_consensus', 'news', 'signals',
              'pick_history', 'line_history', 'changes', 'injuries', 'transactions', 'notes', 'move_why', 'model']
HEAVY_PICK = ['experts', 'reasons', 'against', 'summary', 'analysis', 'notes']
(out / 'gap').mkdir(parents=True, exist_ok=True)
for sp in ['nba', 'nhl', 'nfl', 'ncaam', 'fbs']:
    J = {'sport': sp, 'at': dt.datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}
    for c, k in COLL.items():
        try: D = L.read_coll(f'sports/{sp}/{c}')
        except Exception: J[k] = []; continue
        res = []
        for i, d in D.items():
            if not d.get('pending_hub'): continue
            o = {x: v for x, v in d.items() if not x.startswith('_')}
            old = str(o.get('date') or i[:10]) < cut
            if old:
                for h in (HEAVY_GAME if k == 'games' else HEAVY_PICK if k in ('picks', 'bg', 'pv') else []):
                    o.pop(h, None)
                o['__trim'] = True
            o['__id'] = i; res.append(o)
        J[k] = res
    p = out / 'gap' / f'{sp}.json'
    json.dump(J, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(sp, {k: len(J[k]) for k in COLL.values()}, round(p.stat().st_size / 1e6, 2), 'MB')
