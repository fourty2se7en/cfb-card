"""A115: one row per 2026 NFL game (weeks 1-14) with the current model's spread and total, the QB1 out flags,
the backup's prior starts, the closing line and the final. Writes games_a115.csv.

Method (add-back, the model is not re-run per week: no per-week rating fits or play-by-play are cached):
  base_ex  = the model number with every QB1 out adjustment removed
  current  = base_ex with the full adjustment (spread: pts_off toward the other side; total: minus pts_off)
  variant  = base_ex with pts_off * w(n), n = the named starter's prior 2026 starts for that team
Sources:
  weeks 1-8: hist/games_rebuilt.csv card numbers (last pre-kickoff ledger record). The old card had NO QB adjustment
             (CIN@BAL Wk7: market BAL -3 to BAL +3 on Lamar out, our number stayed 3.5), so base_ex = card number.
             QB1 out flags rebuilt from ESPN box score starters against each team's QB1 (QB1 table below), 3.0 points.
  weeks 9-14: hub game docs. Spread already carries the QB points (docs say 'QB -3.0'); the total carries them only
             from the Nov 30 fix (e318b4a2), so docs dated <= Nov 29 get the current code's total adjustment added.
  close: weeks 1-8 nflverse close in games_rebuilt (spread_h, total, prices); weeks 9-14 Odds API median close
         (odds/read.py), falling back to the doc line when no close was saved (Nov 5 and Nov 8).
  finals: ESPN box scores (repo season/data/espn/nfl)."""
import csv, json, glob, re, subprocess, os, collections
import pandas as pd

A = '/home/claude/season/nfl/a115'
HIST = '/home/claude/season/nfl/dec13/hist'
HUB = '/tmp/hub/sports/nfl/games'
REPO = '/home/claude/cfb-card'
QB_PTS = 3.0
ESPN2 = {'LAR': 'LA', 'WSH': 'WAS'}
c = lambda t: ESPN2.get(t, t)
key = lambda n: [w for w in re.sub(r'[^A-Za-z ]', '', n).split() if w not in ('Jr', 'Sr', 'II', 'III', 'IV')][-1].lower() if n else ''

# ---------- ESPN starters ----------
ST = list(csv.DictReader(open(f'{A}/starters.csv')))
FIN = {}
starts = collections.defaultdict(list)   # team -> [(date, starter key)]
for r in ST:
    a, h = c(r['away']), c(r['home'])
    FIN[(r['date'], a, h)] = (int(r['away_score']), int(r['home_score']))
    starts[a].append((r['date'], key(r['qb_a']), r['qb_a'])); starts[h].append((r['date'], key(r['qb_h']), r['qb_h']))
def prior_starts(team, name, date):
    k = key(name); return sum(1 for d, s, _ in starts[team] if d < date and s == k)
def starter_on(team, date):
    for d, s, full in starts[team]:
        if d == date: return full
    return None
def team_games_wo_qb1(team, qb1, date):
    k = key(qb1); return sum(1 for d, s, _ in starts[team] if d < date and s != k)
def final_for(date, a, h):
    if (date, a, h) in FIN: return FIN[(date, a, h)]
    for (d, x, y), v in FIN.items():   # Phoenix date vs ESPN date
        if x == a and y == h and abs((pd.Timestamp(d) - pd.Timestamp(date)).days) <= 1: return v
    return None

# ---------- QB1 per team for weeks 1-9 (the model's QB1: season starter; see report) ----------
QB1 = {'ARI': [('2026-01-01', 'Jacoby Brissett'), ('2026-11-01', 'Gardner Minshew')],
       'NYG': [('2026-01-01', 'Jaxson Dart'), ('2026-10-18', 'J.J. McCarthy')]}
INJ = json.load(open('/home/claude/season/nfl/dec13/injuries.json'))
def qb1_of(team, date):
    if team in QB1: return [n for d, n in QB1[team] if d <= date][-1]
    q = INJ.get(team, {}).get('qb1')
    if q: return q
    # teams not in injuries.json: their most common starter
    ks = collections.Counter(full for _, _, full in starts[team]); return ks.most_common(1)[0][0]

rows = []
# ---------- weeks 1-8 ----------
G = pd.read_csv(f'{HIST}/games_rebuilt.csv')
for g in G[G.week <= 8].itertuples():
    a, h, d = g.away, g.home, g.gameday
    if pd.isna(g.card_our_num) or pd.isna(g.card_our_total): continue
    flags = []
    for t, sign in ((a, +1), (h, -1)):
        s = starter_on(t, d); q1 = qb1_of(t, d)
        if s and key(s) != key(q1): flags.append(dict(team=t, sign=sign, po=QB_PTS, starter=s, qb1=q1))
    base_ms, base_mt = float(g.card_our_num), float(g.card_our_total)
    fin = final_for(d, a, h)
    rows.append(dict(week=int(g.week), date=d, away=a, home=h, base_ms=base_ms, base_mt=base_mt, flags=flags,
                     close_sp_h=float(g.spread_h), close_tot=float(g.total), pr_h=g.sp_price_h, pr_a=g.sp_price_a,
                     pr_o=g.over_price, pr_u=g.under_price, wind=g.wind, src='games_rebuilt (old card, no QB adj)',
                     fin_a=fin[0] if fin else g.away_score, fin_h=fin[1] if fin else g.home_score))

# ---------- Odds API closes ----------
NAMES = {}
for t, full in [('ARI','Arizona Cardinals'),('ATL','Atlanta Falcons'),('BAL','Baltimore Ravens'),('BUF','Buffalo Bills'),('CAR','Carolina Panthers'),
 ('CHI','Chicago Bears'),('CIN','Cincinnati Bengals'),('CLE','Cleveland Browns'),('DAL','Dallas Cowboys'),('DEN','Denver Broncos'),('DET','Detroit Lions'),
 ('GB','Green Bay Packers'),('HOU','Houston Texans'),('IND','Indianapolis Colts'),('JAX','Jacksonville Jaguars'),('KC','Kansas City Chiefs'),
 ('LA','Los Angeles Rams'),('LAC','Los Angeles Chargers'),('LV','Las Vegas Raiders'),('MIA','Miami Dolphins'),('MIN','Minnesota Vikings'),
 ('NE','New England Patriots'),('NO','New Orleans Saints'),('NYG','New York Giants'),('NYJ','New York Jets'),('PHI','Philadelphia Eagles'),
 ('PIT','Pittsburgh Steelers'),('SEA','Seattle Seahawks'),('SF','San Francisco 49ers'),('TB','Tampa Bay Buccaneers'),('TEN','Tennessee Titans'),
 ('WAS','Washington Commanders')]: NAMES[full] = t
CLOSE = {}
for day in sorted(os.listdir(f'{REPO}/odds/data/nfl')):
    out = f'/tmp/a115_odds_{day}.json'
    if not os.path.exists(out):
        subprocess.run(['python3', f'{REPO}/odds/read.py', 'nfl', day, out], capture_output=True)
    try: E = json.load(open(out))
    except Exception: continue
    for k, e in E.items():
        a, h = NAMES.get(e.get('away')), NAMES.get(e.get('home'))
        if not (a and h and e.get('close')): continue
        cdate = pd.Timestamp(e['commence']).tz_convert('America/Phoenix').strftime('%Y-%m-%d')
        CLOSE[(cdate, a, h)] = e['close']

# ---------- weeks 9-14 game docs ----------
def num(s): return float(re.search(r'[-+]?\d+(\.\d+)?', str(s)).group(0))
def price(s):
    m = re.findall(r'[-+]\d{3}', str(s)); return float(m[-1]) if m else -110.0
for f in sorted(glob.glob(f'{HUB}/*.json')):
    d = json.load(open(f)); m = d['model']; date = d['date']
    a, h = [x['code'] if isinstance(x, dict) else x for x in (d['away'], d['home'])]
    sp = m['our_spread']; t_, v = sp.split()[0], num(sp.split()[1])   # 'BAL -1.6' = BAL favoured by 1.6
    ms = -v if t_ == h else v                                           # home margin
    mt = float(m['our_total'])
    flags = []
    if isinstance(m.get('adjustments'), list):
        for x in m['adjustments']:
            if isinstance(x, dict) and 'QB1' in x.get('reason', ''):
                t = x['team']; po = -num(x['effect'])
                st_ = re.search(r'out, (.+?) starts', x['reason']).group(1); q1 = re.search(r'QB1 (.+?) out', x['reason']).group(1)
                flags.append(dict(team=t, sign=+1 if t == a else -1, po=po, starter=st_, qb1=q1))
    else:   # week 9 and two Thursday docs: net QB points only, teams from the starters
        net = float(re.search(r'QB ([-+]\d+\.\d)', m.get('adjustments') or m.get('adjustments_text') or 'QB +0.0').group(1))
        if net:
            for t, sign in ((a, +1), (h, -1)):
                s = starter_on(t, date) or starter_on(t, (pd.Timestamp(date) + pd.Timedelta(days=1)).strftime('%Y-%m-%d'))
                q1 = qb1_of(t, date)
                if s and key(s) != key(q1) and sign*QB_PTS == net:
                    flags.append(dict(team=t, sign=sign, po=QB_PTS, starter=s, qb1=q1))
            if sum(x['sign']*x['po'] for x in flags) != net: print('week-9 flag mismatch', f, net, flags)
    base_ms = ms - sum(x['sign']*x['po'] for x in flags)
    total_has_qb = date >= '2026-11-30'
    base_mt = mt + (sum(x['po'] for x in flags) if total_has_qb else 0.0)
    L = d['lines']; cl = CLOSE.get((date, a, h))
    if cl:
        csp, ctot, ph, pa, po_, pu = cl['spread_home'], cl['total'], cl.get('spread_home_price', -110), cl.get('spread_away_price', -110), cl.get('over_price', -110), cl.get('under_price', -110)
        csrc = 'Odds API close'
    else:
        csp, ctot = num(L['spread']['home']), num(L['total']['over']); ph, pa = price(L['spread']['home']), price(L['spread']['away'])
        po_, pu = price(L['total']['over']), price(L['total']['under']); csrc = 'doc line (no saved close)'
    fin = final_for(date, a, h)
    w = re.search(r'wind (\d+)', str(d.get('weather') or ''))
    rows.append(dict(week=int(d['week']), date=date, away=a, home=h, base_ms=base_ms, base_mt=base_mt, flags=flags,
                     close_sp_h=csp, close_tot=ctot, pr_h=ph, pr_a=pa, pr_o=po_, pr_u=pu, wind=float(w.group(1)) if w else None,
                     src=f'hub doc ({csrc}; total QB adj {"in doc" if total_has_qb else "added"})',
                     fin_a=fin[0] if fin else None, fin_h=fin[1] if fin else None, doc_ms=ms, doc_mt=mt))

# backup prior starts and team games without QB1, per flag
for r in rows:
    for x in r['flags']:
        x['n'] = prior_starts(x['team'], x['starter'], r['date'])
        x['n_team'] = team_games_wo_qb1(x['team'], x['qb1'], r['date'])
json.dump(rows, open(f'{A}/games_a115.json', 'w'), indent=1, default=float)
fl = [r for r in rows if r['flags']]
print(len(rows), 'games;', len(fl), 'with a QB1 out flag;', sum(r['fin_a'] is not None for r in rows), 'with finals')
for r in fl: print(r['week'], r['date'], f"{r['away']}@{r['home']}", [(x['team'], x['po'], x['starter'], x['n'], x['n_team']) for x in r['flags']])
