"""Nov 27 NFL inputs (Week 12): dk_today.txt from repo ESPN scoreboard (+ahead), an_rots.txt, an_raw.txt, an_sharp.txt from the Nov 25 Chrome reads, weather.txt."""
import json, gzip, re, glob
W = '/home/claude/season/nfl/nov30'
E = '/home/claude/cfb-card/season/data/espn/nfl'
AL = {'WSH': 'WAS', 'LAR': 'LA'}
WK = 12
rows = []; seen = set(); dkml = {}
for day in ('2026-11-30',):
    for fn in ('scoreboard', 'scoreboard_ahead'):
        try: d = json.load(gzip.open(f'{E}/{day}/{fn}.json.gz'))
        except FileNotFoundError: continue
        for e in d['events']:
            if e['id'] in seen: continue
            c = e['competitions'][0]
            od = [x for x in c.get('odds') or [] if 'Draft' in x['provider']['name']]
            if not od: continue
            seen.add(e['id']); o = od[0]
            a = next(x for x in c['competitors'] if x['homeAway'] == 'away')['team']['abbreviation']
            h = next(x for x in c['competitors'] if x['homeAway'] == 'home')['team']['abbreviation']
            a, h = AL.get(a, a), AL.get(h, h)
            ps, ml, tt = o['pointSpread'], o['moneyline'], o['total']
            g = lambda x, k: (x or {}).get(k, {}) or {}
            r = [WK, f'{a}@{h}', g(ps['home'], 'open').get('line'), g(ps['home'], 'close').get('line'),
                 g(tt['over'], 'open').get('line', '').lstrip('ou'), g(tt['over'], 'close').get('line', '').lstrip('ou'),
                 g(ml['away'], 'open').get('odds'), g(ml['home'], 'open').get('odds'), g(ml['away'], 'close').get('odds'), g(ml['home'], 'close').get('odds'),
                 g(ps['away'], 'close').get('odds'), g(ps['home'], 'close').get('odds'), g(tt['over'], 'close').get('odds'), g(tt['under'], 'close').get('odds')]
            import csv
            for q in csv.DictReader(gzip.open('/home/claude/cfb-card/odds/data/nfl/2026-11-30/now_1620.csv.gz','rt')):
                if q['market']=='spreads' and q['outcome']==q['home']: r[3]=q['point']; r[11]=q['price']
                if q['market']=='spreads' and q['outcome']==q['away']: r[10]=q['price']
                if q['market']=='totals' and q['outcome']=='Over': r[5]=q['point']; r[12]=q['price']
                if q['market']=='totals' and q['outcome']=='Under': r[13]=q['price']
                if q['market']=='h2h' and q['outcome']==q['away']: r[8]=q['price']
                if q['market']=='h2h' and q['outcome']==q['home']: r[9]=q['price']
            dkml[f'{a}@{h}'] = (r[6], r[7])
            rows.append(' '.join(str(v) for v in r))
open(f'{W}/dk_today.txt', 'w').write('# DraftKings via ESPN (repo scoreboard and scoreboard_ahead, season data pull Nov 30; now values overridden by odds/data/nfl/2026-11-30/now_1620 (ESPN DraftKings 16:20Z = 9:20 AM Phoenix)). week AWAY@HOME home_open_spread home_now_spread open_total now_total open_ml_a open_ml_h now_ml_a now_ml_h sp_price_a sp_price_h over under\n' + ';'.join(rows) + '\n')
print(len(rows), 'dk rows'); print(';'.join(rows)[:400])
# AN
ANC = {'JAC': 'JAX'}
txt = open('/home/claude/an/splits_nfl_nov30.txt').read().split('## nfl', 1)[1]
S, T, M, R = [], [], [], []
for l in txt.splitlines():
    if not l.strip(): continue
    f = l.split('|'); a, h, ra = ANC.get(f[0], f[0]), ANC.get(f[1], f[1]), f[3]
    R.append(f'{a}@{h} {ra}')
    sp = re.match(r'S([-+]?[\d.]+)@[-+]\d+:(\d+)/(\d+)', f[7]); ml = re.match(r'M([-+]?\d+)/([-+]?\d+):(\d+)/(\d+)', f[8]); to = re.match(r'T([\d.]+):(\d+)/(\d+)', f[9])
    op = f[10][1:].split(','); hs = float(op[0]); ot = op[1]
    fm = lambda x: f'+{x:g}' if x > 0 else f'{x:g}'
    hb, hm = int(sp[2]), int(sp[3]); S.append(f'{ra},{fm(-hs)},{fm(hs)},{100-hb}%,{hb}%,{100-hm}%,{hm}%')
    ob, om = int(to[2]), int(to[3]); T.append(f'{ra},o{ot},u{ot},{ob}%,{100-ob}%,{om}%,{100-om}%')
    mb, mm = int(ml[3]), int(ml[4]); oa, oh = dkml.get(f'{a}@{h}', (ml[1], ml[2]))
    M.append(f'{ra},{oa},{oh},{100-mb}%,{mb}%,{100-mm}%,{mm}%')
open(f'{W}/an_rots.txt', 'w').write(';'.join(R))
open(f'{W}/an_raw.txt', 'w').write('# Action Network public betting API (book 15 consensus), Week 12 read Mon Nov 30 ~9:40 AM Phoenix via Chrome. rot,openA,openH,bets A,bets H,money A,money H. Spread open = AN open (book 30); ML open columns are the DraftKings opening moneylines via ESPN.\n'
    + 'SPREAD ' + ';'.join(S) + '\nTOTAL ' + ';'.join(T) + '\nML ' + ';'.join(M) + '\n')
rot = {x.split()[0]: x.split()[1] for x in R}
sh = open('/home/claude/an/sharp_nfl_nov30.txt').read()
out = {}
for sec, key in (('SPREAD', 'spread'), ('TOTAL', 'total'), ('ML', 'ml')):
    blk = sh.split(f'## NFL {sec}\n', 1)[1].split('##', 1)[0]
    out[key] = []
    for l in blk.splitlines():
        m = re.match(r'(\w+)@(\w+) SA(\d\d) BM(\d\d) PS(\d\d) MP(\d\d) TE(\d\d)', l)
        if not m: continue
        g = f'{ANC.get(m[1], m[1])}@{ANC.get(m[2], m[2])}'
        codes = [''.join('Y' if c == '1' else '.' for c in m[i]) for i in range(3, 8)]
        out[key].append(f"{rot[g]}:{'/'.join(codes)}")
open(f'{W}/an_sharp.txt', 'w').write('# Action Network sharp report, Week 12 read Mon Nov 30 ~9:42 AM Phoenix via Chrome. Per rot (away): SA/BM/PRO/MP/EXP, first char away (or over), second home (or under)\n'
    + '\n'.join(f"{k} {';'.join(v)}" for k, v in out.items()) + '\n')
open(f'{W}/weather.txt', 'w').write('# Kickoff weather, Mon Nov 30 run: Open-Meteo kickoff hour forecast from the repo (season/data/espn/nfl/2026-11-30/weather.json.gz, read 14:43Z). TEAM temp_F wind_mph rain_pct\nTB 69 4 10\n')
print(open(f'{W}/an_raw.txt').read()[:600]); print(open(f'{W}/an_sharp.txt').read())
