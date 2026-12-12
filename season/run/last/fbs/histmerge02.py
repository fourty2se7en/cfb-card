"""Dec 2 preview: carry hub history (line_history, pick_history, changes, lineups) and add Dec 2 entries with change reasons vs the Dec 1 previews."""
import json, glob
from pathlib import Path
W = Path('/home/claude/season/fbs/dec02'); OUT = W / 'out'; HUB = Path('/tmp/hub/sports/fbs')
AS_OF = '2026-12-02'; RA = '10:45 AM run'
SRC = 'Action Network splits and sharp report (Chrome ~10:20 to 10:25 AM Dec 2), ESPN DraftKings lines (8:56 AM pull), ESPN news Dec 2, web search'
OLD = {'2026-12-05_UCLA-Indiana': '2026-12-05_Indiana-UCLA'}
R = {
 ('2026-12-04_JacksonvilleState-Liberty', 'Total'): "Same pick, rule and tier (would-be, Two-Signal Solid tier off). DraftKings total 51.5 to 50.5 at -118. Over money share fell to 54% on 41% of bets (63% on 30% Dec 1), still enough for money vs tickets. No news found; 87% rain forecast in Lynchburg (light, calm wind).",
 ('2026-12-04_LouisianaTech-GeorgiaSouthern', 'Moneyline'): "New would-be fit: Action Network now posts spread ticket splits for this game (blank Dec 1). Louisiana Tech has 39% of spread tickets while the line moved from +3.5 (Action Network book 30 open) to +2.5, which scores reverse line movement for Louisiana Tech. FG Underdog ML Line Move Solid tier is off, so it is a would-be pick. No injury news found; this is a rematch of Georgia Southern's 41-3 win Nov 28.",
 ('2026-12-04_LouisianaTech-GeorgiaSouthern', 'Spread'): "New would-be fit: Action Network now posts spread ticket splits for this game (blank Dec 1). Louisiana Tech has 39% of spread tickets while the line moved from +3.5 to +2.5 (reverse line movement). FG Underdog Spread Line Move Solid tier is off, so it is a would-be pick. No injury news found.",
 ('2026-12-04_LouisianaTech-GeorgiaSouthern', 'Total'): "Sharp action flipped from the Over to the Under on the Action Network total report, so the Over's signal lead fell from 3 to -1: FG Two-Signal Total no longer fits and FG One-Signal Total Lean (tier on) does on Over money 65% on 45% of bets. The would-be pick becomes a preview card pick. Line 52.5 unchanged. No news found.",
 ('2026-12-04_NorthDakotaState-NewMexico', 'Total'): "Back as a would-be fit: big money joined sharp action on the Under and the Under money share is 51% on 32% of bets (41% on 32% Dec 1), so money vs tickets scores again. FG Two-Signal Total Strong tier is off. Line 39.5 unchanged. News: ESPN reported Dec 1 that Jason Eck reached a deal to become TCU coach; no report on whether he coaches this game.",
 ('2026-12-04_SanDiegoState-BoiseState', 'Total'): "Sharp action joined big money on the Under, so FG Two-Signal Total now fits (signal lead 3, Solid) instead of FG One-Signal Total Lean. The Two-Signal Solid tier is off, so the preview card pick becomes a would-be pick. Line 57.5 unchanged. No news found; cold and gusty forecast in Boise (38°F, gusts near 30 mph).",
 ('2026-12-04_TexasTech-Utah', 'Total'): "New would-be fit: the Over money share rose to 60% on 39% of bets (42% on 39% Dec 1) and big money joined sharp action on the Over, so FG Two-Signal Total fits (Solid, tier off). DraftKings total 61.5 unchanged since Nov 30 (opened 59.5 at Action Network book 30). No news found; indoor at AT&T Stadium.",
 ('2026-12-05_NorthTexas-UTSA', 'Total'): "Same pick, rule and tier (would-be). Price -108 to -115 at 54.5. No news found.",
 ('2026-12-05_UCLA-Indiana', 'Spread'): "New would-be fit: UCLA's spread money share jumped to 83% on 49% of bets (13% on 47% Dec 1) and sharp action moved to UCLA, adding to the last season signal (UCLA 3-9 vs Indiana 13-0 last year). FG Underdog Spread Last Season Only Solid tier is off. DraftKings Indiana -13.5 to -14. Big money and PRO systems stay on Indiana. News: UCLA extended coach Bob Chesney (ESPN Dec 1); no injury news found. Sources now list UCLA as away (game id changed from 2026-12-05_Indiana-UCLA).",
 ('2026-12-05_UCLA-Indiana', 'Total'): "New would-be fit: the Under now has 44% of the money on 30% of bets with sharp action, so money vs tickets scores with sharp action and FG Two-Signal Total fits (Solid, tier off). DraftKings 38.5 unchanged (39.5 Action Network open). No news found; indoor at Lucas Oil Stadium.",
 ('2026-12-05_WakeForest-Miami', 'Moneyline'): "Sharp action on Miami dropped off the spread report (big money and PRO systems remain), so the signal lead fell from 4 to 3: Strong to Solid. The FG Favorite ML Lead 2+ Solid tier is on, so the would-be pick is a preview card pick again. Moneyline -166 unchanged. News: Malachi Toney returns for Miami (ESPN Nov 30).",
 ('2026-12-05_WakeForest-Miami', 'Total'): "Sharp action left the Over on the total report (big money remains), so FG Two-Signal Total no longer fits; FG One-Signal Total Lean (tier on) fits on Over money 58% on 40% of bets. The would-be pick becomes a preview card pick. DraftKings total 57.5 to 56.5 (-118 to -115); no news found for the drop.",
}
def P(x):
    try: x = int(float(x)); return f'+{x}' if x > 0 else str(x)
    except Exception: return x
def lab(e): return None if not e else f"{e['pick']} {P(e['price'])} ({e['tier']}{', would-be' if e.get('shadow') else ''})"
prev = {}
for f in glob.glob(str(HUB / 'preview/2026-12-01_*.json')):
    d = json.load(open(f)); gid = {v: k for k, v in OLD.items()}.get(d['game_id'], d['game_id'])
    prev.setdefault((gid, d['market']), []).append(d)
def primary(ds):
    if not ds: return None
    o = {'Strong': 3, 'Solid': 2, 'Lean': 1}
    return sorted(ds, key=lambda d: (not d.get('shadow'), o[d['tier']]), reverse=True)[0]
rep = []
for gp in sorted((OUT / 'games').glob('*.json')):
    gid = gp.stem; g = json.load(open(gp))
    h = json.load(open(HUB / 'games' / f"{OLD.get(gid, gid)}.json"))
    flip = gid in OLD
    for k in ('lineups', 'units', 'lineups_note'):
        if k in h:
            v = h[k]
            if flip and isinstance(v, dict) and set(v) >= {'away', 'home'}: v = dict(v, away=v['home'], home=v['away'])
            g[k] = v
    lh = [x for x in h.get('line_history', [])]
    if flip:
        lh = [dict(x, ml_away=x.get('ml_home'), ml_home=x.get('ml_away'), note='Recorded as Indiana @ UCLA; moneylines turned to UCLA away.') for x in lh]
    g['line_history'] = lh + [dict(x, read_at='8:56 AM ESPN pull') for x in g['line_history']]
    ph = list(h.get('pick_history', []))
    for (pg, m), ds in prev.items():
        if pg == gid:
            for d in ds: ph.append(dict(as_of='2026-12-01', read_at='10:50 AM scheduled preview', market=m, pick=d['pick'], price=P(d['price']), line=d.get('line'), tier=d['tier'], rule=d['rule'], shadow=bool(d.get('shadow'))))
    new_ph = [dict(x, read_at=RA) for x in g['pick_history']]
    g['pick_history'] = ph + new_ph
    ch = list(h.get('changes', []))
    mk = {x['market'] for x in new_ph} | {m for (pg, m) in prev if pg == gid}
    for m in sorted(mk):
        a = primary(prev.get((gid, m), [])); b = [x for x in new_ph if x['market'] == m]
        b = sorted(b, key=lambda x: (not x['shadow'], {'Strong': 3, 'Solid': 2, 'Lean': 1}[x['tier']]), reverse=True)[0] if b else None
        if a and b and (a['pick'], P(a['price']), a['tier'], a['rule'], bool(a.get('shadow'))) == (b['pick'], P(b['price']), b['tier'], b['rule'], b['shadow']): continue
        reason = R.get((gid, m)) or f"Price or line move only, no news found ({lab(a)} to {lab(b)})."
        ch.append(dict(as_of=AS_OF, read_at='10:45 AM', market=m, **{'from': lab(a), 'to': lab(b)}, line_from=a and a.get('line'), line_to=b and b['line'], reason=reason, source=SRC))
        rep.append((gid, m, lab(a), lab(b)))
    if flip: ch.append(dict(as_of=AS_OF, read_at='10:45 AM', market='Game', **{'from': 'Indiana @ UCLA', 'to': 'UCLA @ Indiana'}, reason='Action Network, ESPN and CFBD now list UCLA as the away team and Indiana as home (neutral site, Lucas Oil Stadium). The game doc id changes from 2026-12-05_Indiana-UCLA to 2026-12-05_UCLA-Indiana.', source='ESPN scoreboard, CFBD games.csv, Action Network (Dec 2)'))
    g['changes'] = ch
    g['refreshed'] = '2026-12-02 10:45 AM Phoenix preview (lines, splits, sharp report, experts, news, kickoff weather)'
    json.dump(g, open(gp, 'w'), ensure_ascii=False, indent=1)
for f in sorted((OUT / 'preview').glob('*.json')):
    d = json.load(open(f)); a = primary(prev.get((d['game_id'], d['market']), []))
    same = a and (a['pick'], P(a['price']), a['tier'], a['rule'], bool(a.get('shadow'))) == (d['pick'], P(d['price']), d['tier'], d['rule'], bool(d.get('shadow')))
    if not same:
        d['change'] = dict(from_as_of='2026-12-01', **{'from': lab(a)}, reason=R.get((d['game_id'], d['market'])) or 'Price move only, no news found.', source=SRC)
    hist = [dict(as_of=x['as_of'], read_at=x.get('read_at'), pick=x['pick'], price=x['price'], line=x.get('line'), tier=x['tier'], rule=x['rule'], shadow=x['shadow']) for x in json.load(open(OUT / 'games' / f"{d['game_id']}.json"))['pick_history'] if x['market'] == d['market'] and x['as_of'] < AS_OF]
    d['pick_history'] = hist + [dict(as_of=AS_OF, read_at=RA, pick=d['pick'], price=d['price'], line=d['line'], tier=d['tier'], rule=d['rule'], shadow=bool(d.get('shadow')))]
    d['refreshed'] = '2026-12-02 10:45 AM Phoenix'
    json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
for x in rep: print(x)
