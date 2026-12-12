"""Dec 5 NFL inputs (Week 13 Saturday preview). an_rots/an_raw/an_sharp from the Dec 5 Chrome reads (~1:50 PM Phoenix);
dk_today.txt: DraftKings OPEN via ESPN (repo scoreboard_ahead, for the agreed-opener check) and NOW = The Odds API median of books
(20:30 UTC read for the 12 Sunday games, 14:13 UTC open read for DAL@SEA, outside the 30 hour window); t222_periods.json (1H and Q1)
and team_totals.json from the Odds API 20:30 UTC periods read."""
import json, gzip, re, sys
sys.path.insert(0, '/home/claude/cfb-card/odds'); sys.path.insert(0, '/home/claude/cfb-card/season')
import read as R
from t222_football import NFL
W = '/home/claude/season/nfl/dec05'
E = '/home/claude/cfb-card/season/data/espn/nfl'
AL = {'WSH': 'WAS', 'LAR': 'LA'}
WK = 13
G = {}
for day in ('2026-12-03', '2026-12-05'):
    for k, g in R.build('nfl', day).items():
        L = g.get('now') or g.get('open')
        if L: G[f"{NFL[g['away']]}@{NFL[g['home']]}"] = dict(g, L=L, src=('now 20:30 UTC' if g.get('now') else f'open read {day}'))
dkopen = {}
for day in ('2026-12-04', '2026-12-05', '2026-12-06', '2026-12-07'):
    for fn in ('scoreboard', 'scoreboard_ahead'):
        try: d = json.load(gzip.open(f'{E}/{day}/{fn}.json.gz'))
        except FileNotFoundError: continue
        for e in d['events']:
            c = e['competitions'][0]
            od = [x for x in c.get('odds') or [] if 'Draft' in x['provider']['name']]
            if not od: continue
            a = next(x for x in c['competitors'] if x['homeAway'] == 'away')['team']['abbreviation']
            h = next(x for x in c['competitors'] if x['homeAway'] == 'home')['team']['abbreviation']
            k = f'{AL.get(a, a)}@{AL.get(h, h)}'
            if k in dkopen: continue
            o = od[0]; g = lambda x, kk: (x or {}).get(kk, {}) or {}
            ps, ml, tt = o['pointSpread'], o['moneyline'], o['total']
            dkopen[k] = (g(ps['home'], 'open').get('line'), g(tt['over'], 'open').get('line', '').lstrip('ou'), g(ml['away'], 'open').get('odds'), g(ml['home'], 'open').get('odds'))
txt = open('/home/claude/an/splits_nfl_dec05.txt').read().split('## nfl', 1)[1]
ANC = {'JAC': 'JAX'}
games = [l.split('|') for l in txt.splitlines() if l.strip() and l.split('|')[-1].strip() == 'scheduled']
fm = lambda x: f'+{x:g}' if x > 0 else f'{x:g}'
sg = lambda x: str(x) if str(x).startswith(('+', '-')) else f'+{x}'
rows, S, T, M, Rr, PER, TT, SRC = [], [], [], [], [], {}, {}, {}
for f in games:
    a, h, ra = ANC.get(f[0], f[0]), ANC.get(f[1], f[1]), f[3]; k = f'{a}@{h}'
    Rr.append(f'{k} {ra}')
    g = G[k]; L = g['L']; SRC[k] = g['src']
    do = dkopen.get(k, (None, None, None, None))
    hs = round(L['spread_home'] * 2) / 2; tot = round(L['total'] * 2) / 2
    rows.append(' '.join(str(v) for v in [WK, k, do[0], fm(hs), do[1], f'{tot:g}', do[2], do[3], sg(L['ml_away']), sg(L['ml_home']),
                 sg(L['spread_away_price']), sg(L['spread_home_price']), sg(L['over_price']), sg(L['under_price'])]))
    sp = re.match(r'S([-+]?[\d.]+)@[-+]\d+:(\d+)/(\d+)', f[7]); ml = re.match(r'M([-+]?\d+)/([-+]?\d+):(\d+)/(\d+)', f[8]); to = re.match(r'T([\d.]+):(\d+)/(\d+)', f[9])
    op = f[10][1:].split(','); ohs = float(op[0]); ot = op[1]
    hb, hm = int(sp[2]), int(sp[3]); S.append(f'{ra},{fm(-ohs)},{fm(ohs)},{100-hb}%,{hb}%,{100-hm}%,{hm}%')
    ob, om = int(to[2]), int(to[3]); T.append(f'{ra},o{ot},u{ot},{ob}%,{100-ob}%,{om}%,{100-om}%')
    mb, mm = int(ml[3]), int(ml[4]); oa, oh = (do[2], do[3]) if do[2] else (ml[1], ml[2])
    M.append(f'{ra},{oa},{oh},{100-mb}%,{mb}%,{100-mm}%,{mm}%')
    pn = g.get('periods_now') or {}
    per = {}
    for key, lab in (('h1', '1H'), ('q1', 'Q1')):
        x = pn.get(key)
        if not x or x.get('spread_home') is None: continue
        s = x['spread_home']
        per[lab] = dict(spread=dict(away=f"{fm(-s) if s else 'PK'} {sg(x['spread_away_price'])}", home=f"{fm(s) if s else 'PK'} {sg(x['spread_home_price'])}"),
                        total=dict(over=f"{x['total']:g} {sg(x['over_price'])}", under=f"{x['total']:g} {sg(x['under_price'])}"),
                        moneyline=dict(away=sg(x['ml_away']), home=sg(x['ml_home'])) if x.get('ml_away') else None)
        per[lab] = {kk: vv for kk, vv in per[lab].items() if vv}
    if per: PER[k] = per
    tt = pn.get('team_totals')
    if tt: TT[k] = {s_: f"{v['line']:g} (Over {sg(v['over_price'])}, Under {sg(v['under_price'])}; {v['books']} books)" for s_, v in tt.items()}
open(f'{W}/dk_today.txt', 'w').write('# OPEN = DraftKings opener via ESPN (repo scoreboard_ahead); NOW = The Odds API median of books (20:30 UTC Dec 5 read, 1:30 PM Phoenix; DAL@SEA from the 7:13 AM Phoenix read, outside the 30 hour window). week AWAY@HOME home_open_spread home_now_spread open_total now_total open_ml_a open_ml_h now_ml_a now_ml_h sp_price_a sp_price_h over under\n' + ';'.join(rows) + '\n')
open(f'{W}/an_rots.txt', 'w').write(';'.join(Rr))
open(f'{W}/an_raw.txt', 'w').write('# Action Network public betting API (book 15 consensus), Week 13 read Sat Dec 5 ~1:50 PM Phoenix via Chrome (own tab). rot,openA,openH,bets A,bets H,money A,money H. Spread open = AN open (book 30); ML open columns are the DraftKings opening moneylines via ESPN.\n'
    + 'SPREAD ' + ';'.join(S) + '\nTOTAL ' + ';'.join(T) + '\nML ' + ';'.join(M) + '\n')
json.dump(dict(_about='The Odds API median of books, 1H and Q1 lines, read 20:30 UTC Dec 5 (1:30 PM Phoenix). DAL@SEA not in the window yet.', games=PER), open(f'{W}/t222_periods.json', 'w'), indent=1)
json.dump(dict(_about='The Odds API median of books, team totals, read 20:30 UTC Dec 5 (1:30 PM Phoenix).', games=TT, src=SRC), open(f'{W}/team_totals.json', 'w'), indent=1)
rot = {x.split()[0]: x.split()[1] for x in Rr}
sh = open('/home/claude/an/sharp_nfl_dec05.txt').read(); out = {}
for sec, key in (('SPREAD', 'spread'), ('TOTAL', 'total'), ('ML', 'ml')):
    blk = sh.split(f'## NFL {sec}\n', 1)[1].split('##', 1)[0]; out[key] = []
    for l in blk.splitlines():
        m = re.match(r'(\w+)@(\w+) SA(\d\d) BM(\d\d) PS(\d\d) MP(\d\d) TE(\d\d)', l)
        if not m: continue
        gk = f'{ANC.get(m[1], m[1])}@{ANC.get(m[2], m[2])}'
        if gk not in rot: continue
        out[key].append(f"{rot[gk]}:{'/'.join(''.join('Y' if c == '1' else '.' for c in m[i]) for i in range(3, 8))}")
open(f'{W}/an_sharp.txt', 'w').write('# Action Network sharp report, Week 13 read Sat Dec 5 ~1:55 PM Phoenix via Chrome (own tab). Per rot (away): SA/BM/PRO/MP/EXP, first char away (or over), second home (or under)\n'
    + '\n'.join(f"{k} {';'.join(v)}" for k, v in out.items()) + '\n')
print(len(rows), 'games;', len(PER), 'with periods;', len(TT), 'team totals'); print('\n'.join(rows))
