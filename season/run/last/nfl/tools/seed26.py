"""Nov 26 NFL (Thanksgiving, Week 12): game day pick docs for PHI@DAL and KC@BUF from the as_of 2026-11-26 preview docs,
change entries vs the Nov 25 previews, game docs (PHI-DAL, KC-BUF, CHI-DET started), preview docs and preview game docs
for the rest of Week 12 (ledger only). Writes out/hub_ops.json, out/ledger_only.json and out/picks/ (for writeups.py)."""
import json, glob, os, re
W = '/home/claude/season/nfl/nov26'; os.chdir(W)
NOW = '2026-11-26 12:40 PM Phoenix'
SRC = 'ESPN DraftKings line (credit pause, one book)'
PULL = '2026-11-26 ~11:50 AM Phoenix'
TODAY = ['2026-11-26_PHI-DAL', '2026-11-26_KC-BUF']
HUB = W + '/hub/sports/nfl'

def dd(s):
    if isinstance(s, str):
        for a in ('so this is a would-be pick only', 'so this would be a would-be pick only'):
            while f', {a}, {a}' in s: s = s.replace(f', {a}, {a}', f', {a}')
        return s.replace('The Odds API median of books', SRC).replace('Odds API median of books', SRC)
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
 '2026-11-26_PHI-DAL': {
  'spread': "Dallas opened -1.5 (DraftKings and Action Network; FanDuel posted the same Cowboys -1.5 lookahead line in May, SI May 13, 2026, before the season) and is -8.5 now, a 7 point move. The opener assumed Jalen Hurts: he is on IR with blood clots and third string Joe Milton III starts for Philadelphia (Eagles official site and theScore; ESPN injury feed Nov 26), while Dak Prescott threw four touchdowns in a 51-30 win over Tennessee on Sunday. Today 56% of tickets and 57% of the money are on Dallas, and the sharp report shows sharp action and the top experts tag on Dallas too.",
  'total': "The total opened 49.5 at DraftKings and Action Network, dipped to 48 on Nov 25 and is back to 49.5. Dallas is without TE Jake Ferguson, WR Jonathan Mingo and S P.J. Locke, and Philadelphia without CB Jonathan Jones and LB Arnold Ebiketie (ESPN injury feed Nov 26). 92% of tickets and 93% of the money are on the Under, while the sharp report shows sharp action on the Over: the move back up is market driven against the public."},
 '2026-11-26_KC-BUF': {
  'spread': "Buffalo opened -2.5 (DraftKings and Action Network lookahead) and is -3 now. Kansas City ruled out RB Kenneth Walker III (groin), OT Jaylon Moore and DT Omarr Norman-Lott; Buffalo lists TE Dalton Kincaid, CB Christian Benford and G O'Cyrus Torrence Questionable (ESPN injury feed Nov 26). 60% of spread tickets and 63% of the money are on Kansas City +3; the top experts tag sits on Kansas City.",
  'total': "The total opened 49.5 at DraftKings (50.5 Action Network) and is 45.5 now, a 4 point drop. Open-Meteo has rain at kickoff in Orchard Park (100%, about 7 mm in the hour) with 18 mph wind and 36F, and Kansas City is without Kenneth Walker III. 68% of tickets but 80% of the money are on the Under, with big money and PRO systems on the Under; the model projection tag sits on the Over."}}

# Nov 25 preview vs today
def prev(gid):
    out = {}
    for f in glob.glob(f'{HUB}/preview/2026-11-25_{gid}_*.json'):
        if '_prop_' in f: continue
        d = json.load(open(f)); out[os.path.basename(f)[11 + len(gid) + 1:-5]] = d
    return out

ops, led_only, summ, cardg, chg_all = [], [], [], [], {}
os.makedirs('out/picks', exist_ok=True)
for gid in TODAY:
    P = prev(gid); seen = set(); chg = []
    for f in sorted(glob.glob(f'hub_out/preview/2026-11-26_{gid}_*.json')):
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
            if d['rule'] in ('MODEL_ONLY_TOTAL', 'over_l3') and gid.endswith('PHI-DAL'):
                why = ("The total went from 48 back to 49.5 and the Over's signal lead rose to 3 (sharp action on the Over against 92% of Under tickets), so the pick moved from the Lean tier, which is on, to the Solid tier, which is off (status record 1-2 -1.07u). " + MOVE[gid]['total'])
            d['change'] = {'from_as_of': '2026-11-25', 'from': frm, 'reason': why, 'source': 'ESPN DraftKings lines 11:17 AM, Action Network splits and sharp report ~11:45 AM Phoenix Nov 26'}
            chg.append(dict(as_of='2026-11-26', market=d['market'], **{'from': frm, 'to': to}, line_from=(o or {}).get('line'), line_to=d.get('line'), reason=why, source=d['change']['source']))
        elif o is not None:
            d['change'] = {'from_as_of': '2026-11-25', 'from': f"{o['pick']} {o.get('price')} ({o.get('tier')})", 'reason': 'Same pick as the Nov 25 preview: ' + MOVE[gid][mk], 'source': 'Nov 25 preview'}
        d = dd(d)
        json.dump(d, open(f'out/picks/{i}.json', 'w'), ensure_ascii=False)
        if not d.get('shadow'): cardg.append((i, d))
        summ.append((i, d['pick'], d['price'], d['rule'], d['tier'], 'wb' if d.get('shadow') else 'CARD', 'change' if d.get('change', {}).get('from', '').startswith('No') or 'Same' not in d.get('change', {}).get('reason', 'Same') else ''))
    for key, o in P.items():
        if key in seen: continue
        mk = 'total' if o['market'] == 'Total' else 'spread'
        frm = f"{o['pick']} {o.get('price')} ({o.get('tier')}, {'would-be' if o.get('shadow') else 'card'})"
        why = MOVE[gid][mk]
        if o['rule'] == 'MODEL_ONLY_TOTAL' and gid.endswith('KC-BUF'):
            why = "Our projected total is 44.8 against 45.5 now (it was well under 50 on Nov 25), a gap too small for the model only total rule. " + why
        if o['rule'] == 'spread_l2':
            why = "On today's read the Dallas spread signal lead is 0, under the spread_l2 minimum of 2: sharp action on Dallas counts 2, and the division underdog and NFL.com rankings points on Philadelphia offset it. " + why
        chg.append(dict(as_of='2026-11-26', market=o['market'], **{'from': frm, 'to': f"No pick ({o['rule']} no longer fits)"}, line_from=o.get('line'), line_to=None, reason=why, source='ESPN DraftKings lines and Action Network ~11:45 AM Phoenix Nov 26'))
        summ.append((f"{gid}_{key}", o['pick'], o.get('price'), o['rule'], o.get('tier'), 'DROPPED', 'vs Nov 25'))
    chg_all[gid] = chg

for i, d in cardg: pass
# game docs for today's games
news = {g: json.load(open(f'news/{g}.json')) for g in TODAY + ['2026-11-26_CHI-DET']}
WX = {'2026-11-26_KC-BUF': ('36F, wind 18 mph, rain 100% (about 7 mm in the kickoff hour)', True,
      'Rain is forecast through kickoff in Orchard Park (100%, about 7 mm in the hour) with 18 mph wind and 36F (Open-Meteo, read Nov 26 11:55 AM Phoenix): expect more runs, shorter passing games and lower pass and receiving yardage. It supports the Under (the total fell from 49.5 to 45.5) and works against the 11 Over receiving props from the 10:35 AM props task; there is no card total pick in this game, so the props are not held, but the weather is the main risk to them. Ball security matters for both offenses.'),
      '2026-11-26_PHI-DAL': ('Indoor (AT&T Stadium, retractable roof)', False, None)}
for gid in TODAY + ['2026-11-26_CHI-DET']:
    gd = dd(json.load(open(f'hub_out/games/{gid}.json')))
    hubg = json.load(open(f'{HUB}/games/{gid}.json'))
    gd['props'] = hubg.get('props') or []
    if hubg.get('props_note'): gd['props_note'] = hubg['props_note']
    gd['experts'] = cx(gd.get('experts'))
    gd['news'] = news[gid].get('news', [])
    gd['lines']['book'] = SRC; gd['lines']['read_at'] = '11:17 AM'
    if gid == '2026-11-26_CHI-DET':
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
    if txt: gd['notes'] = [n for n in gd.get('notes') or [] if not n.startswith('Rain:')] + ['Rain: ' + txt]
    gd['changes'] = [c for c in gd.get('changes') or [] if c.get('as_of') != '2026-11-26'] + chg_all[gid]
    gd['notes'] = (gd.get('notes') or []) + ['Game day picks posted Nov 26 ~12:40 PM Phoenix: ESPN DraftKings lines 11:17 AM (credit pause, one book; no first half lines or team totals), Action Network splits (~11:40 AM), sharp report (~11:45 AM) and experts (~11:50 AM).']
    gd['status'] = 'scheduled'; gd.pop('preview_note', None)
    ops.append({'op': 'set', 'path': f'sports/nfl/games/{gid}', 'data': gd})

# preview docs and preview game docs (rest of Week 12): ledger only
RAIN = {'PIT': (True, 'A 56% rain chance at kickoff (42F, 12 mph wind; Open-Meteo, read Nov 26) with Mason Rudolph starting after Pittsburgh released Aaron Rodgers: a wet ball adds to a low total (36.5) and favors the run game and the Under; Denver is without J.K. Dobbins (suspended).'),
        'CIN': (True, 'Rain around kickoff (53%, 93% the next hour, 51F, 9 mph wind): a modest push toward the run game and the Under, and a risk for passing props.'),
        'SF': (True, 'Rain chances of 69% at kickoff (65F, 10 mph wind) with Brock Purdy Questionable (ankle) and RT Colton McKivitz on IR: a sloppier game favors the run and the Under.'),
        'CLE': (True, 'Rain is likely at kickoff (96%, 50F, 14 mph wind): it favors the run game and the Under and trims the passing props.')}
for f in sorted(glob.glob('hub_out/games/*.json')):
    gid = os.path.basename(f)[:-5]
    if gid[:10] == '2026-11-26' or gid[:10] < '2026-11-26': continue
    g = dd(json.load(open(f)))
    h = gid.split('-')[-1]
    g['lines']['book'] = SRC
    g['experts'] = cx(g.get('experts'))
    if g.get('weather'):
        ri, txt = RAIN.get(h, (False, None)); g['rain_impact'] = ri
        if txt: g['notes'] = [n for n in g.get('notes') or [] if not n.startswith('Rain:')] + ['Rain: ' + txt + ' (Open-Meteo forecast read Nov 26.)']
    else:
        g['rain_impact'] = False
    led_only.append(('sports/nfl/games', gid, g))
for f in sorted(glob.glob('hub_out/preview/2026-11-26_*.json')):
    i = os.path.basename(f)[:-5]
    if any(t in i for t in TODAY) or 'CHI-DET' in i: continue
    d = dd(json.load(open(f))); d['experts'] = cx(d.get('experts'))
    d['line_source'] = 'The Odds API props read (props_open)' if d.get('market') == 'Prop' else SRC
    led_only.append(('sports/nfl/preview', i, d))
json.dump(ops, open('out/hub_ops.json', 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump([[c, i, d] for c, i, d in led_only], open('out/ledger_only.json', 'w'), ensure_ascii=False)
for s in summ: print(*s)
print(len(ops), 'game ops;', len(glob.glob('out/picks/*.json')), 'pick docs;', len(led_only), 'ledger only')
