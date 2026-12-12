"""Dec 1 preview (Week 13, built Mon Nov 30 ~9:15 PM Phoenix): first preview of Week 13, so no change entries (no earlier as_of).
Writes out/preview/*.json (for writeups.py) and out/games/*.json with move_why, news, weather, rain_impact, backup QB notes."""
import json, glob, os, re, gzip
W = '/home/claude/season/nfl/dec01p'; os.chdir(W)
SRC = 'ESPN DraftKings line (credit pause, one book)'
PULL = '2026-11-30 ~9:32 PM Phoenix'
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
for l in open('/home/claude/an/splits_nfl_dec01p.txt'):
    f = l.strip().split('|')
    if len(f) < 12 or f[-1] != 'scheduled': continue
    a, h = {'JAC':'JAX'}.get(f[0], f[0]), {'JAC':'JAX'}.get(f[1], f[1])
    sp = re.match(r'S([-+]?[\d.]+)@[-+]\d+:(\d+)/(\d+)', f[7]); to = re.match(r'T([\d.]+):(\d+)/(\d+)', f[9]); op = f[10][1:].split(',')
    AN[f'{a}@{h}'] = dict(hb=int(sp[2]), hm=int(sp[3]), ob=int(to[2]), om=int(to[3]), open_h=float(op[0]), open_t=float(op[1]), nb=int(f[6]))
SH = {}; sec = None
for l in open('/home/claude/an/sharp_nfl_dec01p.txt'):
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
    return ('The Action Network sharp report (early read) shows ' + '; '.join(o) + '.') if o else 'The Action Network sharp report shows no tags on either side yet.'
def fs(x): x = float(x); return 'pick' if x == 0 else (f'+{x:g}' if x > 0 else f'{x:g}')
def fav(k, hs):
    a, h = k.split('@'); hs = float(hs)
    return (h, hs) if hs <= 0 else (a, -hs)
def spread_s(k):
    a, h = k.split('@'); d = DK[k]; x = AN[k]
    t1, v1 = fav(k, d[3]); ta, va = fav(k, x['open_h'])
    if d[2] in ('None', ''):
        s = f"DraftKings has not posted this game on ESPN (Tampa Bay and Carolina play Monday night); the Action Network lookahead opened {NAME[ta]} {fs(va)} and DraftKings (via Action Network) has {NAME[t1]} {fs(v1)} now"
    else:
        t0, v0 = fav(k, d[2]); agree = float(d[2]) == x['open_h']
        s = f"DraftKings opened {NAME[t0]} {fs(v0)} ({'the Action Network lookahead agrees' if agree else 'Action Network opened ' + NAME[ta] + ' ' + fs(va)}) and has {NAME[t1]} {fs(v1)} now"
    hb, hm = x['hb'], x['hm']
    s += f". Early splits ({x['nb']:,} bets): {100-hb}% of spread tickets and {100-hm}% of the money on {NAME[a]}, {hb}% and {hm}% on {NAME[h]}. " + sharp('SPREAD', k, NAME[a], NAME[h])
    return s
def total_s(k):
    d = DK[k]; x = AN[k]
    if d[4] in ('None', ''): s = f"The Action Network lookahead total opened {x['open_t']:g}; DraftKings (via Action Network) is {d[5]} now"
    else:
        agree = float(d[4]) == x['open_t']
        s = f"The total opened {d[4]} at DraftKings ({'Action Network agrees' if agree else 'Action Network opened ' + format(x['open_t'], 'g')}) and is {d[5]} now"
    s += f". Early splits: {x['ob']}% of tickets and {x['om']}% of the money on the Over. " + sharp('TOTAL', k, 'the Over', 'the Under')
    return s
MKT = "a web search found no 2026 report behind it, so it reads as market driven (the opener is a lookahead line posted weeks ago)."
NEWS_SP = {
 'KC@LA': "No injury or roster news explains the 6 point swing from the Rams -3.5 lookahead to Kansas City -2.5; " + MKT + " Since the opener the Rams lost TE Davis Allen to IR and TE Tyler Higbee has a chest injury (ESPN Nov 28), and Kansas City benched K Harrison Butker for Justin Tucker for Thursday (Andy Reid, ESPN Nov 29).",
 'DET@ATL': "Atlanta released Tua Tagovailoa Nov 28 and signed Daniel Jones to the practice squad Nov 30; Kevin Stefanski said Michael Penix Jr. stays the starter (The Athletic via ESPN feed Nov 30). Nothing reported explains the 2 point move to Detroit -5.5; it reads as market driven.",
 'JAX@CHI': "Jacksonville lost LT Walker Little and CB Jarrian Jones for the season (knee, ESPN Nov 30) after the 37-20 win over Tennessee; Caleb Williams (abdomen bruise) says he is fine (Chicago Sun-Times Nov 26). The move is one point.",
 'CIN@CLE': "Cleveland lost Deshaun Watson for the season (fractured tibial plateau and ligament damage, Browns official site Nov 30) and Shedeur Sanders starts (Todd Monken, ESPN feed Nov 30), which fits the move from Cincinnati -4.5 to -7 and the total from 45.5 to 42.5. Joe Burrow (ankle) is Questionable on the ESPN feed; Zac Taylor said he will be 'pretty sore'.",
 'WAS@TEN': "Washington's rookie WR Antonio Williams needs meniscus surgery (ESPN Nov 30) and Tennessee lost 37-20 at Jacksonville. Nothing reported explains the 4 point move from Washington -1.5 to -5.5; " + MKT,
 'GB@NO': "New Orleans QB Tyler Shough (right shoulder) is being evaluated after the 19-9 loss to Cincinnati (Kellen Moore via the Times-Picayune, ESPN feed Nov 30); with Zach Wilson as the backup, that fits the move from Green Bay -4.5 to -7.",
 'SF@NYG': "San Francisco starts Mac Jones with Brock Purdy Out (ESPN feed Nov 30) and won 20-17 at Seattle; the Giants beat Indianapolis 34-30. Nothing reported explains the 3 point move from San Francisco -3 to -6; " + MKT,
 'LAC@TB': "The Chargers start DJ Uiagalelei with Justin Herbert Out (concussion; ESPN feed Nov 30), and Uiagalelei lost 35-10 at New England with four fumbles, which fits the swing from Tampa Bay +2.5 at the lookahead to Tampa Bay -6.5.",
 'MIA@DEN': "Miami starts Kyle McCord with Malik Willis on IR (Jeff Hafley is 'not sure' Willis is ready when eligible after Week 13) and lost WR Malik Washington for the season (torn ACL, ESPN Nov 30); Denver's defensive line coach Jamar Cain died Nov 30 (Broncos). The 5 point move from Denver -9.5 to -14.5 fits Miami's offense getting weaker since the lookahead.",
 'PHI@ARI': "Philadelphia starts Joe Milton III with Jalen Hurts on IR, and Arizona's QB spot is week-to-week after Josh Johnson was benched for Kedon Slovis Nov 29 (ESPN Nov 30). The 4 point move from Philadelphia -8.5 to -4.5 came with Hurts going out after the lookahead opener.",
 'CAR@MIN': "Minnesota starts Kirk Cousins (acquired Nov 10); Carolina plays Monday night at Tampa Bay, so DraftKings has not posted the game on ESPN yet. The 3 point move from Minnesota -3.5 to -6.5 has no news behind it; " + MKT,
 'BUF@NE': "New England starts Tommy DeVito with Drake Maye out (fractured fibula) and put WR A.J. Brown on IR Nov 28 (ESPN), which fits the 11 point swing from New England -1.5 at the lookahead to Buffalo -9.5, even after New England beat the Chargers 35-10.",
 'HOU@PIT': "Pittsburgh starts Mason Rudolph after releasing Aaron Rodgers Nov 25; Houston is 'optimistic' All-Pro DE Will Anderson Jr. (eye) plays (DeMeco Ryans, ESPN Nov 30) and OT Blake Fisher was inactive Sunday after an assault accusation (ESPN Nov 29).",
 'DAL@SEA': "Seattle coach Mike Macdonald would not commit to Sam Darnold after nine sacks and two interceptions in the 20-17 loss to San Francisco (ESPN Nov 30); Drew Lock is the backup. Dallas lost 39-38 to Philadelphia on Thanksgiving. The 2 point move to Seattle -6.5 came before that news; " + MKT,
}
NEWS_TO = {
 'KC@LA': "The total fell 4 points from the 47.5 lookahead with no news behind it.",
 'DET@ATL': "The total rose 5 points from the 47.5 lookahead; Detroit scored 35 and allowed 39 on Thanksgiving.",
 'CIN@CLE': "Watson's injury and the forecast (52% rain chance, Open-Meteo) sit behind the 3 point drop.",
 'MIA@DEN': "The 7 point drop from 42.5 to 35.5 follows Miami's quarterback and receiver losses; Denver scored 5 points at Pittsburgh.",
 'PHI@ARI': "The 5 point drop from 43.5 to 38.5 follows both teams going to backup quarterbacks.",
 'BUF@NE': "The 6 point drop from 48.5 to 42.5 follows Maye's injury and A.J. Brown going on IR.",
 'LAC@TB': "The 6 point drop from the 46.5 lookahead follows Herbert's concussion.",
 'WAS@TEN': "Rain is forecast at kickoff (78%, 16 mph wind, gusts to 38; Open-Meteo, 6 days out).",
 'HOU@PIT': "Rain is forecast at kickoff (67%, 13 mph wind, gusts to 37; Open-Meteo, 6 days out).",
 'JAX@CHI': "Rain is forecast at kickoff (59%, 14 mph wind, gusts to 29; Open-Meteo, 6 days out).",
}
WXD = {}
for day in ('2026-12-03', '2026-12-06'):
    for v in json.load(gzip.open(f'/home/claude/cfb-card/season/data/espn/nfl/{day}/weather.json.gz')).values():
        WXD[{'LAR':'LA','WSH':'WAS'}.get(v['home'], v['home'])] = v
RAIN = {'CHI', 'TEN', 'PIT'}
RTXT = {'CHI': 'Rain is forecast at kickoff at Soldier Field (Open-Meteo, read 6 days out: 59%, about 0.13 inch an hour, 47F, wind 14 mph gusting to 29). Rain and wind favor the run game and the Under and trim passing and receiving props; the forecast is early and gets a fresh read at the game day close-out.',
        'TEN': 'Rain and wind are forecast at kickoff in Nashville (Open-Meteo, read 6 days out: 78%, 67F, wind 16 mph gusting to 38). Wind over 10 mph is the validated wind Under signal and rain trims the passing game; both support the Under 48.5 fits. Early forecast, refreshed at the close-out.',
        'PIT': 'Rain and wind are forecast for Sunday night in Pittsburgh (Open-Meteo, read 6 days out: 67%, 56F, wind 13 mph gusting to 37). That supports the Under and the run game and trims passing props. Early forecast, refreshed at the close-out.',
        'CLE': 'A 52% rain chance at kickoff in Cleveland but almost no measurable rain (0.01 inch an hour) and 7 mph wind (Open-Meteo, 6 days out): not flagged as a rain game yet.',
        'LA': 'SoFi Stadium has a fixed translucent roof; the ESPN venue flag lists it as outdoor, so the Open-Meteo forecast (46% rain, 12 mph wind) is shown but does not affect play much.'}
BQB = {
 'CLE': "Shedeur Sanders starts for Cleveland: Deshaun Watson fractured his left tibial plateau with ligament damage late in the Nov 29 loss to Las Vegas and needs season-ending surgery (Browns official site and ESPN, Nov 30); Todd Monken named Sanders the starter. Our model takes 3.0 points off Cleveland for the change.",
 'ARI': "Arizona has not named a starter: Josh Johnson (7 of 16, 66 yards, 3 interceptions) was benched for Kedon Slovis in the 27-17 loss to Washington and the team calls the spot week-to-week (ESPN, Nov 30). Carson Beck (back) is Out and Gardner Minshew is on IR. Our model takes 3.0 points off Arizona; Arizona's passing and receiving props are held until a starter is named.",
 'PHI': "Joe Milton III starts for Philadelphia with Jalen Hurts on IR (blood clots); Milton threw for 331 yards and three touchdowns in the 39-38 win at Dallas on Thanksgiving (ESPN feed).",
 'SF': "Mac Jones starts again for San Francisco with Brock Purdy Out (ankle, ESPN feed Nov 30); Jones went 18 of 35 for 225 yards and two touchdowns in the 20-17 win at Seattle.",
 'LAC': "DJ Uiagalelei starts again for the Chargers with Justin Herbert Out (concussion, ESPN feed Nov 30); he went 15 of 34 for 180 yards with four fumbles (two lost) in the 35-10 loss at New England.",
 'NE': "Tommy DeVito starts for New England with Drake Maye out (fractured fibula); he went 17 of 22 for 188 yards and two touchdowns in the 35-10 win over the Chargers (ESPN feed Nov 30).",
 'MIA': "Kyle McCord starts for Miami with Malik Willis on IR; Jeff Hafley is 'not sure' Willis is ready when eligible after Week 13 (ESPN feed Nov 30). McCord went 27 of 40 for 218 yards with two interceptions in the 23-12 loss to the Jets.",
 'PIT': "Mason Rudolph starts for Pittsburgh after Aaron Rodgers was released Nov 25; he went 9 of 15 for 142 yards and a touchdown in the 27-5 win over Denver.",
 'MIN': "Kirk Cousins starts for Minnesota (acquired Nov 10); Kyler Murray (hamstring) carries no designation.",
}
QBQ = {'SEA': "Sam Darnold is expected to start but Mike Macdonald was noncommittal after nine sacks and two interceptions Sunday (ESPN, Nov 30); Drew Lock is the backup.",
       'CIN': "Joe Burrow (ankle) is Questionable on the ESPN feed; Zac Taylor said he will be 'pretty sore' (Nov 30).",
       'NO': "Tyler Shough (right shoulder) is being evaluated (Kellen Moore, Nov 30); Zach Wilson is the backup."}
LEAGUE = json.load(gzip.open('/home/claude/cfb-card/season/data/espn/nfl/2026-11-30/news.json.gz'))['_league'] + json.load(gzip.open('/home/claude/cfb-card/season/data/espn/nfl/2026-11-29/news.json.gz'))['_league']
os.makedirs('out/preview', exist_ok=True); os.makedirs('out/games', exist_ok=True)
for f in sorted(glob.glob('hub_out/preview/2026-12-01_*.json')):
    d = dd(json.load(open(f))); d['line_source'] = SRC; d['experts'] = cx(d.get('experts')); d.pop('change', None)
    json.dump(d, open('out/preview/' + os.path.basename(f), 'w'), ensure_ascii=False)
for f in sorted(glob.glob('hub_out/games/*.json')):
    gid = os.path.basename(f)[:-5]; g = dd(json.load(open(f)))
    a = g['away']['code'] if isinstance(g['away'], dict) else g['away']; h = g['home']['code'] if isinstance(g['home'], dict) else g['home']
    k = f'{a}@{h}'
    g['lines']['book'] = SRC if k not in ('LAC@TB', 'CAR@MIN') else 'DraftKings (book 68) via the Action Network odds feed (not yet on the ESPN DraftKings feed; credit pause, one book)'
    g['lines']['read_at'] = '9:14 PM Nov 30' if k not in ('LAC@TB', 'CAR@MIN') else '9:50 PM Nov 30'
    for e in g.get('line_history') or []: e['source'] = g['lines']['book']
    g['experts'] = cx(g.get('experts'))
    tw = {'LA':'LAR','WAS':'WSH'}
    g['news'] = [dict(kind='league', team=t, text=n['h'] + ': ' + n['d'], source='ESPN news ' + n['t'][:10]) for n in LEAGUE
                 for t in (a, h) if tw.get(t, t) in (n.get('teams') or []) and len(n.get('teams') or []) <= 3][:8]
    g['move_why'] = {'spread': (NEWS_SP.get(k, '') + ' ' + spread_s(k)).strip(), 'total': (NEWS_TO.get(k, '') + ' ' + total_s(k)).strip()}
    w = WXD.get(h)
    if w and not w.get('indoor'):
        g['weather'] = f"{w['temp_f']:.0f}F, wind {w['wind_mph']:.0f} mph (gusts {w['gust_mph']:.0f}), rain {w['rain_pct']}% (Open-Meteo kickoff hour, read Nov 30, early)"
    elif w and w.get('indoor'): g['weather'] = 'Indoors (dome or closed roof)'
    else: g['weather'] = 'No forecast yet (Open-Meteo covers 6 days; Monday night is read at the close-out)'
    g['rain_impact'] = h in RAIN
    g['notes'] = [n for n in g.get('notes') or [] if not n.startswith(('Rain:', 'Weather:', 'Backup QB:', 'QB watch:', 'Preview'))]
    if h in RTXT: g['notes'].append('Weather: ' + RTXT[h])
    bq = [BQB[t] for t in (a, h) if t in BQB]; qq = [QBQ[t] for t in (a, h) if t in QBQ]
    g['notes'] += ['Backup QB: ' + b for b in bq] + ['QB watch: ' + q for q in qq]
    for m in ('side', 'total'):
        x = g['picks'].get(m) or {}
        if x.get('doc_id') and os.path.exists(f"out/preview/{x['doc_id']}.json"):
            x['summary'] = json.load(open(f"out/preview/{x['doc_id']}.json")).get('summary')
        if 'analysis' in x:
            pre = ' '.join(bq + qq)
            if m == 'total' and h in RAIN: pre = (pre + ' ' + RTXT[h]).strip()
            x['analysis'] = (pre + ' ' + x['analysis'] + ' ' + g['move_why'][m if m == 'total' else 'spread']).strip()
    g['changes'] = []
    g['notes'].append('Preview built Mon Nov 30 ~9:15 PM Phoenix for Week 13: ESPN DraftKings lines (9:14 PM pull; credit pause, one book, no first half lines or team totals), early Action Network splits (~9:25 PM), sharp report (~9:27 PM) and experts (~9:32 PM), ESPN injury and news feeds, Open-Meteo kickoff forecasts. Picks post on game day.')
    g.pop('pending_hub', None)
    json.dump(g, open(f'out/games/{gid}.json', 'w'), ensure_ascii=False)
print(len(glob.glob('out/games/*.json')), 'game docs;', len(glob.glob('out/preview/*.json')), 'preview docs')
