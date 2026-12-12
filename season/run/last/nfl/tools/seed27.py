"""Nov 27 NFL (Black Friday, Week 12): game day pick docs for DEN@PIT from the as_of 2026-11-27 preview docs,
change entries vs the Nov 26 previews, game doc DEN-PIT, preview docs and preview game docs
for the rest of Week 12 (ledger only). Writes out/hub_ops.json, out/ledger_only.json and out/picks/ (for writeups.py)."""
import json, glob, os, re
W = '/home/claude/season/nfl/nov27'; os.chdir(W)
NOW = '2026-11-27 10:00 AM Phoenix'
SRC = 'ESPN DraftKings line (credit pause, one book)'
PULL = '2026-11-27 ~9:44 AM Phoenix'
TODAY = ['2026-11-27_DEN-PIT']
HUB = W + '/hub/sports/nfl'

def dd(s):
    if isinstance(s, str):
        for a in ('so this is a would-be pick only', 'so this would be a would-be pick only'):
            while f', {a}, {a}' in s: s = s.replace(f', {a}, {a}', f', {a}')
        return s.replace('led by the Aaron Rodgers trade to None', 'led by Pittsburgh releasing Aaron Rodgers').replace('The Odds API median of books', SRC).replace('Odds API median of books', SRC)
    if isinstance(s, dict): return {k: dd(v) for k, v in s.items()}
    if isinstance(s, list): return [dd(v) for v in s]
    return s

def cx(L):
    out = []
    for e in L or []:
        e = {k: e.get(k) for k in ('name', 'platform', 'pick', 'market', 'side', 'price', 'record', 'card_record', 'url', 'list_url') if e.get(k) is not None}
        e['pulled_at'] = PULL; out.append(e)
    return out

MOVE = {
 '2026-11-27_DEN-PIT': {
  'spread': "Pittsburgh opened +1.5 (DraftKings and Action Network lookahead, both agree) and is +4.5 now at DraftKings, a 3 point move toward Denver. The opener assumed Aaron Rodgers: Pittsburgh released him on Nov 25 and Mason Rudolph starts Friday (ESPN transactions Nov 25; ESPN injury feed and Steelers official site Nov 26), which our model values at 3.0 points. Pittsburgh also ruled out OLB Alex Highsmith (ankle) and G Gennings Dunker went on IR (Steelers official site via ESPN injury feed, Nov 26 and 27); Denver is without RB J.K. Dobbins (suspended one game, ESPN transactions Nov 24) and S Taylor Rapp (quadriceps, out). The public followed the move: 83% of spread tickets and 79% of the money are on Denver, while the sharp report shows sharp action and the model projection tag on Pittsburgh +4.5.",
  'total': "The total opened 41.5 at DraftKings (39.5 Action Network, so the openers do not agree) and is 37.5 now (36.5 on Nov 26). The drop came with the quarterback change (Rudolph for Rodgers, ESPN transactions Nov 25) and Denver losing its lead back J.K. Dobbins to a suspension, plus a cold, windy forecast at Acrisure Stadium (38F, 14 mph wind, 37% rain at kickoff; Open-Meteo read Nov 27). 75% of tickets and 70% of the money are on the Over at 37.5, while the sharp report shows sharp action and PRO systems on the Under: the market is lower than the public wants."}}

# Nov 26 preview vs today
def prev(gid):
    out = {}
    for f in glob.glob(f'{HUB}/preview/2026-11-26_{gid}_*.json'):
        if '_prop_' in f: continue
        d = json.load(open(f)); out[os.path.basename(f)[11 + len(gid) + 1:-5]] = d
    return out

ops, led_only, summ, cardg, chg_all = [], [], [], [], {}
os.makedirs('out/picks', exist_ok=True)
for gid in TODAY:
    P = prev(gid); seen = set(); chg = []
    for f in sorted(glob.glob(f'hub_out/preview/2026-11-27_{gid}_*.json')):
        if '_prop_' in f: continue
        d = json.load(open(f)); i = os.path.basename(f)[11:-5]; key = i[len(gid) + 1:]; seen.add(key)
        for k in ('as_of', 'preview', 'game_date', 'change'): d.pop(k, None)
        d.update(date=gid[:10], result='pending', final='', issued=NOW, team=d['pick'].split()[0], line_source=SRC)
        d['reasons'] = [{k: v for k, v in r.items() if k != 'source' or r.get('points')} for r in d.get('reasons') or []]
        d['against'] = [{k: v for k, v in r.items() if k != 'source' or r.get('points')} for r in d.get('against') or []]
        if d.get('shadow') and not d.get('conflict'): d['conflict'] = d.pop('tier_status', '') or 'Tier is off'
        else: d.pop('tier_status', None)
        d['experts'] = cx(d.get('experts'))
        mk = 'total' if d['market'] == 'Total' else 'spread'
        o = P.get(key)
        state = lambda x: (x['pick'], x.get('price'), x.get('tier'), 'would-be' if x.get('shadow') else 'card')
        if o is None or state(o)[0].split()[0] != d['pick'].split()[0] or o.get('tier') != d['tier'] or bool(o.get('shadow')) != bool(d.get('shadow')):
            frm = 'No fit' if o is None else f"{o['pick']} {o.get('price')} ({o.get('tier')}, {'would-be' if o.get('shadow') else 'card'})"
            to = f"{d['pick']} {d['price']} ({d['tier']}, {'would-be' if d.get('shadow') else 'card'})"
            why = MOVE[gid][mk]
            if d['rule'] in ('spread', 'dog_spread', 'dog_ml') and gid.endswith('DEN-PIT'):
                why = ("The Pittsburgh signal lead rose from 3 to 4: the big money tag on Denver in the Nov 26 sharp report is gone, while sharp action and the model projection tag stay on Pittsburgh, so this fit moved from the Solid to the Strong tier (both off, so it stays a would-be pick). " + MOVE[gid]['spread'])
            d['change'] = {'from_as_of': '2026-11-26', 'from': frm, 'reason': why, 'source': 'ESPN DraftKings lines 9:35 AM, Action Network splits and sharp report ~9:42 AM Phoenix Nov 27'}
            chg.append(dict(as_of='2026-11-27', market=d['market'], **{'from': frm, 'to': to}, line_from=(o or {}).get('line'), line_to=d.get('line'), reason=why, source=d['change']['source']))
        elif o is not None:
            d['change'] = {'from_as_of': '2026-11-26', 'from': f"{o['pick']} {o.get('price')} ({o.get('tier')})", 'reason': 'Same pick as the Nov 26 preview: ' + MOVE[gid][mk], 'source': 'Nov 26 preview'}
        d = dd(d)
        json.dump(d, open(f'out/picks/{i}.json', 'w'), ensure_ascii=False)
        if not d.get('shadow'): cardg.append((i, d))
        summ.append((i, d['pick'], d['price'], d['rule'], d['tier'], 'wb' if d.get('shadow') else 'CARD', 'change' if d.get('change', {}).get('from', '').startswith('No') or 'Same' not in d.get('change', {}).get('reason', 'Same') else ''))
    for key, o in P.items():
        if key in seen: continue
        mk = 'total' if o['market'] == 'Total' else 'spread'
        frm = f"{o['pick']} {o.get('price')} ({o.get('tier')}, {'would-be' if o.get('shadow') else 'card'})"
        why = MOVE[gid][mk]
        if o['rule'] == 'MODEL_ONLY_SPREAD' and gid.endswith('DEN-PIT'):
            why = "Denver's price at -4.5 went from -104 to -114 at DraftKings. Our model still makes it Denver by 5.6, but Denver covers in about 52.5% of 20,000 simulations (47% Pittsburgh, the rest pushes), short of the 53.3% the -114 price needs plus the 1 point edge the model only spread rule requires, so the card pick on Denver -4.5 drops. " + why
        chg.append(dict(as_of='2026-11-27', market=o['market'], **{'from': frm, 'to': f"No pick ({o['rule']} no longer fits)"}, line_from=o.get('line'), line_to=None, reason=why, source='ESPN DraftKings lines 9:35 AM and Action Network ~9:42 AM Phoenix Nov 27'))
        summ.append((f"{gid}_{key}", o['pick'], o.get('price'), o['rule'], o.get('tier'), 'DROPPED', 'vs Nov 26'))
    chg_all[gid] = chg

for i, d in cardg: pass
# game docs for today's games
news = {g: json.load(open(f'news/{g}.json')) for g in TODAY}
WX = {'2026-11-27_DEN-PIT': ('38F, wind 14 mph, rain 37% (no measurable rain in the kickoff hour)', False,
      'Acrisure Stadium is forecast at 38F with 14 mph wind and a 37% rain chance at kickoff but no measurable rain in the hour (Open-Meteo, read Nov 27 9:45 AM Phoenix), so this is not a rain game; the 14 mph wind is the weather factor and has favored unders (validated wind signal).')}
for gid in TODAY:
    gd = dd(json.load(open(f'hub_out/games/{gid}.json')))
    hubg = json.load(open(f'{HUB}/games/{gid}.json'))
    gd['props'] = hubg.get('props') or []
    if hubg.get('props_note'): gd['props_note'] = hubg['props_note']
    gd['experts'] = cx(gd.get('experts'))
    gd['news'] = news[gid].get('news', [])
    gd['lines']['book'] = SRC; gd['lines']['read_at'] = '9:35 AM'
    if gid == '2026-11-27_CHI-DET':
        gd['status'] = 'in progress'
        gd['picks'] = {'side': {'none': 'Kicked off at 11:00 AM Phoenix, before this run (12:40 PM); no game picks issued.', 'analysis': (gd['picks'].get('side') or {}).get('analysis', '')},
                       'total': {'none': 'Kicked off at 11:00 AM Phoenix, before this run (12:40 PM); no game picks issued.', 'analysis': (gd['picks'].get('total') or {}).get('analysis', '')}}
        gd['notes'] = (gd.get('notes') or []) + ['Started before the Nov 26 game day run (11:00 AM kickoff): no game picks; the 10:35 AM props task logged 11 props (6 card, 5 would-be).']
        gd['rain_impact'] = False; gd['weather'] = 'Indoor (Ford Field)'
        ops.append({'op': 'set', 'path': f'sports/nfl/games/{gid}', 'data': gd}); continue
    gd['move_why'] = MOVE[gid]
    w, ri, txt = WX[gid]; gd['weather'] = w; gd['rain_impact'] = ri
    pk = gd['picks']
    for m in ('side', 'total'):
        x = pk.get(m) or {}
        for k in ('preview', 'as_of'): x.pop(k, None)
        cd = [(i, d) for i, d in cardg if i.startswith(gid) and (d['market'] == 'Total') == (m == 'total')]
        wb = x.get('would_be') or []
        if cd:
            i, d = cd[0]
            pk[m] = {'pick': d['pick'], 'price': d['price'], 'tier': d['tier'], 'rule_label': d['rule_label'], 'doc_id': i, 'market': d['market'], 'summary': d.get('summary'), 'would_be': wb}
        else:
            mk = 'total' if m == 'total' else 'spread'
            pk[m] = {'none': 'No rule tier that is on fits this market on the game day read. ' + ('Would-be fits (tiers off): ' + '; '.join(f"{w_['pick']} ({w_['rule']}, {w_['tier']})" for w_ in wb) + '.' if wb else ''),
                     'analysis': ((x.get('analysis') or x.get('none') or '') + ' ' + MOVE[gid][mk]).strip(), 'would_be': wb}
            pk[m]['analysis'] = re.sub(r'Picks post on game day \([^)]*\)\. ?', '', pk[m]['analysis'])
    if txt: gd['notes'] = [n for n in gd.get('notes') or [] if not n.startswith(('Rain:', 'Weather:'))] + ['Weather: ' + txt]
    gd['changes'] = [c for c in gd.get('changes') or [] if c.get('as_of') != '2026-11-27'] + chg_all[gid]
    gd['notes'] = (gd.get('notes') or []) + ['Game day picks posted Nov 27 ~10:00 AM Phoenix: ESPN DraftKings lines 9:35 AM (credit pause, one book; no first half lines or team totals), Action Network splits (~9:40 AM), sharp report (~9:42 AM) and experts (~9:44 AM).']
    gd['status'] = 'scheduled'; gd.pop('preview_note', None)
    ops.append({'op': 'set', 'path': f'sports/nfl/games/{gid}', 'data': gd})

# preview docs and preview game docs (rest of Week 12): ledger only
RAIN = {'CIN': (True, 'Rain at kickoff (80%, about 4 mm in the hour, 100% the next two hours; 51F, 10 mph wind): it favors the run game and the Under and is a risk for passing and receiving props.'),
        'SF': (True, 'Rain chances of 61% through the game window (66F, 10 mph wind, little measurable rain) with Brock Purdy Questionable (ankle) and RT Colton McKivitz on IR: a sloppier game favors the run and the Under.'),
        'CLE': (True, 'Steady rain is forecast at kickoff (100%, about 1.5 mm an hour, 49F, 10 mph wind): it favors the run game and the Under and trims the passing props.')}
for f in sorted(glob.glob('hub_out/games/*.json')):
    gid = os.path.basename(f)[:-5]
    if gid[:10] == '2026-11-27' or gid[:10] < '2026-11-27': continue
    g = dd(json.load(open(f)))
    h = gid.split('-')[-1]
    g['lines']['book'] = SRC
    g['experts'] = cx(g.get('experts'))
    if g.get('weather'):
        ri, txt = RAIN.get(h, (False, None)); g['rain_impact'] = ri
        if txt: g['notes'] = [n for n in g.get('notes') or [] if not n.startswith('Rain:')] + ['Rain: ' + txt + ' (Open-Meteo forecast read Nov 27.)']
    else:
        g['rain_impact'] = False
    led_only.append(('sports/nfl/games', gid, g))
for f in sorted(glob.glob('hub_out/preview/2026-11-27_*.json')):
    i = os.path.basename(f)[:-5]
    if any(t in i for t in TODAY): continue
    d = dd(json.load(open(f))); d['experts'] = cx(d.get('experts'))
    d['line_source'] = 'The Odds API props read (props_open)' if d.get('market') == 'Prop' else SRC
    led_only.append(('sports/nfl/preview', i, d))
json.dump(ops, open('out/hub_ops.json', 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump([[c, i, d] for c, i, d in led_only], open('out/ledger_only.json', 'w'), ensure_ascii=False)
for s in summ: print(*s)
print(len(ops), 'game ops;', len(glob.glob('out/picks/*.json')), 'pick docs;', len(led_only), 'ledger only')
