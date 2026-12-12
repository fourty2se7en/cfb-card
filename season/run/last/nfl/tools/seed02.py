"""Dec 2 preview (Week 13, built Wed Dec 2 ~10:20 AM to 12 PM Phoenix): second preview of Week 13, change entries against the Dec 1 as_of.
Writes out/preview/*.json (for writeups.py) and out/games/*.json with move_why, news, weather, rain_impact, backup QB notes."""
import json, glob, os, re, gzip
W = '/home/claude/season/nfl/dec02'; os.chdir(W)
AS2 = '2026-12-02'; INJ_ = json.load(open(W + '/injuries.json'))
SRC = 'ESPN DraftKings line (credit pause, one book)'
PULL = '2026-12-02 ~10:35 AM Phoenix'
NAME = {'KC':'Kansas City','LA':'the Rams','DET':'Detroit','ATL':'Atlanta','JAX':'Jacksonville','CHI':'Chicago','CIN':'Cincinnati','CLE':'Cleveland',
        'WAS':'Washington','TEN':'Tennessee','GB':'Green Bay','NO':'New Orleans','SF':'San Francisco','NYG':'the Giants','MIA':'Miami','DEN':'Denver',
        'PHI':'Philadelphia','ARI':'Arizona','BUF':'Buffalo','NE':'New England','HOU':'Houston','PIT':'Pittsburgh','DAL':'Dallas','SEA':'Seattle',
        'LAC':'the Chargers','TB':'Tampa Bay','CAR':'Carolina','MIN':'Minnesota'}
def dd(s):
    if isinstance(s, str):
        for a in ('so this is a would-be pick only', 'so this would be a would-be pick only'):
            while f', {a}, {a}' in s: s = s.replace(f', {a}, {a}', f', {a}')
        s = s.replace('official Week 11 report not out yet', 'Week 13 practice reports not out yet')
        return s.replace('The Odds API median of books', SRC).replace('Odds API median of books', SRC)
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
for l in open('/home/claude/an/splits_nfl_dec02.txt'):
    f = l.strip().split('|')
    if len(f) < 12 or f[-1] != 'scheduled': continue
    a, h = {'JAC':'JAX'}.get(f[0], f[0]), {'JAC':'JAX'}.get(f[1], f[1])
    sp = re.match(r'S([-+]?[\d.]+)@[-+]\d+:(\d+)/(\d+)', f[7]); to = re.match(r'T([\d.]+):(\d+)/(\d+)', f[9]); op = f[10][1:].split(',')
    AN[f'{a}@{h}'] = dict(hb=int(sp[2]), hm=int(sp[3]), ob=int(to[2]), om=int(to[3]), open_h=float(op[0]), open_t=float(op[1]), nb=int(f[6]))
SH = {}; sec = None
for l in open('/home/claude/an/sharp_nfl_dec02.txt'):
    if l.startswith('## '): sec = l.split()[-1]; continue
    m = re.match(r'(\w+)@(\w+) SA(\d\d) BM(\d\d) PS(\d\d) MP(\d\d) TE(\d\d)', l)
    if m: SH[(sec, f'{m[1]}@{m[2]}')] = m.groups()[2:]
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
MKT = "a web search found no 2026 report behind it, so it reads as market driven (the opener is a lookahead line posted weeks ago)."
NEWS_SP = {
 'KC@LA': "No injury or roster news explains the 6 point swing from the Rams -3.5 lookahead to Kansas City -2.5; " + MKT + " The Rams lost TE Davis Allen to IR and TE Tyler Higbee has a chest injury (ESPN Nov 28), and Kansas City benched K Harrison Butker for Justin Tucker (Andy Reid, ESPN Nov 29). The line has not moved since Monday.",
 'DET@ATL': "Atlanta released Tua Tagovailoa Nov 28 and Kevin Stefanski said Michael Penix Jr. stays the starter for the rest of the season (The Athletic via ESPN feed Nov 30). Detroit is signing six-time All-Pro LB Bobby Wagner for a banged-up defense (NFL Network's Ian Rapoport via ESPN, Dec 2). Nothing reported explains the 2 point move to Detroit -5.5; it reads as market driven, with 86% of tickets and 90% of the money on Detroit.",
 'JAX@CHI': "Jacksonville lost LT Walker Little and CB Jarrian Jones for the season (knee, ESPN Nov 30); Caleb Williams (abdomen bruise) is still Questionable on the ESPN feed but says he is fine. The move is one point.",
 'CIN@CLE': "Cleveland lost Deshaun Watson for the season (placed on IR Dec 1, ESPN feed) and Shedeur Sanders starts with Dillon Gabriel as QB2 (Browns official site via ESPN feed Nov 30), which fits the move from Cincinnati -4.5 to as high as -7. Joe Burrow (ankle) is still Questionable. The line came back half a point to -6.5 since Monday with the sharp report showing sharp action on Cincinnati but big money and top experts on Cleveland.",
 'WAS@TEN': "Nothing reported explains the move from Washington -1.5 to -5.5 at Monday's read; " + MKT + " It has come back a point to -4.5 since Monday with 46% of the money on Tennessee from 22% of tickets, and the sharp report shows sharp action, big money and top experts on Tennessee.",
 'GB@NO': "New Orleans QB Tyler Shough is out indefinitely with a separated right shoulder, about six weeks (ESPN, Adam Schefter, Dec 1), and Spencer Rattler is in line to start (ESPN injury feed Dec 1). The spread had already moved from Green Bay -4.5 to -7 on Shough's injury; it came back to -6.5 after the news was confirmed, with the sharp report showing sharp action, PRO systems and top experts on New Orleans.",
 'SF@NYG': "San Francisco starts Mac Jones with Brock Purdy (ankle) Questionable; Kyle Shanahan said the team would see Wednesday whether Purdy returns to practice (The Athletic via ESPN feed Nov 30). Giants backup QB Jameis Winston has a minor hamstring injury (ESPN, Dec 2). Nothing reported explains the 3.5 point move from San Francisco -3 to -6.5; " + MKT,
 'LAC@TB': "The Chargers start DJ Uiagalelei if Justin Herbert does not clear the concussion protocol (Jim Harbaugh via The Athletic, Dec 1), and Uiagalelei lost 35-10 at New England with four fumbles, which fits the swing from Tampa Bay +1.5 at the DraftKings opener to Tampa Bay -7. Todd Bowles kept Baker Mayfield as QB1 after the 38-20 Monday night loss to Carolina (ESPN, Dec 1).",
 'MIA@DEN': "Miami starts Kyle McCord with Malik Willis on IR and lost WR Malik Washington for the season (torn ACL, ESPN Nov 30); that fits the move from Denver -9.5 to -14.5 by Monday. A web search found no new 2026 report behind the further move to Denver -16.5 since Monday; it reads as market driven, with big money and 76% of the spread money on Denver.",
 'PHI@ARI': "Philadelphia starts Joe Milton III with Jalen Hurts on IR. Arizona coach Mike LaFleur said Carson Beck (back) starts if healthy, otherwise Kedon Slovis (ESPN, Josh Weinfuss, Nov 30). The 4 point move from Philadelphia -8.5 to -4.5 came with Hurts going out after the lookahead opener.",
 'CAR@MIN': "Minnesota starts Kirk Cousins (acquired Nov 10). Carolina beat Tampa Bay 38-20 on Monday night (Bryce Young 304 yards, two touchdowns) and plans to activate RB Jonathon Brooks from IR (Dave Canales, ESPN Dec 1). The 3 point move from Minnesota -3.5 to -6.5 has no news behind it; " + MKT,
 'BUF@NE': "New England starts Tommy DeVito with Drake Maye out (fractured fibula) and put WR A.J. Brown on IR Nov 28 (ESPN), which fits the 11 point swing from New England -1.5 at the lookahead to Buffalo -9.5.",
 'HOU@PIT': "Pittsburgh starts Mason Rudolph after releasing Aaron Rodgers Nov 25; DeMeco Ryans gave an update on DE Will Anderson Jr.'s eye injury (ESPN video, Dec 1) after calling him 'optimistic' to play. The line moved one point to Pittsburgh +2.5.",
 'DAL@SEA': "Mike Macdonald said Monday that Sam Darnold remains Seattle's starter (FOX 13 via ESPN feed Nov 30); Seattle put backup Drew Lock on IR (elbow) and Jalen Milroe is QB2 (Seahawks official site, Dec 1). Dallas waived pass rusher Von Miller, a rotation player (ESPN, Dec 1). The 2 point move to Seattle -6.5 came before that news; " + MKT,
}
NEWS_TO = {
 'KC@LA': "The total fell 5 points from the 47.5 lookahead with no news behind it; the sharp report shows sharp action, big money and top experts on the Under.",
 'DET@ATL': "The total rose 7 points from the 47.5 lookahead, 2 more since Monday, indoors; Detroit scored 35 and allowed 39 on Thanksgiving. Sharp action and big money show on the Over.",
 'JAX@CHI': "The total fell 2 points since Monday as the Soldier Field forecast turned to rain (89%, gusts to 30 mph; Open-Meteo, Dec 2).",
 'CIN@CLE': "Watson's injury and a light rain forecast (64%, Open-Meteo Dec 2) sit behind the 3 point drop from the opener.",
 'MIA@DEN': "The 6 point drop from 42.5 follows Miami's quarterback and receiver losses; Denver scored 5 points at Pittsburgh. It ticked back up a point since Monday.",
 'PHI@ARI': "The 5 point drop from 43.5 to 38.5 follows both teams going to backup quarterbacks.",
 'BUF@NE': "The 6 point drop from 48.5 to 42.5 follows Maye's injury and A.J. Brown going on IR.",
 'LAC@TB': "The 6 point drop from the 46.5 opener follows Herbert's concussion.",
 'WAS@TEN': "The total fell 3 points since Monday (48.5 to 45.5) as the Nashville forecast firmed up: 94% rain, wind 11 mph gusting to 31 at kickoff (Open-Meteo, Dec 2).",
 'HOU@PIT': "Rain and wind are forecast at kickoff (95%, 14 mph wind, gusts to 40; Open-Meteo, Dec 2), and the total slipped a point since Monday.",
 'GB@NO': "The total fell a point since Monday after Shough's injury; indoors.",
 'CAR@MIN': "The total rose a point since Monday after Carolina scored 38 on Monday night; indoors.",
}
WXD = {}
for day in ('2026-12-03', '2026-12-06', '2026-12-07'):
    for v in json.load(gzip.open(f'/home/claude/cfb-card/season/data/espn/nfl/{day}/weather.json.gz')).values():
        WXD[{'LAR':'LA','WSH':'WAS'}.get(v['home'], v['home'])] = v
RAIN = {'CHI', 'TEN', 'PIT', 'CLE'}
RTXT = {'CHI': 'Rain is forecast at kickoff at Soldier Field (Open-Meteo, read Dec 2: 89%, about 0.13 inch an hour, 48F, wind 14 mph gusting to 30). Rain and wind favor the run game and the Under and trim passing and receiving props; the total fell 2 points since Monday. Refreshed at the game day close-out.',
        'TEN': 'Steady rain and wind are forecast at kickoff in Nashville (Open-Meteo, read Dec 2: 94%, about 0.16 inch an hour, 67F, wind 11 mph gusting to 31). Wind over 10 mph is the validated wind Under signal and rain trims the passing game; the total fell 3 points since Monday. Refreshed at the close-out.',
        'PIT': 'Rain and wind are forecast for Sunday night in Pittsburgh (Open-Meteo, read Dec 2: 95%, 60F, wind 14 mph gusting to 40). That supports the Under and the run game and trims passing props. Refreshed at the close-out.',
        'CLE': 'Light rain is forecast at kickoff in Cleveland (Open-Meteo, read Dec 2: 64%, about 0.03 inch an hour, 55F, wind 6 mph gusting to 18). Light rain trims the passing game a little, behind a rookie quarterback making his first start since Watson went on IR; it leans Under but wind is not a factor.',
        'LA': 'SoFi Stadium has a fixed translucent roof; the ESPN venue flag lists it as outdoor, so the Open-Meteo forecast (20% rain, 4 mph wind) is shown but does not affect play.',
        'DEN': 'Cold at kickoff in Denver (Open-Meteo, read Dec 2: 30F, 44% precipitation chance with no measurable amount, calm wind): not a rain game.'}
BQB = {
 'CLE': "Shedeur Sanders starts for Cleveland: Deshaun Watson fractured his left tibial plateau with ligament damage Nov 29 vs Las Vegas and went on IR Dec 1 (Browns official site and ESPN feed); Todd Monken named Sanders the starter and Dillon Gabriel is QB2. Our model takes 3.0 points off Cleveland for the change.",
 'ARI': "Arizona's starter is not settled: Mike LaFleur said Carson Beck (back, Questionable) starts against Philadelphia if healthy and Kedon Slovis starts if not (ESPN, Josh Weinfuss, Nov 30). Josh Johnson (7 of 16, 66 yards, 3 interceptions) was benched in the 27-17 loss to Washington and Gardner Minshew is on IR. Our model takes 3.0 points off Arizona either way; Arizona's passing and receiving props are held until a starter is named.",
 'PHI': "Joe Milton III starts for Philadelphia with Jalen Hurts on IR (blood clots); Milton threw for 331 yards and three touchdowns in the 39-38 win at Dallas on Thanksgiving (ESPN feed).",
 'SF': "Mac Jones is expected to start again for San Francisco: Brock Purdy (ankle) is Questionable and Kyle Shanahan will decide Wednesday whether he practices (The Athletic via ESPN feed Nov 30). Jones went 18 of 35 for 225 yards and two touchdowns in the 20-17 win at Seattle. If Purdy is cleared, the model gives San Francisco back 3.0 points.",
 'LAC': "DJ Uiagalelei is expected to start again for the Chargers: Justin Herbert is still in the concussion protocol and Jim Harbaugh said Uiagalelei starts if Herbert does not clear (The Athletic via ESPN feed Dec 1). Uiagalelei went 15 of 34 for 180 yards with four fumbles (two lost) in the 35-10 loss at New England.",
 'NE': "Tommy DeVito starts for New England with Drake Maye out (fractured fibula); he went 17 of 22 for 188 yards and two touchdowns in the 35-10 win over the Chargers (ESPN feed Nov 30).",
 'MIA': "Kyle McCord starts for Miami with Malik Willis on IR; Jeff Hafley is 'not sure' Willis is ready when eligible after Week 13 (ESPN feed Nov 30). McCord went 27 of 40 for 218 yards with two interceptions in the 23-12 loss to the Jets.",
 'PIT': "Mason Rudolph starts for Pittsburgh after Aaron Rodgers was released Nov 25; he went 9 of 15 for 142 yards and a touchdown in the 27-5 win over Denver.",
 'MIN': "Kirk Cousins starts for Minnesota (acquired Nov 10); Kyler Murray is active but did not play Sunday.",
 'NO': "Spencer Rattler is in line to start for New Orleans: Tyler Shough separated his right shoulder (significant AC joint injury) in the 19-9 loss to Cincinnati and is out about six weeks (ESPN, Adam Schefter, Dec 1; ESPN injury feed Dec 1). Our model takes 3.0 points off New Orleans for the change.",
}
QBQ = {'SEA': "Sam Darnold stays Seattle's starter (Mike Macdonald, FOX 13 via ESPN feed Nov 30) after nine sacks and two interceptions Sunday; Drew Lock went on IR (elbow) and Jalen Milroe is now QB2 (Seahawks official site, Dec 1).",
       'CIN': "Joe Burrow (ankle) is Questionable on the ESPN feed; Zac Taylor said he will be 'pretty sore' (Nov 30). Joe Flacco is the backup.",
       'CHI': "Caleb Williams (abdomen bruise) is listed Questionable on the ESPN feed but said he is fine (Chicago Sun-Times, Nov 26)."}
LEAGUE = []
for day in ('2026-12-02', '2026-12-01'):
    for n in json.load(gzip.open(f'/home/claude/cfb-card/season/data/espn/nfl/{day}/news.json.gz'))['_league']:
        if n['h'] not in {x['h'] for x in LEAGUE}: LEAGUE.append(n)
# ---------- Dec 1 baseline for change entries ----------
P1 = 'dec01p'
OLD = {}
for f in glob.glob(f'/home/claude/season/nfl/{P1}/out/preview/*.json'):
    x = json.load(open(f)); OLD[(x['game_id'], x['market'], x['rule'])] = x
DK1 = {r.split()[1]: r.split() for r in open(f'/home/claude/season/nfl/{P1}/dk_today.txt').read().splitlines()[1].split(';')}
AN1 = {}
for l in open('/home/claude/an/splits_nfl_dec01p.txt'):
    f = l.strip().split('|')
    if len(f) < 12 or f[-1] != 'scheduled': continue
    a_, h_ = {'JAC':'JAX'}.get(f[0], f[0]), {'JAC':'JAX'}.get(f[1], f[1])
    sp = re.match(r'S([-+]?[\d.]+)@[-+]\d+:(\d+)/(\d+)', f[7]); to = re.match(r'T([\d.]+):(\d+)/(\d+)', f[9])
    AN1[f'{a_}@{h_}'] = dict(hs=float(sp[1]), hb=int(sp[2]), hm=int(sp[3]), t=float(to[1]), ob=int(to[2]), om=int(to[3]))
SH1 = {}; sec = None
for l in open('/home/claude/an/sharp_nfl_dec01p.txt'):
    if l.startswith('## '): sec = l.split()[-1]; continue
    m = re.match(r'(\w+)@(\w+) SA(\d\d) BM(\d\d) PS(\d\d) MP(\d\d) TE(\d\d)', l)
    if m: SH1[(sec, f'{m[1]}@{m[2]}')] = m.groups()[2:]
SHORT = ['sharp action', 'big money', 'PRO systems', 'model tag', 'top experts']
def tags(D, sec, k, side):
    c = D.get((sec, k)); return {SHORT[i] for i in range(5) if c and c[i][side] == '1'}
QBNEWS = {'GB@NO': "New Orleans QB change: Tyler Shough out (separated shoulder), Spencer Rattler starts (ESPN, Schefter, Dec 1)",
          'PHI@ARI': "Arizona QB: Carson Beck (back) starts if healthy, else Kedon Slovis (ESPN, Nov 30)",
          'DAL@SEA': "Seattle: Darnold stays the starter, Lock to IR (Dec 1)"}
def why(k, mkt, side_name):
    a, h = k.split('@'); b = []
    if mkt == 'Total':
        t0, t1 = float(DK1[k][5]), float(DK[k][5])
        if t0 != t1: b.append(f"total moved {t0:g} to {t1:g} at DraftKings")
        o0, o1 = AN1[k], AN[k]
        b.append(f"Over money {o0['om']}% to {o1['om']}% (tickets {o0['ob']}% to {o1['ob']}%)")
        for nm, sd in (('Over', 0), ('Under', 1)):
            g_, l_ = tags(SH, 'TOTAL', k, sd) - tags(SH1, 'TOTAL', k, sd), tags(SH1, 'TOTAL', k, sd) - tags(SH, 'TOTAL', k, sd)
            if g_: b.append(f"sharp report now shows {', '.join(sorted(g_))} on the {nm}")
            if l_: b.append(f"{', '.join(sorted(l_))} gone from the {nm}")
        w = WXD.get(h)
        if w and not w.get('indoor') and (w.get('rain_pct') or 0) >= 50: b.append(f"forecast {w['rain_pct']}% rain, wind {w['wind_mph']:.0f} mph (Open-Meteo Dec 2)")
    else:
        s0, s1 = float(DK1[k][3]), float(DK[k][3])
        if s0 != s1: b.append(f"spread moved {NAME[h]} {fs(s0)} to {fs(s1)} at DraftKings")
        o0, o1 = AN1[k], AN[k]
        b.append(f"{NAME[h]} share of spread money {o0['hm']}% to {o1['hm']}% (tickets {o0['hb']}% to {o1['hb']}%)")
        for nm, sd in ((NAME[a], 0), (NAME[h], 1)):
            g_, l_ = tags(SH, 'SPREAD', k, sd) - tags(SH1, 'SPREAD', k, sd), tags(SH1, 'SPREAD', k, sd) - tags(SH, 'SPREAD', k, sd)
            if g_: b.append(f"sharp report now shows {', '.join(sorted(g_))} on {nm}")
            if l_: b.append(f"{', '.join(sorted(l_))} gone from {nm}")
        if k in QBNEWS: b.insert(0, QBNEWS[k])
    return '; '.join(b) if b else 'line move only, no news found'
CHSRC = 'Dec 1 and Dec 2 previews: ESPN DraftKings lines, Action Network splits and sharp report, ESPN injury and news feeds, Open-Meteo'
TI = ['Lean', 'Solid', 'Strong']
def grp(m): return 'Total' if m == 'Total' else 'Side'
os.makedirs('out/preview', exist_ok=True); os.makedirs('out/games', exist_ok=True)
NEW = {}
for f in sorted(glob.glob('hub_out/preview/2026-12-02_*.json')):
    d = dd(json.load(open(f))); d['line_source'] = SRC; d['experts'] = cx(d.get('experts')); d.pop('change', None)
    o = OLD.get((d['game_id'], d['market'], d['rule']))
    k = d['game'].replace(' @ ', '@')
    st = lambda x: ('card in waiting' if not x['shadow'] else 'would-be')
    if not o:
        d['change'] = dict(from_as_of='2026-12-01', **{'from': 'No fit'}, reason='New fit for this rule: ' + why(k, d['market'], d['pick']), source=CHSRC)
    else:
        moved = (o['pick'].split()[0] != d['pick'].split()[0]) or abs(TI.index(o['tier']) - TI.index(d['tier'])) >= 2 or o['shadow'] != d['shadow']
        if moved:
            d['change'] = dict(from_as_of='2026-12-01', **{'from': f"{o['pick']} ({o['tier']}, {st(o)})"}, reason=why(k, d['market'], d['pick']) + ('' if o['tier'] == d['tier'] else f"; signal lead {o['tier_basis'].split()[-1]} to {d['tier_basis'].split()[-1]}"), source=CHSRC)
    NEW[(d['game_id'], d['market'], d['rule'])] = d
    json.dump(d, open('out/preview/' + os.path.basename(f), 'w'), ensure_ascii=False)
GONE = [o for kk, o in OLD.items() if kk not in NEW and o['market'] != 'Prop']
for f in sorted(glob.glob('hub_out/games/*.json')):
    gid = os.path.basename(f)[:-5]; g = dd(json.load(open(f)))
    a = g['away']['code'] if isinstance(g['away'], dict) else g['away']; h = g['home']['code'] if isinstance(g['home'], dict) else g['home']
    k = f'{a}@{h}'
    g['lines']['book'] = SRC; g['lines']['read_at'] = '9:44 AM Dec 2'
    for e in g.get('line_history') or []:
        if e.get('as_of') == '2026-12-02': e['source'] = SRC
    g['experts'] = cx(g.get('experts'))
    tw = {'LA':'LAR','WAS':'WSH'}
    g['news'] = [dict(kind='league', team=t, text=n['h'] + ': ' + (n.get('d') or ''), source='ESPN news ' + n['t'][:10]) for n in LEAGUE
                 for t in (a, h) if tw.get(t, t) in (n.get('teams') or []) and len(n.get('teams') or []) <= 3][:8]
    g['move_why'] = {'spread': (NEWS_SP.get(k, '') + ' ' + spread_s(k)).strip(), 'total': (NEWS_TO.get(k, '') + ' ' + total_s(k)).strip()}
    w = WXD.get(h)
    if w and not w.get('indoor'):
        g['weather'] = f"{w['temp_f']:.0f}F, wind {w['wind_mph']:.0f} mph (gusts {w['gust_mph']:.0f}), rain {w['rain_pct']}% (Open-Meteo kickoff hour, read Dec 2)"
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
        if q and q.get('source', '').endswith('Week 11 report pending'): q['source'] = 'team news; Week 13 practice reports start Wednesday'
    for m in ('side', 'total'):
        x = g['picks'].get(m) or {}
        if x.get('doc_id') and os.path.exists(f"out/preview/{x['doc_id']}.json"):
            x['summary'] = json.load(open(f"out/preview/{x['doc_id']}.json")).get('summary')
        if 'analysis' in x:
            pre = ' '.join(bq + qq)
            if m == 'total' and h in RAIN: pre = (pre + ' ' + RTXT[h]).strip()
            x['analysis'] = (pre + ' ' + x['analysis'] + ' ' + g['move_why'][m if m == 'total' else 'spread']).strip()
    # changes vs Dec 1: card in waiting per market group, plus fits that appeared or dropped
    ch = [c for c in (g.get('changes') or []) if c.get('as_of') != AS2]
    for G_ in ('Side', 'Total'):
        oc = [o for kk, o in OLD.items() if kk[0] == gid and grp(kk[1]) == G_ and not o['shadow']]
        nc = [d for kk, d in NEW.items() if kk[0] == gid and grp(kk[1]) == G_ and not d['shadow']]
        ft = ', '.join(f"{o['pick']} ({o['tier']}, {o['rule']})" for o in oc) or 'No pick'
        tt = ', '.join(f"{d['pick']} ({d['tier']}, {d['rule']})" for d in nc) or 'No pick'
        of = sorted((o['rule'], o['pick'].split()[0], o['tier']) for kk, o in OLD.items() if kk[0] == gid and grp(kk[1]) == G_)
        nf = sorted((d['rule'], d['pick'].split()[0], d['tier']) for kk, d in NEW.items() if kk[0] == gid and grp(kk[1]) == G_)
        if ft == tt and of == nf: continue
        lf = (f"{NAME[h]} {fs(DK1[k][3])}" if G_ == 'Side' else DK1[k][5]); lt = (f"{NAME[h]} {fs(DK[k][3])}" if G_ == 'Side' else DK[k][5])
        rsn = why(k, 'Total' if G_ == 'Total' else 'Spread', '')
        if ft == tt: rsn = 'Card pick in waiting unchanged; would-be fits changed: ' + rsn
        ch.append(dict(as_of=AS2, market=G_, **{'from': ft, 'to': tt}, line_from=lf, line_to=lt, reason=rsn, source=CHSRC))
    g['changes'] = ch
    g['notes'].append('Preview refreshed Wed Dec 2 ~10:20 AM to 12 PM Phoenix for Week 13: ESPN DraftKings lines (9:44 AM pull; credit pause, one book, no first half lines or team totals), Action Network splits (~10:25 AM), sharp report (~10:30 AM) and experts (~10:35 AM; plus Covers and VSiN on KC @ LA), ESPN injury and news feeds (Dec 1 and 2), Open-Meteo kickoff forecasts (read Dec 2). Picks post on game day.')
    g.pop('pending_hub', None)
    json.dump(g, open(f'out/games/{gid}.json', 'w'), ensure_ascii=False)
json.dump([dict(game_id=o['game_id'], market=o['market'], rule=o['rule'], pick=o['pick'], tier=o['tier'], shadow=o['shadow']) for o in GONE], open('out/preview_gone.json', 'w'), indent=1)
print(len(glob.glob('out/games/*.json')), 'game docs;', len(glob.glob('out/preview/*.json')), 'preview docs;', len(GONE), 'Dec 1 fits gone')
