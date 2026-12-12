import json, re, unicodedata
from pathlib import Path
W = Path('/home/claude/season/fbs/dec01p')
def norm(s): return re.sub(r'[^a-z]', '', unicodedata.normalize('NFKD', s).encode('ascii','ignore').decode().lower())
sec = lambda path: [l for l in Path(path).read_text().split('#NCAAF',1)[1].split('\n#',1)[0].splitlines()[1:] if l.strip()]
rots = {}
for it in (W/'rots_nov30.txt').read_text().split(';'):
    it = it.strip()
    if not it: continue
    g, r = it.rsplit(' ', 1); a, h = g.split('@'); rots[int(r)] = (a, h)
# odds api first opens keyed by mascot names
OF = json.load(open(W/'r/odds_first_open.json'))
import pandas as pd
TM = pd.read_csv(W/'repo/teams.csv').drop_duplicates('school')
mas = {f"{r.school} {r.mascot}": r.school for r in TM.itertuples() if isinstance(r.mascot, str)}
ofo = {}
for k, v in OF.items():
    a, h = mas.get(v['away']), mas.get(v['home'])
    if a and h: ofo[(a, h)] = v
import sys; sys.path.insert(0, str(W)); import rules as RU
MS = json.load(open(W/'repo/model_state.json')); LN = pd.read_csv(W/'repo/lines.csv'); LN = LN[(LN.season == 2026) & (LN.week == 14)]
CF = {(r.awayTeam, r.homeTeam): RU.consensus(r.lines, MS['thresholds']['ml_sane']) for r in LN.itertuples()}
rows = sec('/home/claude/season/fbs/dec01p/an/splits_dec01p.txt')
SP, TT, ML, notes, opens_used = [], [], [], [], {}
for l in rows:
    p = l.split('|')
    rotA = int(p[4]); s, m, t, o = p[8], p[9], p[10], p[11]
    if rotA not in rots: notes.append(f'no rot {l}'); continue
    a, h = rots[rotA]
    oh, ot = o[1:].split(',')
    oh = float(oh); ot = float(ot)
    ms = re.match(r'S([+-]?[\d.]+)@([+-]\d+):(\d+)/(\d+)', s)
    mt = re.match(r'T([\d.]+):(\d+)/(\d+)', t)
    mm = re.match(r'M([+-]?\d+)/([+-]?\d+):(\d+)/(\d+)', m)
    # opener sanity vs the DraftKings first open (ESPN)
    f = ofo.get((a, h)); cf = CF.get((a, h), {})
    src_s = src_t = 'Action Network book 30 open'
    if f:
        if f.get('spread_home') is not None and abs(f['spread_home'] - oh) > 2.5:
            c = cf.get('open_h')
            if c is None or abs(f['spread_home'] - c) < abs(oh - c):
                notes.append(f'{a}@{h}: AN spread open {oh:+g} vs DraftKings first open (ESPN) {f["spread_home"]:+g} ({f["day"]}), CFBD open {c}; DraftKings used'); oh = f['spread_home']; src_s = 'The DraftKings first open (ESPN)'
            else: notes.append(f'{a}@{h}: AN spread open {oh:+g} vs DraftKings first open (ESPN) {f["spread_home"]:+g} ({f["day"]}), CFBD open {c}; AN kept (closer to CFBD)')
        if f.get('total') is not None and abs(f['total'] - ot) > 3:
            c = cf.get('tot_open')
            if c is None or abs(f['total'] - c) < abs(ot - c):
                notes.append(f'{a}@{h}: AN total open {ot:g} vs DraftKings first open (ESPN) {f["total"]:g} ({f["day"]}), CFBD open {c}; DraftKings used'); ot = f['total']; src_t = 'The DraftKings first open (ESPN)'
            else: notes.append(f'{a}@{h}: AN total open {ot:g} vs DraftKings first open (ESPN) {f["total"]:g} ({f["day"]}), CFBD open {c}; AN kept (closer to CFBD)')
    opens_used[f'{a}@{h}'] = dict(spread_home=oh, total=ot, src_spread=src_s, src_total=src_t)
    oa = -oh; oas = 'PK' if oa == 0 else f'{oa:+g}'
    if ms and not (ms.group(3) == '0' and ms.group(4) == '0'):
        SP.append(f'{rotA},{oas},{100-int(ms.group(3))}%,{100-int(ms.group(4))}%')
    else: SP.append(f'{rotA},{oas},,')
    if mt and not (mt.group(2) == '0' and mt.group(3) == '0'): TT.append(f'{rotA},{ot:g},{mt.group(2)}%,{mt.group(3)}%')
    else: TT.append(f'{rotA},{ot:g},,')
    if mm and not (mm.group(3) == '0' and mm.group(4) == '0'): ML.append(f'{rotA},{mm.group(1)},{100-int(mm.group(3))}%,{100-int(mm.group(4))}%')
(W/'an_raw.txt').write_text('SPREAD ' + ';'.join(SP) + '\nTOTAL ' + ';'.join(TT) + '\nML ' + ';'.join(ML) + '\n')
json.dump(opens_used, open(W/'r/opens_used.json','w'), indent=1)

rotset=set(rots)
L=[l for l in Path('/home/claude/season/fbs/dec01p/an/sharp_dec01p.txt').read_text().splitlines() if not l.startswith('#')]
outl=[]
for l in L:
    k,v=l.split(' ',1)
    outl.append(k+' '+';'.join(x for x in v.split(';') if int(x.split(':')[0]) in rotset))
(W/'an_sharp.txt').write_text('\n'.join(outl)+'\n')
print('\n'.join(notes)); print(len(SP), len(TT), len(ML))
