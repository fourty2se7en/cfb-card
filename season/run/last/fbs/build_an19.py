"""Dec 16 game day: an_raw.txt, an_sharp.txt and r/opens_used.json from the Chrome reads (an/splits_dec19.txt, an/sharp_dec19.txt).
Card orientation follows ESPN (B315): South Alabama @ Fresno State. Action Network lists FRES away (rot 287) vs USA (288), so rot 287 is flipped:
spread open and ML take the AN home side, ticket and money % become 100 - x, sharp codes a<->h on SPREAD and ML (TOTAL unchanged).
Usage: python3 r/build_an15.py [splits file] [sharp file]"""
import json, re, sys
from pathlib import Path
W = Path('/home/claude/season/fbs/dec19')
SPL = Path(sys.argv[1]) if len(sys.argv) > 1 else W / 'an/splits_dec19.txt'
SHP = Path(sys.argv[2]) if len(sys.argv) > 2 else W / 'an/sharp_dec19.txt'
FLIP = set()
rots = {}
for it in (W / 'rots_dec19.txt').read_text().split(';'):
    it = it.strip()
    if it: g, r = it.rsplit(' ', 1); a, h = g.split('@'); rots[int(r)] = (a.strip(), h.strip())
OF = json.load(open(W / 'r/odds_first_open19.json'))
ofo = {}
for v in OF.values():
    nm = lambda s: {'Boise State Broncos':'Boise State','Texas Longhorns':'Texas','Texas Tech Red Raiders':'Texas Tech','Miami Hurricanes':'Miami','Iowa Hawkeyes':'Iowa','Tennessee Volunteers':'Tennessee'}[s]
    a, h, sh = nm(v['away']), nm(v['home']), v['spread_home']
    if (a, h) not in [x for x in rots.values()]: a, h, sh = h, a, (-sh if sh is not None else None)
    ofo[(a, h)] = dict(spread_home=sh, total=v['total'], day=v['day'])
rows = [l for l in SPL.read_text().split('#NCAAF', 1)[1].split('\n#', 1)[0].splitlines()[1:] if l.strip()]
SP, TT, ML, notes, opens = [], [], [], [], {}
pc = lambda x: f'{x}%'
for l in rows:
    p = l.split('|'); rotA = int(p[4])
    if rotA not in rots: notes.append(f'not on card: {l[:40]}'); continue
    a, h = rots[rotA]; fl = rotA in FLIP
    s, m, t, o = p[8], p[9], p[10], p[11]
    o_home, o_tot = [float(x) for x in o[1:].split(',')]          # AN home open, AN total open
    ms = re.match(r'S([+-]?[\d.]+)@([+-]\d+):(\d+)/(\d+)', s)
    mt = re.match(r'T([\d.]+):(\d+)/(\d+)', t)
    mm = re.match(r'M([+-]?\d+)/([+-]?\d+):(\d+)/(\d+)', m)
    away_open = o_home if fl else -o_home                           # card away open
    home_open = -away_open
    f = ofo.get((a, h), {})
    if f.get('spread_home') is not None and abs(f['spread_home'] - home_open) > 2.5:
        notes.append(f'B214 {a}@{h}: AN book 30 open {h} {home_open:+g} vs Odds API first read {h} {f["spread_home"]:+g} ({f["day"]}); AN kept when an expert pick line of the opening week confirms it, else use the Odds API first read')
    if f.get('total') is not None and abs(f['total'] - o_tot) > 3: notes.append(f'B214 {a}@{h}: AN total open {o_tot:g} vs Odds API first read {f["total"]:g}')
    opens[f'{a}@{h}'] = dict(spread_home=home_open, total=o_tot, src_spread='Action Network book 30 open', src_total='Action Network book 30 open',
                             odds_api_first=f)
    oas = 'PK' if away_open == 0 else f'{away_open:+g}'
    if ms and not (ms.group(3) == '0' and ms.group(4) == '0'):
        tk, mn = 100 - int(ms.group(3)), 100 - int(ms.group(4))   # Dec 19: splits file holds HOME %, an_raw needs AWAY %
        if fl: tk, mn = 100 - tk, 100 - mn
        SP.append(f'{rotA},{oas},{pc(tk)},{pc(mn)}')
    else: SP.append(f'{rotA},{oas},,')
    if mt and not (mt.group(2) == '0' and mt.group(3) == '0'): TT.append(f'{rotA},{o_tot:g},{mt.group(2)}%,{mt.group(3)}%')
    else: TT.append(f'{rotA},{o_tot:g},,')
    if mm and not (mm.group(3) == '0' and mm.group(4) == '0'):
        pr, tk, mn = mm.group(1), 100 - int(mm.group(3)), 100 - int(mm.group(4))   # HOME % -> AWAY %
        if fl: pr, tk, mn = mm.group(2), 100 - tk, 100 - mn
        ML.append(f'{rotA},{pr},{pc(tk)},{pc(mn)}')
    else: ML.append(f'{rotA},,,')
(W / 'an_raw.txt').write_text('SPREAD ' + ';'.join(SP) + '\nTOTAL ' + ';'.join(TT) + '\nML ' + ';'.join(ML) + '\n')
json.dump(opens, open(W / 'r/opens_used.json', 'w'), indent=1)
out = []
for l in [x for x in SHP.read_text().splitlines() if x.strip() and not x.startswith('#')]:
    k, v = (l.split(' ', 1) + [''])[:2]; items = []
    for x in v.split(';'):
        if not x.strip(): continue
        r_, codes = x.split(':', 1); r_ = int(r_)
        if r_ not in rots: continue
        if r_ in FLIP and k in ('SPREAD', 'ML'):
            codes = '+'.join(c[:-1] + {'a': 'h', 'h': 'a'}[c[-1]] for c in codes.split('+') if c)
        items.append(f'{r_}:{codes}')
    for r_ in rots:
        if not any(i.startswith(f'{r_}:') for i in items): items.append(f'{r_}:')
    out.append(k + ' ' + ';'.join(items))
(W / 'an_sharp.txt').write_text('\n'.join(out) + '\n')
print('\n'.join(notes)); print((W / 'an_raw.txt').read_text()); print((W / 'an_sharp.txt').read_text())
