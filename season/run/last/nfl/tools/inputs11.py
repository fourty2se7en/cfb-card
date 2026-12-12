"""Dec 11 NFL inputs (Week 14 Friday preview refresh, Sunday and MNF). The Odds API has no NFL read covering the Sunday games since the
Dec 7 open read (its now pulls cover games within about 30 hours), so NOW = DraftKings via ESPN (site scoreboard read in Chrome ~1:05 PM
Phoenix Dec 11, checked against the moneyline and the Action Network book 15 line). OPEN = DraftKings opener (same feed; equals the Dec 8 opens).
an_rots/an_raw/an_sharp from the Dec 11 Chrome reads. t222.txt rows keep the Dec 8 kickoff times and rotations."""
import json, re
W = '/home/claude/season/nfl/dec11'
WK = 14
AL = {'WSH': 'WAS', 'LAR': 'LA', 'JAC': 'JAX'}
fm = lambda x: f'+{x:g}' if x > 0 else f'{x:g}'
sg = lambda x: str(x) if str(x).startswith(('+', '-')) else f'+{x}'
DK = {}
for r in open('/home/claude/an/espn_dk_nfl_dec11.txt').read().splitlines()[1].split(';'):
    f = r.split(); a, h = f[0].split('@'); k = f'{AL.get(a, a)}@{AL.get(h, h)}'
    DK[k] = dict(ho=float(f[1]), hn=float(f[2]), hp=f[3], ap=f[4], to=f[5][1:], tn=f[6][1:], op=f[7], up=f[8], moa=f[9], moh=f[10], mna=f[11], mnh=f[12])
txt = open('/home/claude/an/splits_nfl_dec11.txt').read().split('## nfl', 1)[1]
games = [l.split('|') for l in txt.splitlines() if l.strip() and l.split('|')[-1].strip() == 'scheduled']
rows, S, T, M, Rr = [], [], [], [], []
for f in games:
    a, h, ra = AL.get(f[0], f[0]), AL.get(f[1], f[1]), f[3]; k = f'{a}@{h}'
    Rr.append(f'{k} {ra}'); d = DK[k]
    # sanity: favorite by spread = favorite by moneyline; AN book 15 home spread within 1.5
    an_hs = float(re.match(r'S([-+]?[\d.]+)', f[7])[1])
    assert (d['hn'] < 0) == (int(d['mnh']) < 0) or d['hn'] == 0, k
    if abs(an_hs - d['hn']) > 1.5: print('CHECK', k, 'DK', d['hn'], 'AN', an_hs)
    rows.append(' '.join(str(v) for v in [WK, k, fm(d['ho']), fm(d['hn']), d['to'], d['tn'], d['moa'], d['moh'], d['mna'], d['mnh'], d['ap'], d['hp'], d['op'], d['up']]))
    sp = re.match(r'S([-+]?[\d.]+)@[-+]\d+:(\d+)/(\d+)', f[7]); ml = re.match(r'M([-+]?\d+)/([-+]?\d+):(\d+)/(\d+)', f[8]); to = re.match(r'T([\d.]+):(\d+)/(\d+)', f[9])
    op = f[10][1:].split(','); ohs = float(op[0]); ot = op[1]
    hb, hm = int(sp[2]), int(sp[3]); S.append(f'{ra},{fm(-ohs)},{fm(ohs)},{100-hb}%,{hb}%,{100-hm}%,{hm}%')
    ob, om = int(to[2]), int(to[3]); T.append(f'{ra},o{ot},u{ot},{ob}%,{100-ob}%,{om}%,{100-om}%')
    mb, mm = int(ml[3]), int(ml[4])
    M.append(f"{ra},{d['moa']},{d['moh']},{100-mb}%,{mb}%,{100-mm}%,{mm}%")
open(f'{W}/dk_today.txt', 'w').write('# OPEN = DraftKings opener via ESPN; NOW = DraftKings via ESPN (site scoreboard read in Chrome ~1:05 PM Phoenix Dec 11; The Odds API has no NFL read covering the Sunday and Monday games since Dec 7). week AWAY@HOME home_open_spread home_now_spread open_total now_total open_ml_a open_ml_h now_ml_a now_ml_h sp_price_a sp_price_h over under\n' + ';'.join(rows) + '\n')
open(f'{W}/an_rots.txt', 'w').write(';'.join(Rr))
open(f'{W}/an_raw.txt', 'w').write('# Action Network public betting API (book 15 consensus), Week 14 read Fri Dec 11 ~12:45 PM Phoenix via Chrome (own tab). rot,openA,openH,bets A,bets H,money A,money H. Spread open = AN open (book 30); ML open columns are the DraftKings opening moneylines via ESPN.\n'
    + 'SPREAD ' + ';'.join(S) + '\nTOTAL ' + ';'.join(T) + '\nML ' + ';'.join(M) + '\n')
json.dump(dict(_about='No first half or quarter lines: The Odds API has no NFL read covering Week 14 Sunday and Monday since Dec 7 (no periods then), and DraftKings via ESPN posts full game lines only.', games={}), open(f'{W}/t222_periods.json', 'w'), indent=1)
json.dump(dict(_about='No team totals read (see t222_periods.json).', games={}, src={}), open(f'{W}/team_totals.json', 'w'), indent=1)
rot = {x.split()[0]: x.split()[1] for x in Rr}
sh = open('/home/claude/an/sharp_nfl_dec11.txt').read(); out = {}
for sec, key in (('SPREAD', 'spread'), ('TOTAL', 'total'), ('ML', 'ml')):
    blk = sh.split(f'## NFL {sec}\n', 1)[1].split('##', 1)[0]; out[key] = []
    for l in blk.splitlines():
        m = re.match(r'(\w+)@(\w+) SA(\d\d) BM(\d\d) PS(\d\d) MP(\d\d) TE(\d\d)', l)
        if not m: continue
        gk = f'{AL.get(m[1], m[1])}@{AL.get(m[2], m[2])}'
        if gk not in rot: continue
        out[key].append(f"{rot[gk]}:{'/'.join(''.join('Y' if c == '1' else '.' for c in m[i]) for i in range(3, 8))}")
open(f'{W}/an_sharp.txt', 'w').write('# Action Network sharp report, Week 14 read Fri Dec 11 ~12:50 PM Phoenix via Chrome (own tab). Per rot (away): SA/BM/PRO/MP/EXP, first char away (or over), second home (or under)\n'
    + '\n'.join(f"{k} {';'.join(v)}" for k, v in out.items()) + '\n')
# t222.txt: Dec 8 kickoff rows, lines replaced by DraftKings now
old = open('/home/claude/season/nfl/dec08/t222.txt').read().splitlines()[1].split(';')
byrot = {r.split(',')[2]: r.split(',') for r in old}
t = []
for f in games:
    a, h, ra = AL.get(f[0], f[0]), AL.get(f[1], f[1]), f[3]; d = DK[f'{a}@{h}']
    A = byrot[ra]; H = byrot[str(int(ra) + 1)]
    t.append(','.join(A[:4] + [f"{fm(-d['hn'])}{sg(d['ap'])}", f"Ov {d['tn']}{sg(d['op'])}", sg(d['mna'])]))
    t.append(','.join(H[:4] + [f"{fm(d['hn'])}{sg(d['hp'])}", f"Un {d['tn']}{sg(d['up'])}", sg(d['mnh'])]))
open(f'{W}/t222.txt', 'w').write('# DraftKings via ESPN (one book), site scoreboard read in Chrome ~1:05 PM Phoenix Dec 11 (The Odds API has no NFL read covering Week 14 Sunday and Monday since the Dec 7 open read; its now pulls cover games within about 30 hours); kickoff times from the Dec 8 build, rotations from Action Network\n' + ';'.join(t) + '\n')
print(len(rows), 'games'); print('\n'.join(rows))
