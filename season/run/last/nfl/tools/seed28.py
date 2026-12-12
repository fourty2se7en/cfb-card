"""Nov 28 NFL (Saturday, no games: Week 12 preview refresh for Sun Nov 29 and Mon Nov 30).
Preview docs as_of 2026-11-28 with change entries vs the Nov 27 previews, and the 11 preview game docs
(move_why, news, weather, backup QB notes, changes). Writes out/preview/*.json (for writeups.py) and out/games/*.json."""
import json, glob, os, re
W = '/home/claude/season/nfl/nov28'; os.chdir(W)
SRC = 'ESPN DraftKings line (credit pause, one book)'
PULL = '2026-11-28 ~8:12 AM Phoenix'
CSRC = 'ESPN DraftKings lines (repo pull 6:13 AM), Action Network splits ~8:05 AM and sharp report ~8:08 AM Phoenix Nov 28'
HUB = W + '/hub/sports/nfl'
NAME = {'NO': 'New Orleans', 'CIN': 'Cincinnati', 'NYG': 'the Giants', 'IND': 'Indianapolis', 'NYJ': 'the Jets', 'MIA': 'Miami', 'ATL': 'Atlanta',
        'MIN': 'Minnesota', 'TEN': 'Tennessee', 'JAX': 'Jacksonville', 'BAL': 'Baltimore', 'HOU': 'Houston', 'NE': 'New England', 'LAC': 'the Chargers',
        'WAS': 'Washington', 'ARI': 'Arizona', 'SEA': 'Seattle', 'SF': 'San Francisco', 'LV': 'Las Vegas', 'CLE': 'Cleveland', 'CAR': 'Carolina', 'TB': 'Tampa Bay'}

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

# ---- market data for the move sentences
def rd(p):
    return {r.split()[1]: r.split() for r in open(p).read().splitlines()[1].split(';')}
DK, DK27 = rd('dk_today.txt'), rd('../nov27/dk_today.txt')
AN = {}
for l in open('/home/claude/an/splits_nfl_nov28.txt'):
    f = l.strip().split('|')
    if len(f) < 12 or f[-1] != 'scheduled': continue
    a, h = {'JAC': 'JAX'}.get(f[0], f[0]), {'JAC': 'JAX'}.get(f[1], f[1])
    sp = re.match(r'S([-+]?[\d.]+)@[-+]\d+:(\d+)/(\d+)', f[7]); to = re.match(r'T([\d.]+):(\d+)/(\d+)', f[9]); op = f[10][1:].split(',')
    AN[f'{a}@{h}'] = dict(hb=int(sp[2]), hm=int(sp[3]), ob=int(to[2]), om=int(to[3]), open_h=float(op[0]), open_t=float(op[1]))
SH = {}
sec = None
for l in open('/home/claude/an/sharp_nfl_nov28.txt'):
    if l.startswith('## '): sec = l.split()[-1]; continue
    m = re.match(r'(\w+)@(\w+) SA(\d\d) BM(\d\d) PS(\d\d) MP(\d\d) TE(\d\d)', l)
    if m: SH[(sec, f"{ {'JAC':'JAX'}.get(m[1], m[1])}@{ {'JAC':'JAX'}.get(m[2], m[2])}")] = m.groups()[2:]
LAB = ['sharp action', 'big money', 'PRO systems', 'the model projection tag', 'top experts']

def sharp(sec, k, a, b):
    c = SH.get((sec, k)); o = []
    if not c: return ''
    for side, nm in ((0, a), (1, b)):
        t = [LAB[i] for i in range(5) if c[i][side] == '1']
        if t: o.append((', '.join(t[:-1]) + ' and ' + t[-1] if len(t) > 1 else t[0]) + ' on ' + nm)
    return ('The Action Network sharp report shows ' + '; '.join(o) + '.') if o else 'The Action Network sharp report shows no tags on either side.'

def fs(x): x = float(x); return 'pick' if x == 0 else (f'+{x:g}' if x > 0 else f'{x:g}')
def fav(k, hs):
    a, h = k.split('@'); hs = float(hs)
    return (h, hs) if hs <= 0 else (a, -hs)

def spread_s(k):
    a, h = k.split('@'); d = DK[k]; o = DK27.get(k); x = AN[k]
    t0, v0 = fav(k, d[2]); t1, v1 = fav(k, d[3])
    agree = float(d[2]) == x['open_h']
    s = f"DraftKings opened {NAME[t0]} {fs(v0)} ({'Action Network lookahead agrees' if agree else 'Action Network opened ' + NAME[fav(k, x['open_h'])[0]] + ' ' + fs(fav(k, x['open_h'])[1])}) and has {NAME[t1]} {fs(v1)} now"
    if o and o[3] != d[3]:
        t2, v2 = fav(k, o[3]); s += f" ({NAME[t2]} {fs(v2)} on Nov 27)"
    elif o: s += ' (unchanged since Nov 27)'
    hb, hm = x['hb'], x['hm']
    s += f". {100-hb}% of spread tickets and {100-hm}% of the money are on {NAME[a]}, {hb}% and {hm}% on {NAME[h]}. " + sharp('SPREAD', k, NAME[a], NAME[h])
    return s

def total_s(k):
    d = DK[k]; o = DK27.get(k); x = AN[k]
    agree = float(d[4]) == x['open_t']
    s = f"The total opened {d[4]} at DraftKings ({'Action Network agrees' if agree else 'Action Network opened ' + format(x['open_t'], 'g')}) and is {d[5]} now"
    if o and o[5] != d[5]: s += f" ({o[5]} on Nov 27)"
    elif o: s += ' (unchanged since Nov 27)'
    s += f". {x['ob']}% of tickets and {x['om']}% of the money are on the Over. " + sharp('TOTAL', k, 'the Over', 'the Under')
    return s

NEWS_SP = {
 'NO@CIN': "No injury, suspension or roster news in the ESPN feeds or a web search explains the 3 point move from the opener, so it reads as market driven.",
 'NYG@IND': "Indianapolis benched Daniel Jones for Anthony Richardson on Nov 20 (coach Shane Steichen, ESPN feed) after the lookahead opener, and the Giants won 23-18 at Jacksonville last week with J.J. McCarthy (ESPN feed Nov 23): that is the 8 point swing from Indianapolis -2.5 to the Giants -5.5.",
 'NYJ@MIA': "Miami lost Malik Willis to IR on Nov 10 (groin) and Kyle McCord has started since (17 of 32 for 209 yards against Indianapolis, 12 of 33 for 102 yards and an interception at Buffalo, nflverse); the Jets beat the Chargers 27-24 last week with Geno Smith 17 of 21 for 176 yards and three touchdowns (ESPN feed Nov 23). That is the 7 point swing from Miami -1.5 to the Jets -5.5.",
 'ATL@MIN': "Minnesota starts Kirk Cousins, acquired from Las Vegas Nov 10; Kyler Murray (hamstring) carries no injury designation for Sunday (Minnesota Star Tribune via ESPN feed Nov 27), but Minnesota has not named a change, so the card keeps Cousins (rated about 2.2 points better than Murray in our numbers).",
 'TEN@JAX': "Jacksonville ruled out WR Parker Washington (shoulder) and RB Bhayshul Tuten (foot/ankle) for Sunday (ESPN news Nov 27-28), which leans toward Tennessee, and Tennessee lost 51-30 at Dallas last week. No news explains the move from Jacksonville -5.5 at the lookahead open to -14; it is market driven (a web search found no 2026 report).",
 'BAL@HOU': "Baltimore starts Jacoby Brissett with Lamar Jackson on IR (thumb), news that came after the lookahead opener (NFL.com Nov 9). CB Marlon Humphrey plays Sunday after a one game benching (ESPN news Nov 28).",
 'NE@LAC': "Both teams start backups: New England's Tommy DeVito (Drake Maye, fractured right fibula; Mike Reiss, ESPN, Nov 23-24) and the Chargers' DJ Uiagalelei, named Friday after Justin Herbert (concussion) was ruled out (Mike Garafolo, NFL Network, via ESPN injury feed Nov 27). The Herbert news moved DraftKings from New England -2.5 to -3 and the total from 35.5 to 34.5 overnight.",
 'WAS@ARI': "Arizona ruled Carson Beck (back) out Friday and Josh Johnson starts (coach Mike LaFleur via Darren Urban, Cardinals official site, and Josh Weinfuss, ESPN, Nov 27); Gardner Minshew is on IR.",
 'SEA@SF': "Kyle Shanahan ruled Brock Purdy (ankle) out Friday and named Mac Jones the starter (Jennifer Lee Chan, NBC Sports Bay Area, and ESPN injury feed Nov 27): DraftKings went from San Francisco -3 on Nov 27 to Seattle -1.5. Sam Darnold (quadriceps) carries no designation (Gregg Bell, KJR, via ESPN feed Nov 27).",
 'LV@CLE': "Raiders TE Brock Bowers (ankle) did not practice Friday and is Questionable, and Las Vegas will be missing two starting defensive tackles (ESPN news Nov 28); No. 1 pick Fernando Mendoza makes his third start (267 yards and three touchdowns at Denver last week).",
 'CAR@TB': "No injury or roster news in the ESPN feeds moved this line; the half point move is market driven.",
}
NEWS_TO = {
 'NYG@IND': "The total fell 6 points from the lookahead 47.5 with Richardson replacing Jones.",
 'NE@LAC': "The 11 point drop from the 45.5 lookahead total follows both starting quarterbacks going out (Maye, then Herbert).",
 'WAS@ARI': "The 6 point drop from the 47.5 lookahead total follows Arizona going to its third quarterback (Minshew IR, Beck out).",
 'SEA@SF': "Purdy being ruled out took the total from 43.5 to 42.5.",
 'TEN@JAX': "Jacksonville is without Parker Washington and Bhayshul Tuten (ESPN news Nov 27-28).",
 'LV@CLE': "Cleveland is forecast for steady rain at kickoff (Open-Meteo Nov 27 read: 100%, 49F, 10 mph wind; AccuWeather via ESPN Nov 28: Rain, 49F).",
}
MOVE = {}
for k in DK:
    gid = ('2026-11-30_' if k == 'CAR@TB' else '2026-11-29_') + k.replace('@', '-')
    MOVE[gid] = {'spread': (NEWS_SP.get(k, '') + ' ' + spread_s(k)).strip(), 'total': (NEWS_TO.get(k, '') + ' ' + total_s(k)).strip()}

TIERON = "Last night's grading turned the FG Underdog Spread Lead 2+ Strong tier on (6-5 +0.74u), so this fit is now a card pick in waiting. "

def prev(gid):
    out = {}
    for f in glob.glob(f'{HUB}/preview/2026-11-27_{gid}_*.json'):
        if '_prop_' in f: continue
        out[os.path.basename(f)[11 + len(gid) + 1:-5]] = json.load(open(f))
    return out

def st(x): return f"{x['pick']} {x.get('price')} ({x.get('tier')}, {'would-be' if x.get('shadow') else 'card'})"
os.makedirs('out/preview', exist_ok=True); os.makedirs('out/games', exist_ok=True)
CHG, SUMM = {}, []
gids = sorted(os.path.basename(f)[:-5] for f in glob.glob('hub_out/games/2026-11-29_*.json') + glob.glob('hub_out/games/2026-11-30_*.json'))
for gid in gids:
    P = prev(gid); seen = set(); chg = []
    for f in sorted(glob.glob(f'hub_out/preview/2026-11-28_{gid}_*.json')):
        d = dd(json.load(open(f))); i = os.path.basename(f)[:-5]; key = i[11 + len(gid) + 1:]; seen.add(key)
        d['line_source'] = SRC; d['experts'] = cx(d.get('experts')); d.pop('change', None)
        mk = 'total' if d['market'] == 'Total' else 'spread'
        o = P.get(key)
        moved = o is None or o['pick'].split()[0] != d['pick'].split()[0] or o.get('tier') != d['tier'] or bool(o.get('shadow')) != bool(d.get('shadow'))
        if moved:
            frm = 'No fit' if o is None else st(o)
            why = MOVE[gid][mk]
            if d['rule'] == 'dog_spread' and d['tier'] == 'Strong' and not d.get('shadow'): why = TIERON + why
            elif d['rule'] == 'MODEL_ONLY_SPREAD' and d.get('shadow') and o and not o.get('shadow') and isinstance(d.get('conflict'), dict) and d['conflict'].get('kept'):
                why = 'The card now backs the other side with a higher tier (FG Underdog Spread Lead 2+ Strong, turned on last night), so this Lean fit steps down to a would-be pick. ' + why
            d['change'] = {'from_as_of': '2026-11-27', 'from': frm, 'reason': why, 'source': CSRC}
            chg.append(dict(as_of='2026-11-28', market=d['market'], **{'from': frm, 'to': st(d)}, line_from=(o or {}).get('line'), line_to=d.get('line'), reason=why, source=CSRC))
            SUMM.append((i, frm, '->', st(d)))
        json.dump(d, open(f'out/preview/{i}.json', 'w'), ensure_ascii=False)
    for key, o in P.items():
        if key in seen: continue
        mk = 'total' if o['market'] == 'Total' else 'spread'
        chg.append(dict(as_of='2026-11-28', market=o['market'], **{'from': st(o), 'to': f"No fit ({o['rule']} no longer fits)"}, line_from=o.get('line'), line_to=None, reason=MOVE[gid][mk], source=CSRC))
        SUMM.append((f'{gid}_{key}', st(o), '->', 'DROPPED'))
    CHG[gid] = chg

# ---- game docs
NB = {}
for f in glob.glob('/tmp/n28nb/out/*.json'):
    NB['2026-11-' + ('30' if 'CAR-TB' in f else '29') + '_' + os.path.basename(f)[11:-5]] = json.load(open(f)).get('news', [])
jx = [n for n in NB.get('2026-11-29_WAS-ARI', []) if 'Jaguars' in n['text']]
NB['2026-11-29_WAS-ARI'] = [n for n in NB.get('2026-11-29_WAS-ARI', []) if 'Jaguars' not in n['text']]
NB['2026-11-29_TEN-JAX'] = NB.get('2026-11-29_TEN-JAX', []) + jx
NB['2026-11-29_NE-LAC'] = [n for n in NB.get('2026-11-29_NE-LAC', []) if 'uniforms' not in n['text']]
WX = {'CIN': ('49F (AccuWeather via ESPN, Cloudy), wind 10 mph, rain 80% (Open-Meteo Nov 27 read)', False,
              'Forecasts disagree: the Open-Meteo Nov 27 read had an 80% rain chance at kickoff, the Nov 28 AccuWeather forecast on ESPN shows Cloudy, 49F. Not flagged as a rain game; wind 10 mph sits at the edge of the validated wind under signal.'),
      'MIA': ('78F (AccuWeather via ESPN, Cloudy), wind 7 mph, rain 1% (Open-Meteo Nov 27 read)', False, None),
      'JAX': ('65F (AccuWeather via ESPN, Partly sunny), wind 4 mph, rain 3% (Open-Meteo Nov 27 read)', False, None),
      'SF': ('70F (AccuWeather via ESPN, Cloudy), wind 10 mph, rain 61% (Open-Meteo Nov 27 read, little measurable rain)', False,
             'Open-Meteo (Nov 27 read) had a 61% rain chance but little measurable rain, and the Nov 28 AccuWeather forecast on ESPN shows Cloudy, 70F: not a rain game.'),
      'CLE': ('49F (AccuWeather via ESPN, Rain), wind 10 mph, rain 100% (Open-Meteo Nov 27 read)', True,
              'Steady rain is forecast at kickoff by both sources (Open-Meteo Nov 27 read: 100%, about 1.5 mm an hour, 10 mph wind; AccuWeather via ESPN Nov 28: Rain, 49F). Rain favors the run game and the Under and trims passing and receiving props; it supports the Under 38.5 would-be fits and works against the Cleveland -4.5 card pick only through a lower scoring margin.'),
      'TB': ('67F (AccuWeather via ESPN, Cloudy), wind 4 mph, rain 31% (Open-Meteo Nov 27 read)', False, None)}
BQB = {
 'SF': "Mac Jones starts for San Francisco: Brock Purdy (ankle) did not practice all week and was ruled out Friday by Kyle Shanahan (NBC Sports Bay Area, ESPN feed Nov 27); no return date was given. Jones has no 2026 starts (nflverse: no game with 10+ attempts). San Francisco is 9-1 with Purdy. Our model takes 3.0 points off San Francisco, which is why it still has San Francisco by only about 2 (Seattle -1.5 at DraftKings); a backup against Seattle's defense (17.5 points allowed a game) leans to a lower San Francisco score.",
 'LAC': "DJ Uiagalelei starts for the Chargers: Justin Herbert (concussion) entered the protocol after the Nov 22 loss to the Jets, did not practice all week and was ruled out Friday (ESPN injury feed Nov 27; Mike Garafolo, NFL Network); his return depends on clearing the protocol. Uiagalelei has no 2026 starts (nflverse). The Chargers signed Jake Browning to the active roster Nov 26. New England also starts a backup (Tommy DeVito, 12 of 24 for 81 yards in his Week 10 start), so our model's QB adjustments cancel out.",
 'ARI': "Josh Johnson starts for Arizona: Carson Beck (back) was ruled out Friday by coach Mike LaFleur (Cardinals official site and ESPN, Nov 27) and Gardner Minshew is on IR. Johnson started Week 11 against Kansas City (18 of 31, 155 yards, one touchdown, no interceptions; nflverse). Our model takes 3.0 points off Arizona; Washington's Jayden Daniels is healthy.",
 'NE': "Tommy DeVito starts for New England with Drake Maye out (fractured right fibula, Week 10; coach Mike Vrabel named DeVito the starter, ESPN Nov 23-24). DeVito went 12 of 24 for 81 yards, a touchdown and an interception in Week 10 (nflverse).",
 'MIA': "Kyle McCord starts for Miami with Malik Willis on IR (groin, placed Nov 10; surgery not foreseen, Palm Beach Post via ESPN Nov 23): 17 of 32 for 209 yards against Indianapolis and 12 of 33 for 102 yards with an interception at Buffalo (nflverse).",
 'BAL': "Jacoby Brissett starts for Baltimore with Lamar Jackson on IR (thumb): 33 of 49 for 340 yards against the Chargers and 24 of 37 for 276 yards in the 35-33 loss to Carolina (nflverse).",
 'IND': "Anthony Richardson starts for Indianapolis: coach Shane Steichen benched Daniel Jones on Nov 20 (ESPN feed); a benching, not an injury, valued at 1.5 points in our model.",
 'LV': "Fernando Mendoza starts for Las Vegas after Kirk Cousins was traded to Minnesota Nov 10: 17 of 29 for 143 yards against Seattle and 18 of 37 for 267 yards, three touchdowns and an interception at Denver (nflverse).",
}
for gid in gids:
    g = dd(json.load(open(f'hub_out/games/{gid}.json')))
    a, h = g['away']['code'] if isinstance(g['away'], dict) else g['away'], g['home']['code'] if isinstance(g['home'], dict) else g['home']
    g['lines']['book'] = SRC; g['lines']['read_at'] = '6:13 AM'
    g['experts'] = cx(g.get('experts'))
    g['news'] = NB.get(gid, [])
    g['move_why'] = MOVE[gid]
    if h in WX:
        w, ri, txt = WX[h]; g['weather'] = w; g['rain_impact'] = ri
        g['notes'] = [n for n in g.get('notes') or [] if not n.startswith(('Rain:', 'Weather:'))] + (['Weather: ' + txt] if txt else [])
    else:
        g['rain_impact'] = False
    bq = [BQB[t] for t in (a, h) if t in BQB]
    g['notes'] = [n for n in g.get('notes') or [] if not n.startswith('Backup QB:')] + ['Backup QB: ' + b for b in bq]
    for m in ('side', 'total'):
        x = g['picks'].get(m) or {}
        if x.get('doc_id') and os.path.exists(f"out/preview/{x['doc_id']}.json"):
            x['summary'] = json.load(open(f"out/preview/{x['doc_id']}.json")).get('summary')
        if 'analysis' in x and bq:
            x['analysis'] = ' '.join(bq) + ' ' + x['analysis']
        if 'analysis' in x:
            x['analysis'] = (x['analysis'] + ' ' + MOVE[gid]['total' if m == 'total' else 'spread']).strip()
    g['changes'] = [c for c in g.get('changes') or [] if c.get('as_of') != '2026-11-28'] + CHG[gid]
    g['notes'] = [n for n in g['notes'] if not n.startswith('Preview refreshed')] + ['Preview refreshed Sat Nov 28 ~8:30 AM Phoenix: ESPN DraftKings lines (6:13 AM pull; credit pause, one book, no first half lines or team totals), Action Network splits (~8:05 AM), sharp report (~8:08 AM) and experts (~8:12 AM), ESPN injury and news feeds. Picks post on game day.']
    g.pop('pending_hub', None)
    json.dump(g, open(f'out/games/{gid}.json', 'w'), ensure_ascii=False)
for s in SUMM: print(*s)
print(len(gids), 'game docs;', len(glob.glob('out/preview/*.json')), 'preview docs;', sum(len(v) for v in CHG.values()), 'changes')
