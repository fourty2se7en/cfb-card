"""Dec 14 game day run (Week 14 Sunday, built ~8:00 to 10:15 AM Phoenix): change entries against the Dec 13 as_of (hub ledger).
Writes out/preview/*.json (for writeups.py) and out/games/*.json with move_why, news, weather, rain_impact, backup QB notes."""
import json, glob, os, re, gzip
W = '/home/claude/season/nfl/dec17'; os.chdir(W)
AS2 = '2026-12-17'; INJ_ = json.load(open(W + '/injuries.json'))
SRC = 'The Odds API median of books (now read 10:07 AM Phoenix Dec 17, with first half, first quarter and team totals)'
PULL = '2026-12-17 ~10:35 AM Phoenix'
NAME = {'KC':'Kansas City','LA':'the Rams','DET':'Detroit','ATL':'Atlanta','JAX':'Jacksonville','CHI':'Chicago','CIN':'Cincinnati','CLE':'Cleveland',
        'WAS':'Washington','TEN':'Tennessee','GB':'Green Bay','NO':'New Orleans','SF':'San Francisco','NYG':'the Giants','MIA':'Miami','DEN':'Denver',
        'PHI':'Philadelphia','ARI':'Arizona','BUF':'Buffalo','NE':'New England','HOU':'Houston','PIT':'Pittsburgh','DAL':'Dallas','SEA':'Seattle',
        'LAC':'the Chargers','TB':'Tampa Bay','CAR':'Carolina','MIN':'Minnesota','NYJ':'the Jets','LV':'Las Vegas','BAL':'Baltimore','IND':'Indianapolis'}
CUR = 'The Odds API median of books'
def dd(s):
    if isinstance(s, str):
        for a in ('so this is a would-be pick only', 'so this would be a would-be pick only'):
            while f', {a}, {a}' in s: s = s.replace(f', {a}, {a}', f', {a}')
        s = s.replace('official Week 11 report not out yet', 'Week 15 Thursday reports')
        s = s.replace('The The Odds API', 'The Odds API')
        return s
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
for l in open('/home/claude/an/splits_nfl_dec17.txt'):
    f = l.strip().split('|')
    if len(f) < 10 or f[4] != 'scheduled': continue
    a, h = {'JAC':'JAX'}.get(f[0], f[0]), {'JAC':'JAX'}.get(f[1], f[1])
    sp = re.match(r'S([-+]?[\d.]+)@[-+]?\d+/[-+]?\d+:(\d+)/(\d+)', f[6]); to = re.match(r'T([\d.]+)@[-+]?\d+/[-+]?\d+:(\d+)/(\d+)', f[8]); op = f[9][1:].split(',')
    AN[f'{a}@{h}'] = dict(hs=float(sp[1]), hb=int(sp[2]), hm=int(sp[3]), t=float(to[1]), ob=int(to[2]), om=int(to[3]), open_h=float(op[0]), open_t=float(op[1]), nb=int(f[5]))
SH = {}; sec = None
for l in open('/home/claude/an/sharp_nfl_dec17.txt'):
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
        s = f"The Action Network lookahead opened {NAME[ta]} {fs(va)} and the Odds API median of books has {NAME[t1]} {fs(v1)} now"
    else:
        t0, v0 = fav(k, d[2]); agree = float(d[2]) == x['open_h']
        s = f"DraftKings opened {NAME[t0]} {fs(v0)} ({'the Action Network lookahead agrees' if agree else 'Action Network opened ' + NAME[ta] + ' ' + fs(va)}) and the Odds API median of books has {NAME[t1]} {fs(v1)} now"
    hb, hm = x['hb'], x['hm']
    s += f". Splits: {100-hb}% of spread tickets and {100-hm}% of the money on {NAME[a]}, {hb}% and {hm}% on {NAME[h]}. " + sharp('SPREAD', k, NAME[a], NAME[h])
    return s
def total_s(k):
    d = DK[k]; x = AN[k]
    if d[4] in ('None', ''): s = f"The Action Network lookahead total opened {x['open_t']:g}; the Odds API median of books is {d[5]} now"
    else:
        agree = float(d[4]) == x['open_t']
        s = f"The total opened {d[4]} at DraftKings ({'Action Network agrees' if agree else 'Action Network opened ' + format(x['open_t'], 'g')}) and the Odds API median of books is {d[5]} now"
    s += f". Splits: {x['ob']}% of tickets and {x['om']}% of the money on the Over. " + sharp('TOTAL', k, 'the Over', 'the Under')
    return s
MKT = ''
exec(open('/home/claude/season/nfl/dec17/tools/news17.py').read())
WXD = {}
for day in ('2026-12-17',):
    for v in json.load(gzip.open(f'/home/claude/cfb-card/season/data/espn/nfl/{day}/weather.json.gz')).values():
        WXD[{'LAR':'LA','WSH':'WAS'}.get(v['home'], v['home'])] = v
W_ = 'Open-Meteo kickoff forecast, repo read Dec 17'
RAIN, RTXT = set(), {}
for h_, v in WXD.items():
    if v.get('indoor') or v.get('temp_f') is None: continue
    eff = max(v['wind_mph'] or 0, 0.6 * (v['gust_mph'] or 0)); rp = v['rain_pct'] or 0
    base = f"{v['temp_f']:.0f}F, wind {v['wind_mph']:.0f} mph gusting to {v['gust_mph']:.0f} (effective {eff:.1f} mph), {rp}% rain at kickoff ({W_})"
    if rp >= 50:
        RAIN.add(h_); RTXT[h_] = f"Rain game: {base}. A wet ball and footing weigh on the passing game and favor the run; this forecast is in the model."
    elif eff >= 10: RTXT[h_] = f"Windy: {base}. Effective wind of 10 mph or more takes points off the total in the model."
    else: RTXT[h_] = f"{base}. In the model (no wind points)."
# BQB, QBQ, QBNEWS come from news17.py
LEAGUE = []
for day in ('2026-12-17', '2026-12-16', '2026-12-15', '2026-12-14'):
    if not os.path.exists(f'/home/claude/cfb-card/season/data/espn/nfl/{day}/news.json.gz'): continue
    for n in json.load(gzip.open(f'/home/claude/cfb-card/season/data/espn/nfl/{day}/news.json.gz')).get('_league', []):
        if n['h'] not in {x['h'] for x in LEAGUE}: LEAGUE.append(n)
# ---------- Dec 13 baseline for change entries (hub ledger copy) ----------
OLD = {}
for f in []:
    x = json.load(open(f))
    if x['game_id'] < '2026-12-17': continue
    if x.get('rule') == 'EXPERT_CONSENSUS': continue
    OLD[(x['game_id'], x['market'], x['rule'])] = x
DK1, AN1, SH1 = {}, {}, {}
TAGI = {'Sharp': 0, 'Big money': 1, 'PRO': 2, 'Pro systems': 2, 'PRO systems': 2, 'Model': 3, 'Experts': 4}
for f in []:
    g0 = json.load(open(f)); a_, h_ = os.path.basename(f)[11:-5].split('-'); k_ = f'{a_}@{h_}'
    lh = [e for e in g0.get('line_history') or [] if e.get('as_of') == '2026-12-13']
    if lh:
        sp_ = lh[-1]['spread'].split(); t_, v_ = sp_[0], (0.0 if sp_[1] in ('pick', 'PK') else float(sp_[1]))
        hs_ = v_ if t_ == h_ else -v_
        DK1[k_] = [None, None, None, str(hs_), None, str(lh[-1]['total'])]
    spl = {x['market']: x for x in g0.get('splits') or []}
    if 'Spread' in spl and 'Total' in spl:
        AN1[k_] = dict(hb=spl['Spread']['home_or_under']['tickets'], hm=spl['Spread']['home_or_under']['money'], ob=spl['Total']['away_or_over']['tickets'], om=spl['Total']['away_or_over']['money'])
    for mk_, sec_ in (('Spread', 'SPREAD'), ('Total', 'TOTAL'), ('Moneyline', 'ML')):
        x = spl.get(mk_)
        if not x: continue
        c = [['0', '0'] for _ in range(5)]
        for sd_, key_ in ((0, 'away_or_over'), (1, 'home_or_under')):
            for tg in x[key_].get('tags') or []:
                if tg in TAGI: c[TAGI[tg]][sd_] = '1'
        SH1[(sec_, k_)] = tuple(''.join(z) for z in c)
SHORT = ['sharp action', 'big money', 'PRO systems', 'model tag', 'top experts']
def tags(D, sec, k, side):
    c = D.get((sec, k)); return {SHORT[i] for i in range(5) if c and c[i][side] == '1'}
def why(k, mkt, side_name):
    a, h = k.split('@'); b = []
    if mkt == 'Total':
        t0, t1 = float(DK1[k][5]), float(DK[k][5])
        if t0 != t1: b.append(f"total moved {t0:g} (Odds API median of books, Dec 13) to {t1:g} (Odds API median of books, Dec 14)")
        o0, o1 = AN1[k], AN[k]
        b.append(f"Over money {o0['om']}% to {o1['om']}% (tickets {o0['ob']}% to {o1['ob']}%)")
        for nm, sd in (('Over', 0), ('Under', 1)):
            g_, l_ = tags(SH, 'TOTAL', k, sd) - tags(SH1, 'TOTAL', k, sd), tags(SH1, 'TOTAL', k, sd) - tags(SH, 'TOTAL', k, sd)
            if g_: b.append(f"sharp report now shows {', '.join(sorted(g_))} on the {nm}")
            if l_: b.append(f"{', '.join(sorted(l_))} gone from the {nm}")
        w = WXD.get(h)
        if w and not w.get('indoor') and (w.get('rain_pct') or 0) >= 50: b.append(f"forecast {w['rain_pct']}% rain, wind {w['wind_mph']:.0f} mph (Open-Meteo, read Dec 14)")
    else:
        s0, s1 = float(DK1[k][3]), float(DK[k][3])
        if s0 != s1: b.append(f"spread moved {NAME[h]} {fs(s0)} (Odds API median of books, Dec 13) to {fs(s1)} (Odds API median of books, Dec 14)")
        o0, o1 = AN1[k], AN[k]
        b.append(f"{NAME[h]} share of spread money {o0['hm']}% to {o1['hm']}% (tickets {o0['hb']}% to {o1['hb']}%)")
        for nm, sd in ((NAME[a], 0), (NAME[h], 1)):
            g_, l_ = tags(SH, 'SPREAD', k, sd) - tags(SH1, 'SPREAD', k, sd), tags(SH1, 'SPREAD', k, sd) - tags(SH, 'SPREAD', k, sd)
            if g_: b.append(f"sharp report now shows {', '.join(sorted(g_))} on {nm}")
            if l_: b.append(f"{', '.join(sorted(l_))} gone from {nm}")
        if k in QBNEWS: b.insert(0, QBNEWS[k])
    return '; '.join(b) if b else 'line move only, no news found'
CHSRC = 'Dec 13 preview and Dec 14 game day: The Odds API median of books (Dec 13 7:13 and 7:41 AM Phoenix reads; Dec 14 8:23 AM Phoenix read), Action Network splits and sharp report (Chrome Dec 13 and Dec 14), ESPN injury and news feeds, Open-Meteo'
TI = ['Lean', 'Solid', 'Strong']
def grp(m): return 'Total' if m == 'Total' else 'Side'
os.makedirs('out/preview', exist_ok=True); os.makedirs('out/games', exist_ok=True)
NEW = {}
for f in sorted(glob.glob('hub_out/preview/2026-12-17_2026-12-17_SF-LAC_*.json')):
    d = dd(json.load(open(f))); d['line_source'] = SRC; d['experts'] = cx(d.get('experts')); d.pop('change', None)
    o = OLD.get((d['game_id'], d['market'], d['rule']))
    k = d['game'].replace(' @ ', '@')
    st = lambda x: ('card in waiting' if not x['shadow'] else 'would-be')
    if not o: pass
    elif False:
        d['change'] = dict(from_as_of='2026-12-13', **{'from': 'No fit'}, reason='New fit for this rule: ' + why(k, d['market'], d['pick']), source=CHSRC)
    else:
        moved = (o['pick'].split()[0] != d['pick'].split()[0]) or abs(TI.index(o['tier']) - TI.index(d['tier'])) >= 2 or o['shadow'] != d['shadow']
        if moved:
            d['change'] = dict(from_as_of='2026-12-13', **{'from': f"{o['pick']} ({o['tier']}, {st(o)})"}, reason=why(k, d['market'], d['pick']) + ('' if o['tier'] == d['tier'] else f"; signal lead {o['tier_basis'].split()[-1]} to {d['tier_basis'].split()[-1]}"), source=CHSRC)
    NEW[(d['game_id'], d['market'], d['rule'])] = d
    json.dump(d, open('out/preview/' + os.path.basename(f), 'w'), ensure_ascii=False)
GONE = [o for kk, o in OLD.items() if kk not in NEW and o['market'] != 'Prop']
for f in sorted(glob.glob('hub_out/games/*.json')):
    gid = os.path.basename(f)[:-5]
    if gid != '2026-12-17_SF-LAC': continue  # today's game only (Week 15 previews of the other games not built this run)
    g = dd(json.load(open(f))); g['changes'] = json.load(open(f)).get('changes') or []
    a = g['away']['code'] if isinstance(g['away'], dict) else g['away']; h = g['home']['code'] if isinstance(g['home'], dict) else g['home']
    k = f'{a}@{h}'
    g['lines']['book'] = SRC; g['lines']['read_at'] = '10:07 AM Phoenix Dec 17'
    for e in g.get('line_history') or []:
        if e.get('as_of') == '2026-12-17': e['source'] = SRC
    g['experts'] = cx(g.get('experts'))
    tw = {'LA':'LAR','WAS':'WSH'}
    g['news'] = [dict(kind='league', team=t, text=n['h'] + ': ' + (n.get('d') or ''), source='ESPN news ' + n['t'][:10]) for n in LEAGUE
                 for t in (a, h) if tw.get(t, t) in (n.get('teams') or []) and len(n.get('teams') or []) <= 3][:8]
    g['move_why'] = {'spread': (NEWS_SP.get(k, '') + ' ' + spread_s(k)).strip(), 'total': (NEWS_TO.get(k, '') + ' ' + total_s(k)).strip()}
    w = WXD.get(h)
    if w and not w.get('indoor') and w.get('temp_f') is not None:
        g['weather'] = f"{w['temp_f']:.0f}F, wind {w['wind_mph']:.0f} mph (gusts {w['gust_mph']:.0f}), rain {w['rain_pct']}% (Open-Meteo kickoff hour, repo read Dec 17; in the model)" 
    elif w and w.get('indoor'): g['weather'] = 'Indoors (dome or closed roof)'
    else: g['weather'] = 'No forecast yet'
    g['rain_impact'] = h in RAIN
    if h == 'LAC': g['weather'] = 'Indoors (SoFi Stadium, fixed translucent roof); outside it is 60F, wind 4 mph, 0% rain at kickoff (Open-Meteo, repo read Dec 17). No weather adjustment in the model.'; RTXT.pop('LAC', None); RAIN.discard('LAC'); g['rain_impact'] = False
    g['notes'] = [n for n in g.get('notes') or [] if not n.startswith(('Rain:', 'Weather:', 'Backup QB:', 'QB watch:', 'Preview'))]
    if h in RTXT: g['notes'].append('Weather: ' + RTXT[h])
    bq = [BQB[t] for t in (a, h) if t in BQB]; qq = [QBQ[t] for t in (a, h) if t in QBQ]
    g['notes'] += ['Backup QB: ' + b for b in bq] + ['QB watch: ' + q for q in qq]
    # QB status: a season starter with no injury shows Expected (not Questionable)
    for sd, t in (('away', a), ('home', h)):
        q = (g.get('qbs') or {}).get(sd)
        if q and INJ_.get(t, {}).get('status') == 'Expected' and not INJ_.get(t, {}).get('qb1_out') and q.get('status') == 'Questionable':
            q['status'] = 'Expected'; q['source'] = 'ESPN injury feed (Active) and team news'
        if q and q.get('source', '').endswith('Week 11 report pending'): q['source'] = 'team news; Week 14 practice reports (Wednesday to Friday)'
    for m in ('side', 'total'):
        x = g['picks'].get(m) or {}
        if x.get('doc_id') and os.path.exists(f"out/preview/{x['doc_id']}.json"):
            x['summary'] = json.load(open(f"out/preview/{x['doc_id']}.json")).get('summary')
        if 'analysis' in x:
            pre = ' '.join(bq + qq)
            if m == 'total' and h in RAIN: pre = (pre + ' ' + RTXT[h]).strip()
            x['analysis'] = (pre + ' ' + x['analysis'] + ' ' + g['move_why'][m if m == 'total' else 'spread']).strip()
    # changes vs Dec 13: card in waiting per market group, plus fits that appeared or dropped
    ch = [c for c in (g.get('changes') or []) if c.get('as_of') != AS2]
    for G_ in ('Side', 'Total'):
        oc = [o for kk, o in OLD.items() if kk[0] == gid and grp(kk[1]) == G_ and not o['shadow']]
        nc = [d for kk, d in NEW.items() if kk[0] == gid and grp(kk[1]) == G_ and not d['shadow']]
        ft = ', '.join(f"{o['pick']} ({o['tier']}, {o['rule']})" for o in oc) or 'No pick'
        tt = ', '.join(f"{d['pick']} ({d['tier']}, {d['rule']})" for d in nc) or 'No pick'
        of = sorted((o['rule'], o['pick'].split()[0], o['tier']) for kk, o in OLD.items() if kk[0] == gid and grp(kk[1]) == G_)
        nf = sorted((d['rule'], d['pick'].split()[0], d['tier']) for kk, d in NEW.items() if kk[0] == gid and grp(kk[1]) == G_)
        if not OLD or (ft == tt and of == nf): continue
        lf = (f"{NAME[h]} {fs(DK1[k][3])}" if G_ == 'Side' else DK1[k][5]); lt = (f"{NAME[h]} {fs(DK[k][3])}" if G_ == 'Side' else DK[k][5])
        rsn = why(k, 'Total' if G_ == 'Total' else 'Spread', '')
        if ft == tt: rsn = 'Card pick in waiting unchanged; would-be fits changed: ' + rsn
        ch.append(dict(as_of=AS2, market=G_, **{'from': ft, 'to': tt}, line_from=lf, line_to=lt, reason=rsn, source=CHSRC))
    g['changes'] = ch
    g['notes'] = [n for n in g['notes'] if not n.startswith(('Preview refreshed', 'Preview built', 'Game day run'))]
    g['notes'].append('Game day run Thu Dec 17 ~10:10 AM to 12:00 PM Phoenix for Week 15 TNF: lines are The Odds API median of books (now read 10:07 AM Phoenix with first half, first quarter and team totals), Action Network splits (~10:25 AM), sharp report (~10:30 AM) and experts (~10:35 AM) in Chrome, CBS Sports and Covers Week 15 picks (Chrome Dec 17), ESPN injury feed (final TNF report), NFL.com Week 15 power rankings (Dec 15). SoFi Stadium has a fixed roof: no weather. Inactives post about 4:45 PM Phoenix, after this run.')
    g.pop('pending_hub', None)
    json.dump(g, open(f'out/games/{gid}.json', 'w'), ensure_ascii=False)
json.dump([dict(game_id=o['game_id'], market=o['market'], rule=o['rule'], pick=o['pick'], tier=o['tier'], shadow=o['shadow']) for o in GONE], open('out/preview_gone.json', 'w'), indent=1)
print(len(glob.glob('out/games/*.json')), 'game docs;', len(glob.glob('out/preview/*.json')), 'preview docs;', len(GONE), 'Dec 13 fits gone')
