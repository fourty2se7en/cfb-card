

"""Nov 30 NFL MNF CAR@TB game day pick docs from the as_of 2026-11-30 preview docs, change entries vs Nov 28 previews, game doc. Writes out/hub_ops.json, out/ledger_only.json and out/picks/."""
import json, glob, os, re
W = '/home/claude/season/nfl/nov30'; os.chdir(W)
NOW = '2026-11-30 10:05 AM Phoenix'
SRC = 'ESPN DraftKings line (credit pause, one book)'
PULL = '2026-11-30 ~9:44 AM Phoenix'
TODAY = ['2026-11-30_CAR-TB']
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
 '2026-11-30_CAR-TB': {
  'spread': "Tampa Bay opened -3.5 at both DraftKings and the Action Network lookahead (the openers agree), sat at -3 (-107) from Nov 25 to Nov 28, and is back to -3.5 (-105) at DraftKings this morning, with the Tampa Bay moneyline from -159 to -188. No injury, trade or lineup news explains it: both starting quarterbacks (Bryce Young, Baker Mayfield) carry no designation, and the late injury news cuts both ways (Tampa Bay ruled out S Antoine Winfield Jr. and CB Josh Hayes and put CB Benjamin Morrison on IR; Carolina ruled out LBs Bobby Okereke and Patrick Jones II; ESPN injury feed Nov 28 and 29). It reads as market driven: 63% of spread tickets are on Carolina, but the money is closer (53%) and the Action Network sharp report now shows sharp action and big money on Tampa Bay -3.5, so the book moved toward the side the bigger bettors took. Inactives post about 90 minutes before kickoff (about 4:45 PM Phoenix), after this run.",
  'total': "The total opened 44.5 at DraftKings and the Action Network lookahead (the openers agree) and has sat at 43.5 since Nov 25. 78% of tickets and 81% of the money are on the Over, while the sharp report shows sharp action on the Under, so the number is holding below the opener despite one sided public Over money. Raymond James Stadium is forecast at 69F with 4 mph wind (gusts to 15) and a 10% rain chance at kickoff (Open-Meteo, repo read 7:43 AM Phoenix), so weather is not a factor."}}

# Nov 26 preview vs today
def prev(gid):
    out = {}
    for f in glob.glob(f'{HUB}/preview/2026-11-28_{gid}_*.json'):
        if '_prop_' in f: continue
        d = json.load(open(f)); out[os.path.basename(f)[11 + len(gid) + 1:-5]] = d
    return out

ops, led_only, summ, cardg, chg_all = [], [], [], [], {}
os.makedirs('out/picks', exist_ok=True)
for gid in TODAY:
    P = prev(gid); seen = set(); chg = []
    for f in sorted(glob.glob(f'hub_out/preview/2026-11-30_{gid}_*.json')):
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
            if d['rule'] in ('fav_ml', 'spread'):
                why = ("The Tampa Bay signal lead rose from 1 to 3: the Nov 30 sharp report adds big money on Tampa Bay to the sharp action it showed on Nov 28, so the game now fits the Lead 2+ moneyline and Lead 3+ spread rules (Solid tier, both off, so these are would-be picks) instead of the Lead 1 moneyline rule. " + MOVE[gid]['spread'])
            d['change'] = {'from_as_of': '2026-11-28', 'from': frm, 'reason': why, 'source': 'ESPN DraftKings lines 9:20 AM (odds now_1620), Action Network splits ~9:40 AM and sharp report ~9:42 AM Phoenix Nov 30'}
            chg.append(dict(as_of='2026-11-30', market=d['market'], **{'from': frm, 'to': to}, line_from=(o or {}).get('line'), line_to=d.get('line'), reason=why, source=d['change']['source']))
        elif o is not None:
            d['change'] = {'from_as_of': '2026-11-28', 'from': f"{o['pick']} {o.get('price')} ({o.get('tier')})", 'reason': 'Same pick as the Nov 28 preview: ' + MOVE[gid][mk], 'source': 'Nov 28 preview'}
        d = dd(d)
        json.dump(d, open(f'out/picks/{i}.json', 'w'), ensure_ascii=False)
        if not d.get('shadow'): cardg.append((i, d))
        summ.append((i, d['pick'], d['price'], d['rule'], d['tier'], 'wb' if d.get('shadow') else 'CARD', 'change' if d.get('change', {}).get('from', '').startswith('No') or 'Same' not in d.get('change', {}).get('reason', 'Same') else ''))
    for key, o in P.items():
        if key in seen: continue
        mk = 'total' if o['market'] == 'Total' else 'spread'
        frm = f"{o['pick']} {o.get('price')} ({o.get('tier')}, {'would-be' if o.get('shadow') else 'card'})"
        why = MOVE[gid][mk]
        if o['rule'] == 'MODEL_ONLY_SPREAD':
            why = "Tampa Bay moved from -3 to -3.5 at DraftKings. Our model still makes it Tampa Bay by 4.0, but Tampa Bay covers -3.5 in about 51.5% of 20,000 simulations (no push at -3.5), short of the 52.2% the model only spread rule needs (51.2% break even at -105 plus a 1 point edge); at -3 a landing on the key number 3 was a push, not a loss. So the Nov 28 preview card pick on Tampa Bay -3 drops. " + why
        if o['rule'] == 'fav_ml_l1':
            why = "The Tampa Bay signal lead rose from 1 to 3 (big money on Tampa Bay joins sharp action in the sharp report), so the game moved up to the Lead 2+ moneyline rule (fav_ml, Solid, off): the Lead 1 rule only covers games the stricter rule misses. " + why
        chg.append(dict(as_of='2026-11-30', market=o['market'], **{'from': frm, 'to': f"No pick ({o['rule']} no longer fits)"}, line_from=o.get('line'), line_to=None, reason=why, source='ESPN DraftKings lines 9:20 AM and Action Network ~9:42 AM Phoenix Nov 30'))
        summ.append((f"{gid}_{key}", o['pick'], o.get('price'), o['rule'], o.get('tier'), 'DROPPED', 'vs Nov 28'))
    chg_all[gid] = chg

for i, d in cardg: pass
# game docs for today's games
news = {g: json.load(open(f'news/{g}.json')) for g in TODAY}
WX = {'2026-11-30_CAR-TB': ('69F, wind 4 mph (gusts 15), rain 10%', False,
      'Raymond James Stadium is forecast at 69F with 4 mph wind (gusts to 15 mph) and a 10% rain chance with no measurable rain at kickoff (Open-Meteo kickoff hour, repo file season/data/espn/nfl/2026-11-30/weather.json.gz read 14:43 UTC), so this is not a rain or wind game.')}
for gid in TODAY:
    gd = dd(json.load(open(f'hub_out/games/{gid}.json')))
    hubg = json.load(open(f'{HUB}/games/{gid}.json'))
    gd['props'] = hubg.get('props') or []
    if hubg.get('props_note'): gd['props_note'] = hubg['props_note']
    gd['experts'] = cx(gd.get('experts'))
    gd['news'] = news[gid].get('news', [])
    gd['lines']['book'] = SRC; gd['lines']['read_at'] = '9:20 AM'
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
    gd['changes'] = [c for c in gd.get('changes') or [] if c.get('as_of') != '2026-11-30'] + chg_all[gid]
    gd['notes'] = (gd.get('notes') or []) + ['Game day run Nov 30 ~10:05 AM Phoenix: ESPN DraftKings lines 9:20 AM (credit pause, one book; no first half lines or team totals), Action Network splits (~9:40 AM), sharp report (~9:42 AM) and experts (~9:44 AM). Inactives post about 4:45 PM Phoenix, after this run.']
    gd['status'] = 'scheduled'; gd.pop('preview_note', None)
    ops.append({'op': 'set', 'path': f'sports/nfl/games/{gid}', 'data': gd})

# preview docs and preview game docs (rest of Week 12): ledger only
RAIN = {'CIN': (True, 'Rain at kickoff (80%, about 4 mm in the hour, 100% the next two hours; 51F, 10 mph wind): it favors the run game and the Under and is a risk for passing and receiving props.'),
        'SF': (True, 'Rain chances of 61% through the game window (66F, 10 mph wind, little measurable rain) with Brock Purdy Questionable (ankle) and RT Colton McKivitz on IR: a sloppier game favors the run and the Under.'),
        'CLE': (True, 'Steady rain is forecast at kickoff (100%, about 1.5 mm an hour, 49F, 10 mph wind): it favors the run game and the Under and trims the passing props.')}
for f in sorted(glob.glob('hub_out/games/*.json')):
    gid = os.path.basename(f)[:-5]
    if gid[:10] <= '2026-11-30': continue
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
for f in sorted(glob.glob('hub_out/preview/2026-11-30_*.json')):
    i = os.path.basename(f)[:-5]
    if any(t in i for t in TODAY): continue
    d = dd(json.load(open(f))); d['experts'] = cx(d.get('experts'))
    d['line_source'] = 'The Odds API props read (props_open)' if d.get('market') == 'Prop' else SRC
    led_only.append(('sports/nfl/preview', i, d))
json.dump(ops, open('out/hub_ops.json', 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump([[c, i, d] for c, i, d in led_only], open('out/ledger_only.json', 'w'), ensure_ascii=False)
for s in summ: print(*s)
print(len(ops), 'game ops;', len(glob.glob('out/picks/*.json')), 'pick docs;', len(led_only), 'ledger only')
