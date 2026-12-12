"""Dec 8 preview (Week 14, built Tue Dec 8 ~10 AM to noon Phoenix): first preview of Week 14 (no earlier as_of, so no change entries).
Writes out/preview/*.json (for writeups.py) and out/games/*.json with move_why, news, weather, rain_impact, backup QB notes."""
import json, glob, os, re, gzip
W = '/home/claude/season/nfl/dec08'; os.chdir(W)
AS2 = '2026-12-08'; INJ_ = json.load(open(W + '/injuries.json'))
SRC = 'The Odds API median of books'
PULL = '2026-12-08 ~10:25 AM Phoenix'
NAME = {'KC':'Kansas City','LA':'the Rams','DET':'Detroit','ATL':'Atlanta','JAX':'Jacksonville','CHI':'Chicago','CIN':'Cincinnati','CLE':'Cleveland',
        'WAS':'Washington','TEN':'Tennessee','GB':'Green Bay','NO':'New Orleans','SF':'San Francisco','NYG':'the Giants','MIA':'Miami','DEN':'Denver',
        'PHI':'Philadelphia','ARI':'Arizona','BUF':'Buffalo','NE':'New England','HOU':'Houston','PIT':'Pittsburgh','DAL':'Dallas','SEA':'Seattle',
        'LAC':'the Chargers','TB':'Tampa Bay','CAR':'Carolina','MIN':'Minnesota','NYJ':'the Jets','LV':'Las Vegas','BAL':'Baltimore','IND':'Indianapolis'}
def dd(s):
    if isinstance(s, str):
        for a in ('so this is a would-be pick only', 'so this would be a would-be pick only'):
            while f', {a}, {a}' in s: s = s.replace(f', {a}, {a}', f', {a}')
        s = s.replace('official Week 11 report not out yet', 'Week 14 practice reports not out yet')
        return s.replace('The The Odds API', 'The Odds API')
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
for l in open('/home/claude/an/splits_nfl_dec08.txt'):
    f = l.strip().split('|')
    if len(f) < 12 or f[-1] != 'scheduled': continue
    a, h = {'JAC':'JAX'}.get(f[0], f[0]), {'JAC':'JAX'}.get(f[1], f[1])
    sp = re.match(r'S([-+]?[\d.]+)@[-+]\d+:(\d+)/(\d+)', f[7]); to = re.match(r'T([\d.]+):(\d+)/(\d+)', f[9]); op = f[10][1:].split(',')
    AN[f'{a}@{h}'] = dict(hb=int(sp[2]), hm=int(sp[3]), ob=int(to[2]), om=int(to[3]), open_h=float(op[0]), open_t=float(op[1]), nb=int(f[6]))
SH = {}; sec = None
for l in open('/home/claude/an/sharp_nfl_dec08.txt'):
    if l.startswith('## '): sec = l.split()[-1]; continue
    m = re.match(r'(\w+)@(\w+) SA(\d\d) BM(\d\d) PS(\d\d) MP(\d\d) TE(\d\d)', l)
    if m: SH[(sec, f'{m[1]}@{m[2]}'.replace('JAC', 'JAX'))] = m.groups()[2:]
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
MKT = ''
exec(open('/home/claude/season/nfl/dec08/tools/news08.py').read())
WXD = {}
for day in ('2026-12-10', '2026-12-13', '2026-12-14'):
    for v in json.load(gzip.open(f'/home/claude/cfb-card/season/data/espn/nfl/{day}/weather.json.gz')).values():
        WXD[{'LAR':'LA','WSH':'WAS'}.get(v['home'], v['home'])] = v
# RAIN, RTXT, BQB, QBQ, QBNEWS come from news08.py
LEAGUE = []
for day in ('2026-12-07',):
    for n in json.load(gzip.open(f'/home/claude/cfb-card/season/data/espn/nfl/{day}/news.json.gz'))['_league']:
        if n['h'] not in {x['h'] for x in LEAGUE}: LEAGUE.append(n)
# ---------- no baseline: first Week 14 preview ----------
OLD = {}
DK1 = DK; AN1 = {}
SH1 = {}
CHSRC = 'Dec 8 preview: Odds API median of books (open read Dec 7), Action Network splits and sharp report (Chrome), ESPN injury and news feeds, Open-Meteo'
TI = ['Lean', 'Solid', 'Strong']
def grp(m): return 'Total' if m == 'Total' else 'Side'
os.makedirs('out/preview', exist_ok=True); os.makedirs('out/games', exist_ok=True)
NEW = {}
for f in sorted(glob.glob('hub_out/preview/2026-12-08_*.json')):
    d = dd(json.load(open(f))); d['line_source'] = SRC; d['experts'] = cx(d.get('experts')); d.pop('change', None)
    o = OLD.get((d['game_id'], d['market'], d['rule']))
    k = d['game'].replace(' @ ', '@')
    st = lambda x: ('card in waiting' if not x['shadow'] else 'would-be')
    if not o:
        pass  # first preview of Week 14: no earlier as_of to compare
    else:
        moved = (o['pick'].split()[0] != d['pick'].split()[0]) or abs(TI.index(o['tier']) - TI.index(d['tier'])) >= 2 or o['shadow'] != d['shadow']
        if moved:
            d['change'] = dict(from_as_of='2026-12-02', **{'from': f"{o['pick']} ({o['tier']}, {st(o)})"}, reason=why(k, d['market'], d['pick']) + ('' if o['tier'] == d['tier'] else f"; signal lead {o['tier_basis'].split()[-1]} to {d['tier_basis'].split()[-1]}"), source=CHSRC)
    NEW[(d['game_id'], d['market'], d['rule'])] = d
    json.dump(d, open('out/preview/' + os.path.basename(f), 'w'), ensure_ascii=False)
GONE = [o for kk, o in OLD.items() if kk not in NEW and o['market'] != 'Prop']
for f in sorted(glob.glob('hub_out/games/*.json')):
    gid = os.path.basename(f)[:-5]
    if gid < '2026-12-09': continue  # played games are not previewed
    g = dd(json.load(open(f)))
    a = g['away']['code'] if isinstance(g['away'], dict) else g['away']; h = g['home']['code'] if isinstance(g['home'], dict) else g['home']
    k = f'{a}@{h}'
    g['lines']['book'] = SRC; g['lines']['read_at'] = '7:13 AM Phoenix Dec 7 (Odds API open read; newest NFL read covering Week 14)'
    for e in g.get('line_history') or []:
        if e.get('as_of') == '2026-12-08': e['source'] = 'The Odds API median of books (open read Dec 7 7:13 AM Phoenix)'
    g['experts'] = cx(g.get('experts'))
    tw = {'LA':'LAR','WAS':'WSH'}
    g['news'] = [dict(kind='league', team=t, text=n['h'] + ': ' + (n.get('d') or ''), source='ESPN news ' + n['t'][:10]) for n in LEAGUE
                 for t in (a, h) if tw.get(t, t) in (n.get('teams') or []) and len(n.get('teams') or []) <= 3][:8]
    g['move_why'] = {'spread': (NEWS_SP.get(k, '') + ' ' + spread_s(k)).strip(), 'total': (NEWS_TO.get(k, '') + ' ' + total_s(k)).strip()}
    w = WXD.get(h)
    if w and not w.get('indoor') and w.get('temp_f') is not None:
        g['weather'] = f"{w['temp_f']:.0f}F, wind {w['wind_mph']:.0f} mph (gusts {w['gust_mph']:.0f}), rain {w['rain_pct']}% (Open-Meteo kickoff hour, read Dec 8" + (")" if h == 'NE' else "; early forecast, not in the model yet: the model reads forecasts within 3 days of kickoff)")
    elif w and w.get('indoor'): g['weather'] = 'Indoors (dome or closed roof)'
    else: g['weather'] = 'No forecast yet'
    g['rain_impact'] = h in RAIN
    g['notes'] = [n for n in g.get('notes') or [] if not n.startswith(('Rain:', 'Weather:', 'Backup QB:', 'QB watch:', 'Preview'))]
    if h in RTXT: g['notes'].append('Weather: ' + RTXT[h])
    bq = [BQB[t] for t in (a, h) if t in BQB]; qq = [QBQ[t] for t in (a, h) if t in QBQ]
    g['notes'] += ['Backup QB: ' + b for b in bq] + ['QB watch: ' + q for q in qq]
    # QB status: a season starter with no injury shows Expected (not Questionable)
    for sd, t in (('away', a), ('home', h)):
        q = (g.get('qbs') or {}).get(sd)
        if q and INJ_.get(t, {}).get('status') == 'Expected' and not INJ_.get(t, {}).get('qb1_out') and q.get('status') == 'Questionable':
            q['status'] = 'Expected'; q['source'] = 'ESPN injury feed (Active) and team news'
        if q and q.get('source', '').endswith('Week 11 report pending'): q['source'] = 'team news; Week 14 practice reports start Wednesday (Tuesday for MIN and NE)'
    for m in ('side', 'total'):
        x = g['picks'].get(m) or {}
        if x.get('doc_id') and os.path.exists(f"out/preview/{x['doc_id']}.json"):
            x['summary'] = json.load(open(f"out/preview/{x['doc_id']}.json")).get('summary')
        if 'analysis' in x:
            pre = ' '.join(bq + qq)
            if m == 'total' and h in RAIN: pre = (pre + ' ' + RTXT[h]).strip()
            x['analysis'] = (pre + ' ' + x['analysis'] + ' ' + g['move_why'][m if m == 'total' else 'spread']).strip()
    # changes vs Dec 2: card in waiting per market group, plus fits that appeared or dropped
    ch = [c for c in (g.get('changes') or []) if c.get('as_of') != AS2]
    g['changes'] = ch
    g['notes'] = [n for n in g['notes'] if not n.startswith('Preview refreshed')]
    g['notes'].append('Preview built Tue Dec 8 ~10 AM to noon Phoenix for Week 14 (first preview of the week): lines are The Odds API median of books from the Dec 7 open read (7:13 AM Phoenix; no first half lines or team totals posted yet), Action Network splits (~10:15 AM), sharp report (~10:20 AM) and experts (~10:25 AM) in Chrome (CBS Sports, Covers and VSiN had no Week 14 picks yet), ESPN injury and news feeds (Dec 7 to 8; first practice reports Tuesday for TNF, Wednesday for Sunday), Open-Meteo forecasts (read Dec 8; only the TNF forecast is in the model). Picks post on game day.')
    g.pop('pending_hub', None)
    json.dump(g, open(f'out/games/{gid}.json', 'w'), ensure_ascii=False)
json.dump([dict(game_id=o['game_id'], market=o['market'], rule=o['rule'], pick=o['pick'], tier=o['tier'], shadow=o['shadow']) for o in GONE], open('out/preview_gone.json', 'w'), indent=1)
print(len(glob.glob('out/games/*.json')), 'game docs;', len(glob.glob('out/preview/*.json')), 'preview docs;', len(GONE), 'fits gone (first preview)')
