"""Read the Odds API files for a card run (Season Cards, Nov 9 2026).

    python3 odds/read.py <sport> <YYYY-MM-DD Phoenix> [out.json]

Writes one entry per game: "<away> @ <home>" with commence time, open and close full game lines (median across books,
moneylines as a decimal odds median), first half or first period lines at the close, and props (open and close lines with
the median price for each side), plus the books used. Team names are The Odds API's full names; each card maps them to its
own codes with its alias table and the tip time. texas222 stays the book of record; these are the consensus open and close.
"""
import csv, glob, gzip, json, statistics as st, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def dec(a): a = float(a); return 1 + a / 100 if a > 0 else 1 + 100 / -a
def amer(d): return round((d - 1) * 100) if d >= 2 else round(-100 / (d - 1))
def med(v): v = [x for x in v if x not in (None, '')]; return st.median(v) if v else None


def main_line(rs):
    """Rows at the line most books post (ties: the one nearest the median), so prices match their line (Nov 12)."""
    pts = [float(r['point']) for r in rs if r['point'] != '']
    if not pts: return None, []
    cnt = defaultdict(int)
    for x in pts: cnt[x] += 1
    m = st.median(pts); top = max(cnt.values())
    pt = min((x for x in cnt if cnt[x] == top), key=lambda x: abs(x - m))
    return pt, [r for r in rs if r['point'] != '' and float(r['point']) == pt]


def load(sport, day):
    rows = []
    for f in sorted(glob.glob(str(ROOT / 'data' / sport / day / '*.csv.gz'))):
        with gzip.open(f, 'rt', newline='') as z: rows += list(csv.DictReader(z))
    return rows


def lines(rs, home, away):
    """Median across books, home side for spreads, over for totals."""
    by = defaultdict(list)
    for r in rs: by[(r['market'], r['outcome'])].append(r)
    out = {}
    for mk in sorted({r['market'] for r in rs}):
        if mk == 'team_totals':   # Nov 12: team totals (outcome Over or Under, team in the player column)
            tt = out.setdefault('team_totals', {})
            for team, side in ((home, 'home'), (away, 'away')):
                pt, ov = main_line([x for x in rs if x['market'] == mk and x['player'] == team and x['outcome'] == 'Over'])
                un = [x for x in rs if x['market'] == mk and x['player'] == team and x['outcome'] == 'Under' and x['point'] != '' and float(x['point']) == pt]
                if ov:
                    tt[side] = dict(line=pt, over_price=amer(st.median([dec(x['price']) for x in ov])),
                                    under_price=(amer(st.median([dec(x['price']) for x in un])) if un else None), books=len({x['book'] for x in ov}))
            continue
        base = mk.split('_')[0]; per = mk[len(base) + 1:] or 'game'
        o = out.setdefault(per, {})
        if base == 'h2h':
            for side, team in (('home', home), ('away', away), ('draw', 'Draw')):
                p = [dec(r['price']) for r in by.get((mk, team), [])]
                if p: o[f'ml_{side}'] = amer(st.median(p))
        elif base == 'spreads':
            pt, hs = main_line(by.get((mk, home), []))
            if hs:
                o['spread_home'] = pt; o['spread_home_price'] = amer(st.median([dec(r['price']) for r in hs]))
                aw = [r for r in by.get((mk, away), []) if r['point'] != '' and float(r['point']) == -pt]
                if aw: o['spread_away_price'] = amer(st.median([dec(r['price']) for r in aw]))
        elif base == 'totals':
            pt, ovs = main_line(by.get((mk, 'Over'), []))
            if ovs:
                o['total'] = pt
                o['over_price'] = amer(st.median([dec(r['price']) for r in ovs]))
                uns = [r for r in by.get((mk, 'Under'), []) if r['point'] != '' and float(r['point']) == pt]
                if uns: o['under_price'] = amer(st.median([dec(r['price']) for r in uns]))
        o['books'] = len({r['book'] for r in rs if r['market'] == mk})
    return out


def props(rs):
    out = defaultdict(dict)
    for (pl, mk), grp in group(rs, lambda r: (r['player'], r['market'])).items():
        pt, ov = main_line([r for r in grp if r['outcome'] == 'Over'])   # Nov 12: the line most books post, prices at that line
        if pt is None: pt, _ = main_line(grp)
        at = [r for r in grp if r['point'] != '' and float(r['point']) == pt] if pt is not None else grp
        e = dict(line=pt, books=len({r['book'] for r in at}))
        for side in ('Over', 'Under'):
            p = [dec(r['price']) for r in at if r['outcome'] == side]
            if p: e[side.lower()] = amer(st.median(p))
        out[pl][mk] = e
    return dict(out)


def group(rs, key):
    g = defaultdict(list)
    for r in rs: g[key(r)].append(r)
    return g


def build(sport, day):
    R = load(sport, day); out = {}; nrows = {}
    for eid, rs in sorted(group(R, lambda r: r['event_id']).items(), key=lambda kv: len(kv[1])):
        h, a = rs[0]['home'], rs[0]['away']; k = f'{a} @ {h}'
        # Dec 19 (B330): the Odds API can list one game under two event ids; keep the event with the most rows
        nrows[k] = len(rs)
        latest = lambda kind: [r for r in rs if r['kind'] == kind and r['snap'] == max((x['snap'] for x in rs if x['kind'] == kind), default='')]
        e = dict(event_id=eid, commence=rs[0]['commence'], away=a, home=h)
        if latest('open'): e['open'] = lines(latest('open'), h, a).get('game')
        if latest('close'): e['close'] = lines(latest('close'), h, a).get('game'); e['close_at'] = latest('close')[0]['snap']
        if latest('now'): e['now'] = lines(latest('now'), h, a).get('game'); e['now_at'] = latest('now')[0]['snap']
        if latest('now_periods'): e['periods_now'] = {p: v for p, v in lines(latest('now_periods'), h, a).items() if p != 'game'}
        if latest('close_periods'): e['periods_close'] = {p: v for p, v in lines(latest('close_periods'), h, a).items() if p != 'game'}
        if latest('props_open'): e['props_open'] = props(latest('props_open'))
        if latest('close_props'): e['props_close'] = props(latest('close_props'))
        if latest('props_now'): e['props_now'] = props(latest('props_now')); e['props_now_at'] = latest('props_now')[0]['snap']   # Nov 14 (B115)
        out[k] = e
    return out


if __name__ == '__main__':
    sport, day = sys.argv[1], sys.argv[2]
    res = build(sport, day)
    if len(sys.argv) > 3: Path(sys.argv[3]).write_text(json.dumps(res, indent=1)); print(f'{len(res)} games -> {sys.argv[3]}')
    else: print(json.dumps(res, indent=1)[:4000])
