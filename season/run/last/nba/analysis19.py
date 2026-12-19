"""Dec 19: NFL style Full analysis for every NBA game doc (rundec19_common: picks.side.analysis and picks.total.analysis as full
paragraphs: key players and who is out, model vs line, recent form, why the line moved, splits and sharp report).
Also enriches game doc injuries with season averages (points, rebounds, assists), games missed and the official status.
Run after fix16.py / writeups and after move_why is merged:  python3 w/analysis16.py <final dir> [facts json]"""
import json, glob, os, sys, re
F = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/season/nba/dec19/run/final/'
FACTS = json.load(open(sys.argv[2] if len(sys.argv) > 2 else '/home/claude/season/nba/dec19/w/facts19.json'))
PL, MISS = FACTS['players'], FACTS.get('missed', {})
INJTXT = {i['player']: i for i in FACTS['injuries']}
import sys as _s; _s.path.insert(0,'/home/claude/season/nba/dec19')
from teams import FULL as _F
NICK = {k: ' '.join(v.split()[:-1]) if not v.endswith('Trail Blazers') else 'Portland' for k, v in _F.items()}
# key players to name when healthy (top minutes, 20+ ppg or 28+ mpg)
def avg(t, n):
    return PL.get(f'{t}|{n}')
def statline(q, reb=True, ast=True):
    s = f"{q['ppg']:g} points"
    if reb: s += f", {q['rpg']:g} rebounds"
    if ast: s += f", {q['apg']:g} assists"
    return s
def status_word(st, short):
    s = (short or '').lower()
    if 'doubtful' in s: return 'Doubtful'
    if 'questionable' in s: return 'Questionable'
    if 'probable' in s: return 'Probable'
    if st == 'Day-To-Day': return 'Day to day'
    return st or 'Out'
def missed_txt(t, n):
    m = MISS.get(f'{t}|{n}')
    if not m: return ''
    if m['last'] is None: return 'has not played this season'
    if m['missed'] == 0: return 'played the last game'
    return f"missed the last {m['missed']} game{'s' if m['missed'] != 1 else ''}"
def stars(t, k=3):
    L = [(n.split('|', 1)[1], q) for n, q in PL.items() if n.startswith(t + '|') and q['gp'] >= 5]
    L.sort(key=lambda x: -(x[1]['ppg'] + 0.5 * x[1]['mpg']))
    return L[:k]
def ld(f):
    d = json.load(open(f)); return d, d.get('data', d)
def pct(x): return f"{x}%"

for f in sorted(glob.glob(os.path.join(F, 'sports_nba_games__*.json'))):
    d, g = ld(f)
    a, h = g['away']['code'], g['home']['code']
    an, hn = NICK.get(a, g['away'].get('short', a)), NICK.get(h, g['home'].get('short', h))
    inj = g.get('injuries', [])
    out_by = {a: [], h: []}; q_by = {a: [], h: []}
    for i in inj:
        t, n = i['team'], i['player']
        it = INJTXT.get(n, {})
        st = status_word(i.get('status'), it.get('short'))
        q = avg(t, n); mt = missed_txt(t, n)
        bits = [i.get('note') or '']
        if q: bits.append(f"{statline(q)} in {q['gp']} games ({q['mpg']:g} minutes)")
        if mt: bits.append(mt)
        i['status_detail'] = st
        if q: i['season'] = dict(gp=q['gp'], mpg=q['mpg'], pts=q['ppg'], reb=q['rpg'], ast=q['apg'])
        if MISS.get(f'{t}|{n}'): i['games_missed'] = MISS[f'{t}|{n}']['missed']
        i['detail'] = ' · '.join(b for b in bits if b)
        if it.get('short'): i['report'] = it['short']
        ent = (n, q, mt, i.get('note') or '', st)
        (q_by if st in ('Questionable', 'Day to day', 'Probable') else out_by)[t].append(ent)
    M = g.get('model', {}); L = g.get('lines', {})
    sp = L.get('spread', {}); tot = L.get('total', {})
    sp_home = (sp.get('home') or '').split()[0] if sp.get('home') else None
    tot_line = (tot.get('over') or '').split()[0] if tot.get('over') else None
    T = g.get('trends', {})
    def form(t, code):
        tr = T.get(t, {}); hs = (tr.get('history') or {}).get('season', {})
        l5 = tr.get('last5') or []
        w5 = sum(1 for x in l5 if x == 'W')
        s = f"{NICK.get(code, code)} is {hs.get('record', '?')} ({hs.get('home_away', '')}), {w5}-{len(l5) - w5} in its last five ({tr.get('streak', '')}), scoring {tr.get('pf')} and allowing {tr.get('pa')} per game"
        if hs.get('ats'): s += f"; {hs['ats']} against the spread and {hs.get('ou', '?')} to the over this season"
        return s + '.'
    def who(t):
        parts = []
        S = stars(t)
        outn = {x[0] for x in out_by[t]} | {x[0] for x in q_by[t]}
        healthy = [(n, q) for n, q in S if n not in outn]
        if healthy:
            parts.append(f"{NICK.get(t, t)} runs through " + ', '.join(f"{n} ({statline(q)})" for n, q in healthy[:2]) + '.')
        big_out = [x for x in out_by[t] if x[1] and x[1]['mpg'] >= 15]
        if big_out:
            parts.append(f"{NICK.get(t, t)} is without " + '; '.join(f"{n} ({x3.lower()}, {statline(q)}, {mt})" for n, q, mt, x3, st in big_out) + '.')
        for n, q, mt, x3, st in q_by[t]:
            if q: parts.append(f"{n} ({x3.lower()}, {statline(q)}) is {st.lower()}, {mt}.")
        return ' '.join(parts)
    adj = [x for x in M.get('adjustments', []) if x.get('effect')]
    adj_txt = ' '.join(f"Our model takes {x['effect'].split()[0].lstrip('-')} points off {NICK.get(x['team'], x['team'])} for the absences." for x in adj if x['effect'].startswith('-') and x['effect'] != '-0.0 pts margin')
    rest = []
    for side, t in (('away', a), ('home', h)):
        tr = T.get(side, {})
        if tr.get('back_to_back'): rest.append(f"{NICK.get(t, t)} is on the second night of a back-to-back")
        elif tr.get('rest_days') is not None: rest.append(f"{NICK.get(t, t)} has {tr['rest_days']} day{'s' if tr['rest_days'] != 1 else ''} of rest")
    rest_txt = (' and '.join(rest) + '.') if rest else ''
    spl = {s['market']: s for s in g.get('splits', [])}
    def split_txt(mk, an_lbl, hn_lbl):
        s = spl.get(mk)
        if not s: return ''
        x, y = s['away_or_over'], s['home_or_under']
        out = f"{mk} splits: {x['tickets']}% of tickets and {x['money']}% of the money on {an_lbl}, {y['tickets']}% and {y['money']}% on {hn_lbl}."
        tags = [(an_lbl, t) for t in x.get('tags', [])] + [(hn_lbl, t) for t in y.get('tags', [])]
        if tags: out += ' The Action Network sharp report shows ' + '; '.join(f"{t.lower()} on {lbl}" for lbl, t in tags) + '.'
        else: out += ' The Action Network sharp report shows no signal in this market.'
        return out
    mw = g.get('move_why') or {}
    moves = ' '.join(g.get('moves', []))
    P = g.get('picks', {})
    for slot in ('side', 'total'):
        v = P.get(slot) or {}
        if slot == 'side':
            parts = [who(a), who(h), adj_txt,
                     f"Our model projects {an} by {abs(float(M['our_spread'].split()[-1])):g}" if M.get('our_spread', '').startswith(a) else
                     f"Our model has {M.get('our_spread', '')}",
                     ]
            parts[-1] += f" against {h} {sp_home} at the Odds API median of books, with {hn} winning {M.get('win_pct_home')}% of the time (Sportradar {M.get('sportradar_home_win')}%)." if sp_home else '.'
            parts += [form('away', a), form('home', h), rest_txt, mw.get('spread') or moves, split_txt('Spread', an, hn), split_txt('Moneyline', an, hn)]
        else:
            ta, th = T.get('away', {}), T.get('home', {})
            parts = [f"Our model total is {M.get('our_total')} against {tot_line} at the Odds API median of books (over {M.get('over_pct')}% in our numbers).",
                     f"Last five game totals: {an} {', '.join(map(str, ta.get('last5_totals') or []))}; {hn} {', '.join(map(str, th.get('last5_totals') or []))}.",
                     f"{an} is {((ta.get('history') or {}).get('season') or {}).get('ou', '?')} to the over and {hn} {((th.get('history') or {}).get('season') or {}).get('ou', '?')}; {an} scores {ta.get('pf')} and allows {ta.get('pa')}, {hn} scores {th.get('pf')} and allows {th.get('pa')}.",
                     ' '.join(f"{NICK.get(t, t)} is without " + ', '.join(f"{n} ({q['ppg']:g} points)" for n, q, mt, x3, st in out_by[t] if q and q['mpg'] >= 15) + '.' for t in (a, h) if any(q and q['mpg'] >= 15 for n, q, mt, x3, st in out_by[t])),
                     rest_txt, mw.get('total') or '', split_txt('Total', 'the Over', 'the Under')]
        verdict = ''
        if v.get('pick'):
            verdict = f"Card pick: {v['pick']} ({v['price']:+d}), {v.get('rule_label')}, {v.get('tier')} tier."
        elif v.get('none'):
            verdict = v['none']
        txt = ' '.join(p.strip() for p in parts + [verdict] if p and p.strip())
        txt = re.sub(r'\s+', ' ', txt).replace(' .', '.')
        v['analysis'] = txt
        P[slot] = v
    g['picks'] = P
    json.dump(d, open(f, 'w'), indent=1)
    print(os.path.basename(f), len(P['side']['analysis']), len(P['total']['analysis']))
