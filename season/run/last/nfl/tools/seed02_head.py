"""Dec 2 preview (Week 13, built Wed Dec 2 ~10:20 AM to 12 PM Phoenix): second preview of Week 13, change entries against the Dec 1 as_of.
Writes out/preview/*.json (for writeups.py) and out/games/*.json with move_why, news, weather, rain_impact, backup QB notes."""
import json, glob, os, re, gzip
W = '/home/claude/season/nfl/dec02'; os.chdir(W)
SRC = 'ESPN DraftKings line (credit pause, one book)'
PULL = '2026-12-02 ~10:35 AM Phoenix'
NAME = {'KC':'Kansas City','LA':'the Rams','DET':'Detroit','ATL':'Atlanta','JAX':'Jacksonville','CHI':'Chicago','CIN':'Cincinnati','CLE':'Cleveland',
        'WAS':'Washington','TEN':'Tennessee','GB':'Green Bay','NO':'New Orleans','SF':'San Francisco','NYG':'the Giants','MIA':'Miami','DEN':'Denver',
        'PHI':'Philadelphia','ARI':'Arizona','BUF':'Buffalo','NE':'New England','HOU':'Houston','PIT':'Pittsburgh','DAL':'Dallas','SEA':'Seattle',
        'LAC':'the Chargers','TB':'Tampa Bay','CAR':'Carolina','MIN':'Minnesota'}
def dd(s):
    if isinstance(s, str):
        for a in ('so this is a would-be pick only', 'so this would be a would-be pick only'):
            while f', {a}, {a}' in s: s = s.replace(f', {a}, {a}', f', {a}')
        s = s.replace('official Week 11 report not out yet', 'Week 13 practice reports not out yet')
        return s.replace('The Odds API median of books', SRC).replace('Odds API median of books', SRC)
    if isinstance(s, dict): return {k: dd(v) for k, v in s.items()}
    if isinstance(s, list): return [dd(v) for v in s]
    return s
def cx(L):
    out = []
    for e in L or []:
        e = {k: e.get(k) for k in ('name','platform','pick','market','side','price','record','card_record','url','list_url') if e.get(k) is not None}
        e['pulled_at'] = PULL; out.append(e)
    return out
DK = {r.split()[1]: r.split() for r in open('dk_today.txt').read().splitlines()[1].split(';')}
AN = {}
for l in open('/home/claude/an/splits_nfl_dec02.txt'):
    f = l.strip().split('|')
    if len(f) < 12 or f[-1] != 'scheduled': continue
    a, h = {'JAC':'JAX'}.get(f[0], f[0]), {'JAC':'JAX'}.get(f[1], f[1])
    sp = re.match(r'S([-+]?[\d.]+)@[-+]\d+:(\d+)/(\d+)', f[7]); to = re.match(r'T([\d.]+):(\d+)/(\d+)', f[9]); op = f[10][1:].split(',')
    AN[f'{a}@{h}'] = dict(hb=int(sp[2]), hm=int(sp[3]), ob=int(to[2]), om=int(to[3]), open_h=float(op[0]), open_t=float(op[1]), nb=int(f[6]))
SH = {}; sec = None
for l in open('/home/claude/an/sharp_nfl_dec02.txt'):
    if l.startswith('## '): sec = l.split()[-1]; continue
    m = re.match(r'(\w+)@(\w+) SA(\d\d) BM(\d\d) PS(\d\d) MP(\d\d) TE(\d\d)', l)
    if m: SH[(sec, f'{m[1]}@{m[2]}')] = m.groups()[2:]
LAB = ['sharp action','big money','PRO systems','the model projection tag','top experts']
def sharp(sec, k, a, b):
    c = SH.get((sec, k)); o = []
    if not c: return ''
    for side, nm in ((0, a), (1, b)):
        t = [LAB[i] for i in range(5) if c[i][side] == '1']
        if t: o.append((', '.join(t[:-1]) + ' and ' + t[-1] if len(t) > 1 else t[0]) + ' on ' + nm)
    return ('The Action Network sharp report shows ' + '; '.join(o) + '.') if o else 'The Action Network sharp report shows no tags on either side yet.'
def fs(x): x = float(x); return 'pick' if x == 0 else (f'+{x:g}' if x > 0 else f'{x:g}')
def fav(k, hs):
    a, h = k.split('@'); hs = float(hs)
    return (h, hs) if hs <= 0 else (a, -hs)
def spread_s(k):
    a, h = k.split('@'); d = DK[k]; x = AN[k]
    t1, v1 = fav(k, d[3]); ta, va = fav(k, x['open_h'])
    if d[2] in ('None', ''):
        s = f"The Action Network lookahead opened {NAME[ta]} {fs(va)} and DraftKings has {NAME[t1]} {fs(v1)} now"
    else:
        t0, v0 = fav(k, d[2]); agree = float(d[2]) == x['open_h']
        s = f"DraftKings opened {NAME[t0]} {fs(v0)} ({'the Action Network lookahead agrees' if agree else 'Action Network opened ' + NAME[ta] + ' ' + fs(va)}) and has {NAME[t1]} {fs(v1)} now"
    hb, hm = x['hb'], x['hm']
    s += f". Splits ({x['nb']:,} bets): {100-hb}% of spread tickets and {100-hm}% of the money on {NAME[a]}, {hb}% and {hm}% on {NAME[h]}. " + sharp('SPREAD', k, NAME[a], NAME[h])
    return s
def total_s(k):
    d = DK[k]; x = AN[k]
    if d[4] in ('None', ''): s = f"The Action Network lookahead total opened {x['open_t']:g}; DraftKings (via Action Network) is {d[5]} now"
    else:
        agree = float(d[4]) == x['open_t']
        s = f"The total opened {d[4]} at DraftKings ({'Action Network agrees' if agree else 'Action Network opened ' + format(x['open_t'], 'g')}) and is {d[5]} now"
    s += f". Splits: {x['ob']}% of tickets and {x['om']}% of the money on the Over. " + sharp('TOTAL', k, 'the Over', 'the Under')
    return s
MKT = "a web search found no 2026 report behind it, so it reads as market driven (the opener is a lookahead line posted weeks ago)."
