"""Dec 2 run (10 AM; copied from post_dec01c; A101 option 2: NCAAW picks post without splits, line movement used in place of splits). Dec 1 CLOSE-OUT (Dec 1 9:40 AM; copied from post_dec01p: game day, lines posted, splits empty so every fit is would-be). Dec 1 PREVIEW run (built Nov 30 9:15 PM; copied from post_nov30; no-line games get preview none text, preview flag and line_history). Nov 30 run (copied from post_nov28). Nov 26 run (copied from post_nov25; started games keep a game doc with no picks). Nov 17 run (4:45 PM Odds API read, late start). Post step: drops games that tipped before the run, writes summaries from the run's data
(margin model, efficiency model, line moves, team stats ranks, last results), conflict text from the hub tier status records, rule keys and labels,
Odds API wording, no-pick text, line history, team stats. Reads ../hub_out, env HUB_GAMES, HUB_META, TS (team_stats.json.gz), STARTED (comma ids). Writes ../post17."""
import json, pathlib, os, gzip
W = pathlib.Path(__file__).parent.parent; O = W/'post02'; O.mkdir(exist_ok=True)
P = json.load(open(W/'hub_out'/'picks.json')); G = json.load(open(W/'hub_out'/'games.json'))
HG = pathlib.Path(os.environ['HUB_GAMES']); MM = json.load(open(os.environ['HUB_META'])); MM = MM.get('data', MM)
META = {r['key']: r for r in MM['rules']}; LAB = lambda k: META[k].get('label', k)
FAM = {'SPREAD_MOVE_1': 'SPREAD_MOVE', 'SPREAD_MOVE_05': 'SPREAD_MOVE', 'OVER_2': 'OVER', 'OVER_05': 'OVER'}
STARTED = set(x for x in os.environ.get('STARTED', '').split(',') if x)
NOW = os.environ.get('NOW', '2026-12-02 10:00 AM'); READ = os.environ.get('READ', '9:58 AM Dec 2')
TS = json.load(gzip.open(os.environ['TS']))
A101 = "No splits for women's games (A101): line movement used in place of splits."
def st(code):
    t = TS['teams'].get(TS['index'].get(code)); return {s['label']: s for s in (t['stats'] if t else [])}, (t['short'] if t else code)
def sfmt(code, lab):
    s, _ = st(code); x = s.get(lab)
    return f"{x['value']:g}{'%' if '%' in lab else ''} ({x['rank']}{'th' if 10 <= x['rank'] % 100 <= 20 else {1:'st',2:'nd',3:'rd'}.get(x['rank'] % 10, 'th')} of {x['of']})" if x else None
def mkt(item, market):
    lab = (item.get('label', '') + ' ' + item.get('detail', '')).lower()
    item['market'] = 'Game context' if any(k in lab for k in ('injur', 'home court', 'rest', 'form', 'backtest', 'neutral', 'travel')) else market
    return item
def gnum(s):
    try: return float(s.split()[-1])
    except Exception: return None
def mtxt(code, gid_d):
    s, nm = st(code); p, pa = sfmt(code, 'Points'), sfmt(code, 'Points allowed'); fg = sfmt(code, 'FG %')
    pp = (p.split(' (', 1) if p else None); bits = [f"scores {pp[0]} points per game ({pp[1]}" if p else None, f"allows {pa}" if pa else None, f"shoots {fg}" if fg else None]
    return f"{nm} " + ', '.join(b for b in bits if b) if any(bits) else ''
def ctx(d):
    A, H = d['away']['code'], d['home']['code']; sp = d['lines'].get('spread'); tot = d['lines'].get('total')
    hs = gnum(sp['home'].split()[0]) if sp else None; t = float(tot['over'].split()[0]) if tot else None
    mm = None
    for p in P:
        if p['id'].startswith(d['_gid'] + '_side_MODELEDGE') or p['id'].startswith(d['_gid'] + '_side'):
            mm = (p['data'].get('model') or {}).get('projection') if p['data']['rule'] == 'MODEL_EDGE' else mm
    return A, H, hs, t, mm
def EFAV(eff, A, H):
    code, n = eff.split()[0], float(eff.split()[1]); oth = H if code == A else A
    return (code if n < 0 else oth), abs(n)
def EMARG(eff, tm, A, H):
    f, n = EFAV(eff, A, H); return n if f == tm else -n
def summaries(gid, d):
    A, H, hs, t, _ = ctx(d)
    eff = d['model'].get('our_spread'); etot = d['model'].get('our_total')
    fav, dog = (H, A) if (hs or 0) < 0 else (A, H); ln = abs(hs or 0)
    mv = [m.replace('(DraftKings)', '(ESPN DraftKings)') for m in (d.get('moves') or [])]; mov = '; '.join(m for m in mv if m.startswith('Spread')); movt = '; '.join(m for m in mv if m.startswith('Total'))
    la, lh = d.get('trends', {}).get('away') or {}, d.get('trends', {}).get('home') or {}
    def last(tr, code):
        g = (tr or {}).get('games') or []
        return ', '.join(f"{'W' if x['pf'] > x['pa'] else 'L'} {x['pf']}-{x['pa']} vs {x['opp']}" for x in g[:3])
    return dict(movt=movt, A=A, H=H, fav=fav, dog=dog, ln=ln, t=t, eff=eff, etot=etot, mov=mov, la=last(la, A), lh=last(lh, H))
out_g, keep = [], []
for g in G:
    gid, d = g['id'], g['data']; d['_gid'] = gid
    if gid in STARTED: continue
    keep.append(gid)
for p in P:
    gid = '_'.join(p['id'].split('_')[:2])
    if gid in STARTED: continue
    d = p['data']; g = [x for x in G if x['id'] == gid][0]['data']; mk = d['market']; c = summaries(gid, g)
    d['reasons'] = [mkt(x, mk) for x in d['reasons']]; d['against'] = [mkt(x, mk) for x in d['against']]
    d['line_source'] = 'ESPN DraftKings line (credit pause, one book)'; d['rule_key'] = d['rule']; d['rule_label'] = LAB(d['rule']); d['rule_family'] = FAM.get(d['rule'], d['rule'])
    d['time_logged'] = READ; d['logged_at'] = NOW; d.pop('note', None)
    pk = d['pick']; tm = pk.split()[0]; proj = (d.get('model') or {}).get('projection'); oth = c['H'] if tm == c['A'] else c['A']
    if mk == 'Spread':
        why = [A101]
        if d['rule'].startswith('SPREAD_MOVE'): why.append(f"The spread moved toward {tm} since the open ({c['mov'] or 'ESPN DraftKings open vs latest'}).")
        if d['rule'] == 'MODEL_EDGE' and proj: why.append(f"Our margin model has {proj.split()[0] if gnum(proj) < 0 else oth if proj.split()[0]==tm else tm} by {abs(gnum(proj)):g}, against a line of {pk}.")
        if d['rule'] == 'EFF_SPREAD': why.append(f"Our efficiency model has {EFAV(c['eff'], c['A'], c['H'])[0]} by {EFAV(c['eff'], c['A'], c['H'])[1]:g}, against a line of {pk}.")
        why.append(mtxt(tm, gid) + '.')
        if (c['la'] if tm == c['A'] else c['lh']): why.append(f"Last games: {c['la'] if tm == c['A'] else c['lh']}.")
        ag = [mtxt(oth, gid) + '.']
        if d['rule'] != 'EFF_SPREAD' and c['eff'] and d.get('line') is not None and EMARG(c['eff'], tm, c['A'], c['H']) + d['line'] < 0: ag.insert(0, f"Our efficiency model has {EFAV(c['eff'], c['A'], c['H'])[0]} by {EFAV(c['eff'], c['A'], c['H'])[1]:g}, short of what {tm} needs at {pk}.")
        if d['rule'] != 'MODEL_EDGE' and proj and proj != c['eff']:
            pj = gnum(proj); pt = proj.split()[0]
            if (pt == tm and d['line'] is not None and (-(pj) < d['line'] if False else False)): pass
        d['summary'] = {'for': ' '.join(x for x in why if x.strip(' .')), 'against': ' '.join(x for x in ag if x and x.strip(' .')) or 'Nothing notable.'}
    elif mk == 'Moneyline':
        why = [A101, f"{tm} is the underdog at {d['price']:+d} and the moneyline has not moved since the open, which is the trigger for {LAB(d['rule'])}."]
        if proj: why.append(f"Our margin model has {proj} against a spread of {c['fav']} -{c['ln']:g}.")
        why.append(mtxt(tm, gid) + '.')
        d['summary'] = {'for': ' '.join(x for x in why if x.strip(' .')), 'against': mtxt(oth, gid) + '.'}
    else:
        side = tm.lower()
        why = [A101]
        if d['rule'].startswith('OVER'): why.append(f"The total rose since the open ({c['movt'] or 'ESPN DraftKings open vs latest'}).")
        ot = (d.get('model') or {}).get('open_total')
        if d['rule'].startswith('EARLY_') and ot is not None and c['etot']: why.append(f"Our efficiency model total is {float(c['etot']):g}, {abs(float(c['etot'])-ot):.1f} points {'below' if side=='under' else 'above'} the opening total of {ot:g} (ESPN DraftKings open).")
        if c['etot'] and not d['rule'].startswith('EARLY_'):
            et = float(c['etot'])
            (why if (et > c['t']) == (side == 'over') else []).append(f"Our efficiency model total is {et:g} against {c['t']:g}.")
        why.append(f"{mtxt(c['A'], gid)}; {mtxt(c['H'], gid)}.")
        ag = []
        if c['etot'] and (float(c['etot']) > c['t']) != (side == 'over'): ag.append(f"Our efficiency model total is {float(c['etot']):g}, on the other side of {c['t']:g}.")
        d['summary'] = {'for': ' '.join(why), 'against': ' '.join(ag) or 'Nothing notable.'}
    if d.get('shadow'):
        same = [q for q in P if not q['data'].get('shadow') and q['id'] != p['id'] and '_'.join(q['id'].split('_')[:2]) == gid and q['data']['market'] == mk and q['data']['pick'] == d['pick']]
        if same:
            cq = same[0]['data']; d['same_bet_as'] = same[0]['id']
            d['conflict'] = f"Same bet as the card pick ({LAB(cq['rule'])}, {cq['tier']} tier): one bet, one card pick. {LAB(d['rule'])} {d['tier']} keeps this pick in its own tier record."
            cq.setdefault('rules', [{'rule': cq['rule'], 'label': LAB(cq['rule']), 'tier': cq['tier']}]).append({'rule': d['rule'], 'label': LAB(d['rule']), 'tier': d['tier'], 'doc_id': p['id']})
    if d.get('shadow'):
        r = META[d['rule']]; tt = r['tiers'].get(d['tier'], {}); re_ = tt.get('real') or {}
        if re_.get('w') is None and re_.get('l') is None: why_ = 'no status record yet'
        elif tt.get('pending_on'): why_ = f"status record {re_['w']}-{re_['l']} {re_['u']:+.2f}u, {tt['pending_on'][0].lower() + tt['pending_on'][1:]}"
        else: why_ = f"status record red, {re_['w']}-{re_['l']} {re_['u']:+.2f}u"
        if not tt.get('on') and not d.get('conflict'): d['conflict'] = f"{LAB(d['rule'])} {d['tier']} tier is turned off ({why_}), so this fit is logged as a would-be pick."
    d['_id'] = p['id']; p['data'] = d; json.dump({k: v for k, v in d.items() if k != '_id'}, open(O/f"{p['id']}.json", 'w'))
P2 = [p for p in P if '_'.join(p['id'].split('_')[:2]) not in STARTED]
json.dump(P2, open(O/'picks.json', 'w'))
for p in P2: json.dump({k: v for k, v in p['data'].items() if k != '_id'}, open(O/f"{p['id']}.json", 'w'))
for p in P2: print(p['id'], p['data']['pick'], p['data']['tier'], '|', p['data']['summary']['for'][:160], '|', p['data']['summary']['against'][:120], '|', (p['data'].get('conflict') or 'CARD')[:100])

# ---------- game docs (every Top 25 game today; started games get "Game started before the run posted picks")
STARTED_NOTE = 'Game started before the run posted picks'
PB = {}
for p in P2: PB.setdefault('_'.join(p['id'].split('_')[:2]), []).append(p['data'])
for g in G:
    gid, d = g['id'], g['data']; d.pop('_gid', None); A, H = d['away']['code'], d['home']['code']; c = summaries(gid, dict(d, _gid=gid))
    for k in ('side', 'side_against'): d['reasons'][k] = [mkt(x, 'Spread') for x in d['reasons'].get(k, [])]
    for k in ('total', 'total_against'): d['reasons'][k] = [mkt(x, 'Total') for x in d['reasons'].get(k, [])]
    eff, etot = d['model'].get('our_spread'), d['model'].get('our_total')
    sa = f"{mtxt(A, gid)}. {mtxt(H, gid)}. The line is {c['fav']} -{c['ln']:g}; our efficiency model has {EFAV(eff, A, H)[0]} by {EFAV(eff, A, H)[1]:g}." if eff and c['ln'] else ''
    ta = f"The total is {c['t']:g}; our efficiency model total is {float(etot):g}." if etot and c['t'] else ''
    for kind, mk in (('side', 'Spread'), ('total', 'Total')):
        if gid in STARTED:
            d['picks'][kind] = {'none': STARTED_NOTE, 'analysis': sa if kind == 'side' else ta}; continue
        fits = [x for x in PB.get(gid, []) if x['market'] == mk]
        cards = [x for x in fits if not x.get('shadow')]
        if cards:
            cp = cards[0]; ent = d['picks'].get(kind) if isinstance(d['picks'].get(kind), dict) and d['picks'][kind].get('pick') else {}
            ent.update(pick=cp['pick'], price=cp['price'], tier=cp['tier'], rule_label=LAB(cp['rule']), doc_id=cp.get('_id') or ent.get('doc_id'), summary=cp['summary'])
            d['picks'][kind] = ent; continue
        if not (d['lines'].get('spread') if kind == 'side' else d['lines'].get('total')):
            d['picks'][kind] = {'preview': True, 'as_of': '2026-11-30', 'none': f"Preview: picks post on game day. No {'spread' if kind == 'side' else 'total'} was posted for this game when the preview read the lines ({READ} Phoenix): ESPN shows no DraftKings line and Action Network lists no opener yet, so no rule can fire tonight.",
                                'analysis': (f"{mtxt(A, gid)}. {mtxt(H, gid)}. Our efficiency model has {EFAV(eff, A, H)[0]} by {EFAV(eff, A, H)[1]:g}." if kind == 'side' and eff else f"Our efficiency model total is {float(etot):g}." if etot else '')}
            continue
        if fits:
            txt = '; '.join(f"{LAB(x['rule'])} ({x['pick']}, {x['tier']} tier)" for x in fits)
            none = f"Rules that fit: {txt}. Each of those tiers is turned off under the status policy, so they are logged as would-be picks and the card has no {'side' if kind == 'side' else 'total'} in this game."
        else:
            none = ("No spread rule fits: the spread has not moved since the open and neither model gap reaches a rule threshold." if kind == 'side'
                    else "No total rule fits: the total has not moved since the open and our model total is close to the posted number.")
        d['picks'][kind] = {'none': none, 'analysis': sa if kind == 'side' else ta}
    d['lines']['book'] = 'ESPN DraftKings line (credit pause, one book)'; d['lines']['read_at'] = READ
    d['lines']['openers'] = (d['lines'].get('openers') or '').replace('DraftKings', 'ESPN DraftKings open')
    d['lines']['periods_note'] = 'No period lines (1H, 2H, quarters) posted (credit pause: no period lines) for these women\'s games.'
    d['moves'] = [m.replace('(DraftKings)', '(ESPN DraftKings)') for m in d.get('moves', [])]
    d['notes'] = [n for n in d['notes'] if not n.startswith('Signal score') and 'texas222' not in n and n != 'OK']
    d['notes'].append("Run Dec 2, 10:00 AM Phoenix. Lines: ESPN DraftKings, one book (credit pause), opener 7:43 AM, latest 9:58 AM. Action Network (read in Chrome Dec 2, 10:05 AM) shows its own opener and line but no ticket or money splits (N/A for every women's game), a sharp report still on Dec 1 games, and no expert picks. No splits for women's games (A101): line movement is used in place of splits.")
    d['notes'].append('Injuries: the ESPN injury feed lists no NCAAW injuries for either team; no starter changes found in the data feed.')
    if gid in STARTED: d['notes'].append(f"{STARTED_NOTE}.")
    d['model'].setdefault('adjustments', []); d['model']['adjustments_note'] = 'No absences reported for either team; no adjustment applied.'
    sp, tot = d['lines'].get('spread'), d['lines'].get('total')
    if not (sp or tot):
        d['line_history'] = [dict(as_of='2026-11-30', spread=None, total=None, ml_away=None, ml_home=None, source='No line posted at the preview read (ESPN DraftKings, Action Network), 9:15 PM Nov 30')]
    if sp and tot:
        d['line_history'] = [dict(as_of=NOW, spread=f"{sp['home'].split()[0]} {H}", total=tot['over'].split()[0], ml_away=(d['lines'].get('moneyline') or {}).get('away'), ml_home=(d['lines'].get('moneyline') or {}).get('home'), source='ESPN DraftKings line (credit pause, one book)')]
    d['pick_history'] = [dict(as_of='2026-12-02', market=x['market'], pick=x['pick'], price=x['price'], line=x.get('line'), tier=x['tier'], rule=x['rule'], shadow=x.get('shadow', False)) for x in PB.get(gid, [])]
    for sd in ('away', 'home'):
        ts = TS['teams'].get(TS['index'].get(d[sd]['code']))
        if ts: d[sd]['stats'] = ts['stats']
    d['flags'] = []; d['preview'] = False; d['as_of'] = '2026-12-02'; d.setdefault('changes', [])
    out_g.append({'id': gid, 'data': d}); json.dump(d, open(O/f"{gid}.json", 'w'))
json.dump(out_g, open(O/'games.json', 'w'))
for g in out_g: print(g['id'], {k: v.get('none', '')[:150] for k, v in g['data']['picks'].items()}, '|', g['data']['picks']['side'].get('analysis', '')[:200])
