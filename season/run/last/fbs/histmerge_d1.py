"""Dec 1 preview refresh (Nov 30 9:35 PM): carry morning history, lineups; add change entries with reasons."""
import json, glob, os
from pathlib import Path
W = Path('/home/claude/season/fbs/dec01p'); AM, PM = W / 'out_am', W / 'out'
AS_OF = '2026-11-30'; SRC = 'Action Network splits and sharp report (Chrome ~9:25 PM), ESPN DraftKings lines (9:14 PM pull), ESPN news Nov 30'
R = {
 ('2026-12-04_LouisianaTech-GeorgiaSouthern', 'Total'): "Sharp action moved onto the Over on the Action Network total report tonight and the Over money share rose to 72% on 41% of bets. Sharp action plus money vs tickets now fits FG Two-Signal Total (signal lead 3, Solid) instead of FG One-Signal Total Lean; the Two-Signal Solid tier is off (status record 29-30 -3.68u), so the preview card pick becomes a would-be pick. DraftKings moved the total 51.5 to 52.5. No injury or coaching news found.",
 ('2026-12-05_Toledo-Buffalo', 'Total'): "Sharp action appeared on the Under on the Action Network total report tonight, cutting the Over's signal lead from 3 to 1. The tier drops from Solid (tier off) to Lean (tier on), so the would-be pick becomes a preview card pick. Line 49.5 unchanged, price -110 to -105. No news found.",
 ('2026-12-05_WakeForest-Miami', 'Moneyline'): "Miami's spread money share rose to 76% on 62% of bets, so money vs tickets now scores with sharp action and PRO systems: signal lead 3 to 4, Solid to Strong. The FG Favorite ML Lead 2+ Strong tier is off (5-2 +1.50u, 7 of 10 graded picks needed, A58), so the preview card pick becomes a would-be pick. News: Malachi Toney \"is a go\" for Miami after missing four games (ESPN Nov 30); DraftKings spread Miami -3 to -3.5, moneyline -166 unchanged.",
 ('2026-12-05_WakeForest-Miami', 'Total'): "Same pick and tier. DraftKings total 58.5 to 57.5, price -105 to -118. No news explains the half point drop.",
 ('2026-12-04_NorthDakotaState-NewMexico', 'Total'): "The Under money share fell to 41% on 32% of bets (morning 46% on 33%), below the money vs tickets bar, so only sharp action is left on the Under and no total rule fits. Line 39.5 unchanged. No quarterback news found; ESPN reported TCU is targeting New Mexico coach Jason Eck (Nov 30).",
 ('2026-12-05_Texas-Georgia', 'Total'): "The Over money share rose to 78% on 67% of bets (morning 75% on 69%), so money vs tickets now scores for the Over and FG One-Signal Total fits (signal lead -1 with sharp action on the Under: Lean, tier on). Line 44.5 unchanged. No injury news found.",
}
def lab(e): return None if not e else f"{e['pick']} {e['price']} ({e['tier']}{', would-be' if e.get('shadow') else ''})"
rep = []
for gp in sorted(PM.glob('games/*.json')):
    gid = gp.stem; g = json.load(open(gp)); a = json.load(open(AM / 'games' / gp.name))
    for k in ('lineups', 'units', 'lineups_note'):
        if k in a: g[k] = a[k]
    for s in ('away', 'home'):
        if a['qbs'][s].get('name') != g['qbs'][s].get('name'): rep.append(f'QB name differs {gid} {s}')
    lh0 = [dict(x, read_at=x.get('read_at', '6:13 AM ESPN pull')) for x in a.get('line_history', [])]
    g['line_history'] = lh0 + [dict(x, read_at='9:14 PM ESPN pull') for x in g['line_history']]
    ph0 = [dict(x, read_at=x.get('read_at', '9:40 AM run')) for x in a.get('pick_history', [])]
    g['pick_history'] = ph0 + [dict(x, read_at='9:35 PM run') for x in g['pick_history']]
    am = {(x['market'], x['rule']): x for x in a.get('pick_history', [])}; pm = {(x['market'], x['rule']): x for x in g['pick_history'][len(ph0):]}
    bym = lambda d: {m: [v for (mm, r), v in d.items() if mm == m] for m in {mm for mm, _ in d}}
    A_, P_ = bym(am), bym(pm)
    ch = list(a.get('changes', []))
    for m in sorted(set(A_) | set(P_)):
        fa = (A_.get(m) or [None])[0]; fp_ = (P_.get(m) or [None])[0]
        if fa and fp_ and (fa['pick'], fa['price'], fa['line'], fa['tier'], fa['rule'], fa['shadow']) == (fp_['pick'], fp_['price'], fp_['line'], fp_['tier'], fp_['rule'], fp_['shadow']): continue
        reason = R.get((gid, m))
        if not reason:
            reason = f"Price or line move only, no news found ({lab(fa)} to {lab(fp_)})."
        ch.append(dict(as_of=AS_OF, read_at='9:35 PM', market=m, **{'from': lab(fa), 'to': lab(fp_)}, line_from=fa and fa['line'], line_to=fp_ and fp_['line'], reason=reason, source=SRC))
        rep.append((gid, m, lab(fa), lab(fp_), reason[:60]))
    g['changes'] = ch
    g['refreshed'] = '2026-11-30 9:35 PM Phoenix preview refresh (lines, splits, sharp report, experts, news, kickoff weather); morning build 9:40 AM'
    json.dump(g, open(gp, 'w'), ensure_ascii=False, indent=1)
# preview docs: change field
for f in sorted(PM.glob('preview/*.json')):
    d = json.load(open(f)); af = AM / 'preview' / f.name
    a = json.load(open(af)) if af.exists() else None
    key = (d['game_id'], d['market'])
    if a is None or (a['pick'], a['price'], a['tier'], a['rule'], bool(a.get('shadow'))) != (d['pick'], d['price'], d['tier'], d['rule'], bool(d.get('shadow'))):
        d['change'] = dict(from_as_of='2026-11-30 9:40 AM', **{'from': (f"{a['pick']} {a['price']} ({a['tier']}{', would-be' if a.get('shadow') else ''})" if a else None)},
                           reason=R.get(key) or 'Price move only, no news found.', source=SRC)
    d['pick_history'] = ([dict(as_of=AS_OF, read_at='9:40 AM run', pick=a['pick'], price=a['price'], line=a['line'], tier=a['tier'], rule=a['rule'], shadow=bool(a.get('shadow')))] if a else []) + \
                        [dict(as_of=AS_OF, read_at='9:35 PM run', pick=d['pick'], price=d['price'], line=d['line'], tier=d['tier'], rule=d['rule'], shadow=bool(d.get('shadow')))]
    d['refreshed'] = '2026-11-30 9:35 PM Phoenix'
    json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
for x in rep: print(x)
