"""Nov 21 NFL inputs: dk_today.txt from repo ESPN scoreboard_ahead, an_raw.txt and an_sharp.txt from the Nov 21 Action Network reads."""
import json, gzip, re
W = '/home/claude/season/nfl/nov21'
E = '/home/claude/cfb-card/season/data/espn/nfl'
AL = {'JAX': 'JAX', 'WSH': 'WAS', 'LAR': 'LA'}
rows = []
for day in ('2026-11-22', '2026-11-23'):
    d = json.load(gzip.open(f'{E}/{day}/scoreboard_ahead.json.gz'))
    for e in d['events']:
        c = e['competitions'][0]; o = next(x for x in c['odds'] if 'Draft' in x['provider']['name'])
        a = c['competitors'][1]['team']['abbreviation'] if c['competitors'][1]['homeAway'] == 'away' else c['competitors'][0]['team']['abbreviation']
        h = c['competitors'][0]['team']['abbreviation'] if c['competitors'][0]['homeAway'] == 'home' else c['competitors'][1]['team']['abbreviation']
        a, h = AL.get(a, a), AL.get(h, h)
        ps, ml, tt = o['pointSpread'], o['moneyline'], o['total']
        g = lambda x, k: x.get(k, {}) or {}
        rows.append(' '.join(str(v) for v in [11, f'{a}@{h}', g(ps['home'], 'open').get('line'), g(ps['home'], 'close').get('line'),
              g(tt['over'], 'open').get('line', '').lstrip('ou'), g(tt['over'], 'close').get('line', '').lstrip('ou'),
              g(ml['away'], 'open').get('odds'), g(ml['home'], 'open').get('odds'), g(ml['away'], 'close').get('odds'), g(ml['home'], 'close').get('odds'),
              g(ps['away'], 'close').get('odds'), g(ps['home'], 'close').get('odds'), g(tt['over'], 'close').get('odds'), g(tt['under'], 'close').get('odds')]))
open(f'{W}/dk_today.txt', 'w').write('# DraftKings via ESPN (repo scoreboard_ahead pull Nov 21 ~8:44 AM Phoenix, files 2026-11-22 and 2026-11-23). week AWAY@HOME home_open_spread home_now_spread open_total now_total open_ml_a open_ml_h now_ml_a now_ml_h sp_price_a sp_price_h over under\n' + ';'.join(rows) + '\n')
print(len(rows), 'dk rows'); print(';'.join(rows)[:400])
# Action Network
txt = open('/home/claude/an/splits_nov21.txt').read().split('#NFL', 1)[1]
old = {l.split()[0]: {r.split(',')[0]: r.split(',') for r in l.split(' ', 1)[1].split(';')} for l in open('/home/claude/season/nfl/an_raw.txt') if l[:1] != '#'}
S, T, M = [], [], []
for l in txt.splitlines()[1:]:
    if not l.strip() or l.startswith('#'): break
    f = l.split('|'); ra = f[2]
    sp = re.match(r'S([-+]?[\d.]+)@[-+]\d+:(\d+)/(\d+)', f[6]); ml = re.match(r'M([-+]?\d+)/([-+]?\d+):(\d+)/(\d+)', f[7]); to = re.match(r'T([\d.]+):(\d+)/(\d+)', f[8])
    op = f[9][1:].split(','); hs = float(op[0]); ot = op[1]
    fm = lambda x: f'+{x:g}' if x > 0 else f'{x:g}'
    hb, hm = int(sp[2]), int(sp[3]); S.append(f'{ra},{fm(-hs)},{fm(hs)},{100-hb}%,{hb}%,{100-hm}%,{hm}%')
    ob, om = int(to[2]), int(to[3]); T.append(f'{ra},o{ot},u{ot},{ob}%,{100-ob}%,{om}%,{100-om}%')
    mb, mm = int(ml[3]), int(ml[4]); oo = old['ML'][ra]
    M.append(f'{ra},{oo[1]},{oo[2]},{100-mb}%,{mb}%,{100-mm}%,{mm}%')
open(f'{W}/an_raw.txt', 'w').write('# Action Network public betting API (book 15 consensus), Week 11 read Sat Nov 21 ~9:05 AM Phoenix via Chrome. rot,openA,openH,bets A,bets H,money A,money H. Spread open = AN open; ML open columns are the DraftKings opening moneylines via ESPN (the AN read has no ML open).\n'
    + 'SPREAD ' + ';'.join(S) + '\nTOTAL ' + ';'.join(T) + '\nML ' + ';'.join(M) + '\n')
rot = {l.split()[0]: l.split()[1] for l in open('/home/claude/season/nfl/an_rots.txt').read().split(';')}
rot = {k.replace('JAX', 'JAC'): v for k, v in rot.items()}
sh = open('/home/claude/an/sharp_nov21.txt').read().split('#NFL', 1)[1]
out = {}; cur = None
for l in sh.splitlines()[1:]:
    if l.startswith('#'): break
    m = re.match(r'\[(\w+)\]', l)
    if m: cur = m[1]; out[cur] = []; continue
    if not l.strip(): continue
    g, rest = l.split(' ', 1); codes = re.findall(r'(?:SA|BM|PS|MP|TE) ?([.Y]{2})', rest)
    out[cur].append(f"{rot[g.replace('/', '@')]}:{'/'.join(codes)}")
open(f'{W}/an_sharp.txt', 'w').write('# Action Network sharp report, Week 11 read Sat Nov 21 ~9:05 AM Phoenix via Chrome. Per rot (away): SA/BM/PRO/MP/EXP, first char away (or over), second home (or under)\n'
    + '\n'.join(f"{k} {';'.join(v)}" for k, v in out.items()) + '\n')
print(open(f'{W}/an_raw.txt').read()[:600]); print(open(f'{W}/an_sharp.txt').read())
