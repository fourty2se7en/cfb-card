"""Nov 25 NFL (Week 12): GB@LA game day pick docs from as_of 2026-11-25 preview docs, Kraft prop hold, game doc for GB-LA,
preview docs and preview game docs for the rest of Week 12. Writes out/ (hub ops) and out/ledger_only/."""
import json, glob, os, re
W = '/home/claude/season/nfl/nov25'; os.chdir(W)
NOW = '2026-11-25 12:30 PM Phoenix'; GID = '2026-11-25_GB-LA'
SRC = 'ESPN DraftKings line (credit pause, one book)'
PULL = '2026-11-25 ~11:55 AM Phoenix'
def dd(s):
    if isinstance(s, str):
        s = s.replace('Green Bay put edge rusher Micah Parsons on IR on Nov 24.', 'Green Bay reinstated edge rusher Micah Parsons from the PUP list on Nov 24.')
        for a in ('so this is a would-be pick only', 'so this would be a would-be pick only'):
            while f', {a}, {a}' in s: s = s.replace(f', {a}, {a}', f', {a}')
        return s.replace('The Odds API median of books', SRC)
    if isinstance(s, dict): return {k: dd(v) for k, v in s.items()}
    if isinstance(s, list): return [dd(v) for v in s]
    return s
def cx(L):
    out = []
    for e in L or []:
        e = {k: e.get(k) for k in ('name', 'platform', 'pick', 'market', 'side', 'price', 'record', 'card_record', 'url', 'list_url') if e.get(k) is not None}
        e['pulled_at'] = PULL; out.append(e)
    return out
HUB = W + '/hub/sports/nfl'
pv = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob(HUB + '/picks/2026-11-25_GB-LA*.json')}
MOVE = {'spread': "The Rams opened -3.5 at DraftKings (Action Network open -4.5) and are -2.5 now. Puka Nacua is expected out for the rest of the season after knee surgery on Nov 24, Davante Adams is still on IR, and the Rams are without guard Steve Avila and center Coleman Shelton with center Dylan McMahon put on IR Nov 23, while Green Bay reinstated Micah Parsons from the PUP list on Nov 24 (ESPN injury and transaction feeds). The sharp report still shows sharp action and big money on the Rams (65% of spread money), so bettors bought the Rams back at the shorter number.",
        'total': "The total opened 49.5 at DraftKings (48.5 Action Network) and is 43.5 now, a 5 to 6 point drop. The Rams lost Nacua for the season and play without Adams, Avila, Shelton and McMahon, and Parsons returns for the Green Bay pass rush (ESPN injury and transaction feeds, Nov 23 to 25). 92% of tickets and 94% of the money are on the Under, with sharp action and all four Action Network experts on the Under. FOX Sports (Nov 23) notes the drop from 49.5 without a stated reason."}
news = json.load(open('news/2026-11-25_GB-LA.json')).get('news', [])
ops, led_only, summ = [], [], []
cardg = []
for f in sorted(glob.glob(f'hub_out/preview/2026-11-25_{GID}_*.json')):
    if '_prop_' in f: continue
    d = json.load(open(f)); i = os.path.basename(f)[11:-5]
    for k in ('as_of', 'preview', 'game_date', 'change'): d.pop(k, None)
    d.update(date=GID[:10], result='pending', final='', issued=NOW, team=d['pick'].split()[0], line_source=SRC)
    d['reasons'] = [{k: v for k, v in r.items() if k != 'source' or r.get('points')} for r in d.get('reasons') or []]
    d['against'] = [{k: v for k, v in r.items() if k != 'source' or r.get('points')} for r in d.get('against') or []]
    if d.get('shadow') and not d.get('conflict'): d['conflict'] = d.pop('tier_status', '') or 'Tier is off'
    else: d.pop('tier_status', None)
    d['experts'] = cx(d.get('experts'))
    if d['market'] == 'Total' and d['pick'].startswith('Over') and d.get('summary'):
        d['summary']['against'] = d['summary'].get('against', '') + ' The market went hard the other way: ' + MOVE['total']
    if d['market'] != 'Total' and d.get('summary') and d['pick'].startswith('LA'):
        d['summary']['for'] = d['summary'].get('for', '') + ' Sharp action and big money sit on the Rams spread (65% of the money on 51% of tickets).'
        d['summary']['against'] = d['summary'].get('against', '') + ' The number moved toward Green Bay from -3.5/-4.5 to -2.5 as the Rams lost Nacua for the season and three interior linemen, and Parsons returns for Green Bay.'
    d = dd(d)
    o = pv.get(i)
    op = {'op': 'set', 'path': f'sports/nfl/picks/{i}', 'data': d}
    ops.append(op)
    if not d.get('shadow'): cardg.append((i, d))
    summ.append((i, d['pick'], d['price'], d['rule'], d['tier'], 'wb' if d.get('shadow') else 'CARD', 'exists' if o else 'new'))
# Kraft hold
kid = '2026-11-25_GB-LA_prop_TuckerKraft_receivingyards'
ops.append({'op': 'merge', 'path': f'sports/nfl/picks/{kid}', 'data': {'grade': 'held', 'held': True, 'shadow': True,
            'held_reason': 'against Over 43.5 (card total pick, FG Model Only Total Lean), NFL run Nov 25 12:30 PM',
            'conflict': 'Held: an Under prop works against the card Over 43.5 total pick (props against the total rule)'}})
# GB-LA game doc
gd = dd(json.load(open(f'hub_out/games/{GID}.json')))
pk = gd['picks']
for m in ('side', 'total'):
    x = pk.get(m) or {}
    for k in ('preview', 'as_of'): x.pop(k, None)
    cd = [(i, d) for i, d in cardg if (d['market'] == 'Total') == (m == 'total')]
    if cd:
        i, d = cd[0]
        pk[m] = {'pick': d['pick'], 'price': d['price'], 'tier': d['tier'], 'rule_label': d['rule_label'], 'doc_id': i, 'market': d['market'], 'summary': d.get('summary'), 'would_be': x.get('would_be', [])}
    else:
        wb = x.get('would_be') or []
        pk[m] = {'none': 'No rule tier that is on fits this market on the game day read. ' + ('Would-be fits (tiers off): ' + '; '.join(f"{w['pick']} ({w['rule']}, {w['tier']})" for w in wb) + '.' if wb else ''),
                 'analysis': (x.get('analysis') or '') + ' ' + MOVE['spread'], 'would_be': wb}
props = []
for f in sorted(glob.glob(HUB + '/picks/2026-11-25_GB-LA_prop_*.json')):
    p = json.load(open(f)); i = os.path.basename(f)[:-5]
    if i == kid or p.get('shadow'): continue
    props.append({k: p.get(k) for k in ('player', 'team', 'stat', 'line', 'side', 'price', 'proj', 'hit_pct', 'needed_pct', 'edge', 'hit5', 'avg5', 'tier')} | {'doc_id': i, 'grade': 'PLAY', 'last5': (p.get('last5') or {}).get('values'), 'last5_label': (p.get('last5') or {}).get('label')})
gd['props'] = props
gd['props_note'] = f"{len(props)} prop card picks from the 10:35 AM props task (7 would-be props are in picks_bg); Tucker Kraft Under 37.5 receiving yards is held (works against the card Over 43.5). "
gd['experts'] = cx(gd.get('experts'))
gd['news'] = news; gd['move_why'] = MOVE
gd['weather'] = 'Indoor (SoFi Stadium, fixed translucent roof)'; gd['rain_impact'] = False
gd['lines']['book'] = SRC; gd['lines']['read_at'] = '11:23 AM'
gd['moves'] = ['Spread opened LA -3.5 (DraftKings; Action Network -4.5), now LA -2.5', 'Total opened 49.5 (DraftKings; Action Network 48.5), now 43.5']
gd['notes'] = [n for n in gd.get('notes') or [] if 'eather' not in n] + [
    'Game day picks posted Nov 25 ~12:30 PM Phoenix: ESPN DraftKings lines 11:23 AM (credit pause, one book; no first half lines or team totals), Action Network splits (~11:45 AM), sharp report (~11:50 AM) and experts (~11:55 AM).',
    'Roster: Rams without Puka Nacua (IR, knee surgery Nov 24), Davante Adams (IR), G Steve Avila and C Coleman Shelton (Out), C Dylan McMahon (IR Nov 23). Packers reinstated Micah Parsons from PUP Nov 24; Josh Jacobs (finger) Questionable; Love and Stafford have no designation.']
gd['status'] = 'scheduled'
gd.pop('preview_note', None)
hub_game = {k: v for k, v in gd.items()}
ops.append({'op': 'set', 'path': f'sports/nfl/games/{GID}', 'data': hub_game})
# preview docs and preview game docs (rest of Week 12): ledger only
RAIN = {'BUF': (True, 'Rain is forecast at kickoff (100%, about 6 mm in the hour) with 19 mph wind and 37F: expect a run heavier script, shorter passing games and lower pass and receiving yardage; it supports Unders on the total and passing props and adds fumble risk for both offenses.'),
        'PIT': (True, 'Rain chances run 87% around kickoff with 38F and 12 mph wind: wet ball conditions favor the run game and the Under, and trim passing props, on top of a Mason Rudolph start for Pittsburgh.'),
        'CIN': (True, 'A 50% rain chance at kickoff (54F, 12 mph wind) could slow the passing games; light rain only, so a small lean toward the Under and the run game.'),
        'SF': (True, 'Rain chances of 63% at kickoff (67F, 12 mph wind) could make for a sloppier game; a modest push toward the run game and the Under.'),
        'CLE': (True, 'Rain is likely at kickoff (89%, about 1 mm in the hour) with 48F and 11 mph wind: it favors the run game and the Under and trims the passing props.')}
for f in sorted(glob.glob('hub_out/games/*.json')):
    gid = os.path.basename(f)[:-5]
    if gid == GID: continue
    g = dd(json.load(open(f)))
    h = gid.split('-')[-1]
    g['lines']['book'] = SRC
    g['experts'] = cx(g.get('experts'))
    if g.get('weather'):
        ri, txt = RAIN.get(h, (False, None)); g['rain_impact'] = ri
        if txt: g['notes'] = (g.get('notes') or []) + ['Rain: ' + txt + ' (Open-Meteo forecast read Nov 25, several days out.)']
    else:
        g['rain_impact'] = False
    for m in ('side', 'total'):
        x = g['picks'].get(m) or {}
        if x.get('none'): x['none'] = x['none'].replace('Picks post on game day', 'Picks post on game day')
    led_only.append(('sports/nfl/games', gid, g))
for f in sorted(glob.glob('hub_out/preview/2026-11-25_*.json')):
    i = os.path.basename(f)[:-5]
    if GID in i: continue
    d = dd(json.load(open(f))); d['experts'] = cx(d.get('experts')); d['line_source'] = SRC if d.get('market') != 'Prop' else d.get('line_source')
    if d.get('market') == 'Prop': d['line_source'] = 'The Odds API props read (props_open)'
    led_only.append(('sports/nfl/preview', i, d))
os.makedirs('out', exist_ok=True)
json.dump(ops, open('out/hub_ops.json', 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump([[c, i, d] for c, i, d in led_only], open('out/ledger_only.json', 'w'), ensure_ascii=False)
for s in summ: print(*s)
print(len(ops), 'hub ops', len(json.dumps(ops)), 'bytes;', len(led_only), 'ledger only')
for o in ops: print(o['op'], o['path'], len(json.dumps(o)))
