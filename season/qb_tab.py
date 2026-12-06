"""QB tab data for the NFL card (Trina, Dec 6 2026).

For every starting QB on today's NFL slate (game docs, qbs field), build the last 10 games of passing yards from the
repo's ESPN box scores, today's passing yards line (Odds API props, median of books, Over point), and the line each
past game had where the repo saved a props read (shown as tick marks on the chart).

Usage: python3 season/qb_tab.py <hub_dir> <date YYYY-MM-DD> <out_dir>   -> <out_dir>/qb/nfl.json
"""
import csv, glob, gzip, json, os, re, statistics, sys, unicodedata, datetime as dt

HUB, DATE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALIAS = {'WSH': 'WAS', 'LAR': 'LA'}


def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\b(jr|sr|ii|iii|iv)\b\.?', '', s)
    return re.sub(r'[^a-z]', '', s)


def num(x):
    try: return float(x)
    except Exception: return None


# 1. passing logs from every saved box score (final games only); rushing yards per player per game too
logs = {}   # norm name -> list of games
rush = {}   # (norm name, espn game id) -> (rushing yards, carries)
seen = set()
for f in sorted(glob.glob(f'{REPO}/season/data/espn/nfl/*/boxscores.json.gz')):
    for gid, g in json.load(gzip.open(f)).items():
        if gid in seen or g.get('status') != 'STATUS_FINAL': continue
        seen.add(gid)
        teams = [ALIAS.get(tp['team']['abbreviation'], tp['team']['abbreviation']) for tp in g.get('players') or []]
        date = (g.get('date') or f.split('/')[-2])[:10]
        for tp in g.get('players') or []:
            me = ALIAS.get(tp['team']['abbreviation'], tp['team']['abbreviation'])
            opp = next((t for t in teams if t != me), '')
            for sg in tp['statistics']:
                if sg['name'] == 'rushing':
                    for a in sg['athletes']:
                        st = dict(zip(sg['keys'], a['stats']))
                        rush[(norm(a['athlete']['displayName']), gid)] = (int(num(st.get('rushingYards')) or 0), int(num(st.get('rushingAttempts')) or 0))
                    continue
                if sg['name'] != 'passing': continue
                k = sg['keys']
                for a in sg['athletes']:
                    st = dict(zip(k, a['stats']))
                    yds = num(st.get('passingYards'))
                    if yds is None: continue
                    ca = st.get('completions/passingAttempts', '')
                    att = num(ca.split('/')[-1]) if '/' in ca else None
                    if not att or att < 5: continue   # a player who threw fewer than 5 passes (kneel-downs, trick plays)
                    logs.setdefault(norm(a['athlete']['displayName']), []).append({
                        'd': date, 'team': me, 'opp': opp, 'yds': int(yds), 'ca': ca,
                        'td': int(num(st.get('passingTouchdowns')) or 0), 'int': int(num(st.get('interceptions')) or 0),
                        'gid': gid})
for v in logs.values(): v.sort(key=lambda x: x['d'])

# 2. passing yards lines from saved props reads: (norm name, game date) -> median Over point
lines = {}
for f in sorted(glob.glob(f'{REPO}/odds/data/nfl/*/props*.csv.gz')):
    rows = {}
    for x in csv.DictReader(gzip.open(f, 'rt')):
        if x.get('market') not in ('player_pass_yds', 'player_rush_yds') or x.get('outcome') != 'Over': continue
        p = num(x.get('point'))
        if p is None: continue
        com = x.get('commence') or ''
        try: gday = (dt.datetime.fromisoformat(com.replace('Z', '+00:00')) - dt.timedelta(hours=7)).date().isoformat()
        except Exception: continue
        rows.setdefault((x['market'], norm(x['player']), gday), []).append(p)
    for k, v in rows.items(): lines[k] = (statistics.median(v), f.split('/')[-2] + ' ' + os.path.basename(f).split('.')[0], len(v))


def line_for(name, day, mk='player_pass_yds'):
    """The latest read's median for that game day (reads from the game day or the days before)."""
    return lines.get((mk, norm(name), day))


# 3. today's starters
out = {'date': DATE, 'built': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),
       'source': 'ESPN box scores (repo), Odds API props median of books', 'games': []}
for f in sorted(glob.glob(f'{HUB}/sports/nfl/games/*.json')):
    gd = os.path.basename(f)[:10]
    if gd < DATE or gd > (dt.date.fromisoformat(DATE) + dt.timedelta(days=1)).isoformat(): continue
    d = json.load(open(f)); q = d.get('qbs') or {}
    if not isinstance(q, dict): continue
    gm = {'gid': os.path.basename(f)[:-5], 'date': gd, 'time': d.get('time') or d.get('kickoff_label') or '',
          'away': (d.get('away') or {}).get('code'), 'home': (d.get('home') or {}).get('code'), 'qbs': []}
    for side in ('away', 'home'):
        qb = q.get(side) or {}
        nm = qb.get('name')
        if not nm: continue
        lg = logs.get(norm(nm), [])[-10:]
        ln = line_for(nm, gd)
        games = []
        for g in lg:
            pl = line_for(nm, g['d']); rl = line_for(nm, g['d'], 'player_rush_yds'); ru = rush.get((norm(nm), g['gid']), (0, 0))
            games.append({**{k: g[k] for k in ('d', 'opp', 'yds', 'ca', 'td', 'int')},
                          'line': pl[0] if pl else None, 'ryds': ru[0], 'car': ru[1], 'rline': rl[0] if rl else None})
        rn = line_for(nm, gd, 'player_rush_yds')
        gm['qbs'].append({'rline': rn[0] if rn else None,
                          'rline_src': f'Odds API median of {rn[2]} books ({rn[1]})' if rn else 'No rushing yards line posted yet',
                          'side': side, 'team': gm[side], 'name': nm, 'depth': qb.get('depth') or qb.get('role'),
                          'status': qb.get('status'), 'line': ln[0] if ln else None,
                          'line_src': f'Odds API median of {ln[2]} books ({ln[1]})' if ln else 'No passing yards line posted yet',
                          'games': games})
    out['games'].append(gm)
os.makedirs(f'{OUT}/qb', exist_ok=True)
json.dump(out, open(f'{OUT}/qb/nfl.json', 'w'), separators=(',', ':'))
print(len(out['games']), 'games', sum(len(g['qbs']) for g in out['games']), 'qbs',
      sum(1 for g in out['games'] for q in g['qbs'] if q['line'] is not None), 'with a line',
      sum(len(q['games']) for g in out['games'] for q in g['qbs']), 'game rows')
