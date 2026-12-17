"""Dec 14 NFL inputs (Week 14 Monday Night Football game day). NOW = The Odds API median of books, now read 17:07 UTC Dec 17 with periods
and team totals (else the 14:13 UTC open read). OPEN = DraftKings opener via ESPN (repo scoreboard files). an_rots/an_raw/an_sharp from the
Dec 14 Chrome reads (own tab, ~8:05 to 8:20 AM Phoenix)."""
import json, gzip, re, sys
sys.path.insert(0, '/home/claude/cfb-card/odds'); sys.path.insert(0, '/home/claude/cfb-card/season')
import read as R
from t222_football import NFL
W = '/home/claude/season/nfl/dec17'
E = '/home/claude/cfb-card/season/data/espn/nfl'
AL = {'WSH': 'WAS', 'LAR': 'LA', 'JAC': 'JAX'}
WK = 15
G = {}
for k, g in R.build('nfl', '2026-12-17').items():
    if g['commence'][:10] > '2026-12-18': continue
    L = g.get('now') or g.get('open')
    if L: G[f"{NFL[g['away']]}@{NFL[g['home']]}"] = dict(g, L=L, src=('Odds API now read 17:07 UTC Dec 17 (10:07 AM Phoenix)' if g.get('now') else 'Odds API open read 14:13 UTC Dec 17 (7:13 AM Phoenix)'))
dkopen = {}
for day in ('2026-12-10', '2026-12-11', '2026-12-12', '2026-12-13', '2026-12-14', '2026-12-15', '2026-12-16', '2026-12-17'):
    for fn in ('scoreboard', 'scoreboard_ahead'):
        try: d = json.load(gzip.open(f'{E}/{day}/{fn}.json.gz'))
        except FileNotFoundError: continue
        for e in d.get('events', []):
            c = e['competitions'][0]
            od = [x for x in c.get('odds') or [] if 'Draft' in x['provider']['name']]
            if not od: continue
            a = next(x for x in c['competitors'] if x['homeAway'] == 'away')['team']['abbreviation']
            h = next(x for x in c['competitors'] if x['homeAway'] == 'home')['team']['abbreviation']
            k = f'{AL.get(a, a)}@{AL.get(h, h)}'
            if k in dkopen: continue
            o = od[0]; g = lambda x, kk: (x or {}).get(kk, {}) or {}
            try:
                ps, ml, tt = o['pointSpread'], o['moneyline'], o['total']
                dkopen[k] = (g(ps['home'], 'open').get('line'), g(tt['over'], 'open').get('line', '').lstrip('ou'), g(ml['away'], 'open').get('odds'), g(ml['home'], 'open').get('odds'))
            except KeyError: pass
txt = open('/home/claude/an/splits_nfl_dec17.txt').read().split('## nfl', 1)[1]
games = [l.split('|') for l in txt.splitlines() if l.strip() and l.split('|')[4] == 'scheduled']
fm = lambda x: f'+{x:g}' if x > 0 else f'{x:g}'
sg = lambda x: str(x) if str(x).startswith(('+', '-')) else f'+{x}'
rows, S, T, M, Rr, PER, TT, SRC = [], [], [], [], [], {}, {}, {}
for f in games:
    a, h, ra = AL.get(f[0], f[0]), AL.get(f[1], f[1]), f[3]; k = f'{a}@{h}'
    Rr.append(f'{k} {ra}')
    g = G[k]; L = g['L']; SRC[k] = g['src']
    do = dkopen.get(k, (None, None, None, None))
    if do[0] is None: print('NO DK OPEN', k)
    hs = round(L['spread_home'] * 2) / 2; tot = round(L['total'] * 2) / 2
    assert (hs < 0) == (L['ml_home'] < 0) or hs == 0, k
    sp = re.match(r'S([-+]?[\d.]+)@[-+]?\d+/[-+]?\d+:(\d+)/(\d+)', f[6]); ml = re.match(r'M([-+]?\d+)/([-+]?\d+):(\d+)/(\d+)', f[7]); to = re.match(r'T([\d.]+)@[-+]?\d+/[-+]?\d+:(\d+)/(\d+)', f[8])
    if abs(float(sp[1]) - hs) > 1.5: print('CHECK', k, 'odds api', hs, 'AN', sp[1])
    rows.append(' '.join(str(v) for v in [WK, k, do[0], fm(hs), do[1], f'{tot:g}', do[2], do[3], sg(L['ml_away']), sg(L['ml_home']),
                 sg(L['spread_away_price']), sg(L['spread_home_price']), sg(L['over_price']), sg(L['under_price'])]))
    op = f[9][1:].split(','); ohs = float(op[0]); ot = op[1]
    hb, hm = int(sp[2]), int(sp[3]); S.append(f'{ra},{fm(-ohs)},{fm(ohs)},{100-hb}%,{hb}%,{100-hm}%,{hm}%')
    ob, om = int(to[2]), int(to[3]); T.append(f'{ra},o{ot},u{ot},{ob}%,{100-ob}%,{om}%,{100-om}%')
    mb, mm = int(ml[3]), int(ml[4]); oa, oh = (do[2], do[3]) if do[2] else (ml[1], ml[2])
    M.append(f'{ra},{oa},{oh},{100-mb}%,{mb}%,{100-mm}%,{mm}%')
    pn = g.get('periods_now') or {}
    per = {}
    for key, lab in (('h1', '1H'), ('q1', 'Q1')):
        x = pn.get(key)
        if not x or x.get('spread_home') is None: continue
        s_ = x['spread_home']
        per[lab] = dict(spread=dict(away=f"{fm(-s_) if s_ else 'PK'} {sg(x['spread_away_price'])}", home=f"{fm(s_) if s_ else 'PK'} {sg(x['spread_home_price'])}"),
                        total=dict(over=f"{x['total']:g} {sg(x['over_price'])}", under=f"{x['total']:g} {sg(x['under_price'])}"),
                        moneyline=dict(away=sg(x['ml_away']), home=sg(x['ml_home'])) if x.get('ml_away') else None)
        per[lab] = {kk: vv for kk, vv in per[lab].items() if vv}
    if per: PER[k] = per
    tt = pn.get('team_totals')
    if tt: TT[k] = {t_: f"{v['line']:g} (Over {sg(v['over_price'])}, Under {sg(v['under_price'])}; {v['books']} books)" for t_, v in tt.items()}
open(f'{W}/dk_today.txt', 'w').write('# OPEN = DraftKings opener via ESPN (repo scoreboard files); NOW = The Odds API median of books (now read 17:07 UTC Dec 17, else the 14:13 UTC open read). week AWAY@HOME home_open_spread home_now_spread open_total now_total open_ml_a open_ml_h now_ml_a now_ml_h sp_price_a sp_price_h over under\n' + ';'.join(rows) + '\n')
open(f'{W}/an_rots.txt', 'w').write(';'.join(Rr))
open(f'{W}/an_raw.txt', 'w').write('# Action Network public betting API (book 15 consensus), Week 15 read Thu Dec 17 ~10:25 AM Phoenix via Chrome (own tab). rot,openA,openH,bets A,bets H,money A,money H. Spread open = AN open (book 30); ML open columns are the DraftKings opening moneylines via ESPN.\n'
    + 'SPREAD ' + ';'.join(S) + '\nTOTAL ' + ';'.join(T) + '\nML ' + ';'.join(M) + '\n')
json.dump(dict(_about='The Odds API median of books, 1H and Q1 lines, now read 17:07 UTC Dec 17 (10:07 AM Phoenix).', games=PER), open(f'{W}/t222_periods.json', 'w'), indent=1)
json.dump(dict(_about='The Odds API median of books, team totals, now read 17:07 UTC Dec 17 (10:07 AM Phoenix).', games=TT, src=SRC), open(f'{W}/team_totals.json', 'w'), indent=1)
rot = {x.split()[0]: x.split()[1] for x in Rr}
sh = open('/home/claude/an/sharp_nfl_dec17.txt').read(); out = {}
for sec, key in (('SPREAD', 'spread'), ('TOTAL', 'total'), ('ML', 'ml')):
    blk = sh.split(f'## NFL {sec}\n', 1)[1].split('##', 1)[0]; out[key] = []
    for l in blk.splitlines():
        m = re.match(r'(\w+)@(\w+) SA(\d\d) BM(\d\d) PS(\d\d) MP(\d\d) TE(\d\d)', l)
        if not m: continue
        gk = f'{AL.get(m[1], m[1])}@{AL.get(m[2], m[2])}'
        if gk not in rot: continue
        out[key].append(f"{rot[gk]}:{'/'.join(''.join('Y' if c == '1' else '.' for c in m[i]) for i in range(3, 8))}")
open(f'{W}/an_sharp.txt', 'w').write('# Action Network sharp report, Week 15 read Thu Dec 17 ~10:30 AM Phoenix via Chrome (own tab). Per rot (away): SA/BM/PRO/MP/EXP, first char away (or over), second home (or under)\n'
    + '\n'.join(f"{k} {';'.join(v)}" for k, v in out.items()) + '\n')
print(len(rows), 'games'); print('\n'.join(rows))
