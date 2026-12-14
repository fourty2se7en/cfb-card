"""Injury lines for the Season Cards game summary (Trina, Dec 14 2026).

Usage: python3 season/injury_build.py <repo_dir> <out_dir> [hub_dir]

For every sport, reads the newest ESPN injuries file and every box score this season, and writes
<out_dir>/inj/<sport>.json:

  teams: {CODE: [{name, pos, status, game_status, note, return_date, missed, gp, last_played, avg}]}

status       ESPN injury status (Out, Day-To-Day, Injured Reserve ...)
game_status  the designation for the next game when ESPN's note gives one (questionable, doubtful, probable,
             game time decision), else the status
missed       team games in a row he has missed since his last game played (0 when he played the last game);
             team games played this season when he has not played at all
avg          season to date per game averages from the box scores:
             NBA, NCAAM: pts, reb, ast, min;  NHL skaters: g, a, pts, toi;  NHL goalies: sv_pct, gaa;
             NFL, FBS: passing yds and td, rushing yds, receiving rec and yds, tackles and sacks (whichever he has)
Players listed out on a hub game doc (g.injuries) but missing from ESPN's list are added from the hub when
hub_dir is given. CODE is the ESPN abbreviation and the school location without spaces.
"""
import glob
import gzip
import json
import os
import re
import sys
from collections import defaultdict

SPORTS = ['nba', 'nhl', 'ncaam', 'nfl', 'fbs']
DESIG = re.compile(r'\b(questionable|doubtful|probable|game[- ]time decision|out for the season|ruled out|out indefinitely|day[- ]to[- ]day|will play|expected to play|not expected to play)\b', re.I)


def num(x):
    try:
        s = str(x).strip()
        if ':' in s:
            m, sec = s.split(':')[:2]
            return float(m) + float(sec) / 60
        return float(s.replace(',', ''))
    except (TypeError, ValueError):
        return None


def code_of(s):
    return re.sub(r'[^A-Za-z0-9]', '', s or '')


def load(f):
    try:
        return json.load(gzip.open(f, 'rt'))
    except Exception:
        return None


def box_games(repo, sport):
    out = {}
    for f in sorted(glob.glob(os.path.join(repo, 'season/data/espn', sport, '*', 'boxscores.json.gz'))):
        day = f.split(os.sep)[-2]
        B = load(f)
        if not isinstance(B, dict):
            continue
        for gid, box in B.items():
            if 'FINAL' in str(box.get('status', '')).upper():
                out[gid] = (day, box)
    return sorted(out.values(), key=lambda x: x[0])


def played_line(sport, cat, lab, st):
    d = dict(zip(lab, st))
    if sport in ('nba', 'ncaam'):
        mn = num(d.get('MIN'))
        if not mn:
            return None
        return {'pts': num(d.get('PTS')) or 0, 'reb': num(d.get('REB')) or 0, 'ast': num(d.get('AST')) or 0, 'min': mn}
    if sport == 'nhl':
        toi = num(d.get('TOI'))
        if not toi:
            return None
        if cat == 'goalies':
            return {'goalie': 1, 'ga': num(d.get('GA')) or 0, 'sa': num(d.get('SA')) or 0, 'sv': num(d.get('SV')) or 0, 'toi': toi}
        g, a = num(d.get('G')) or 0, num(d.get('A')) or 0
        return {'g': g, 'a': a, 'pts': g + a, 'toi': toi}
    # football
    if cat == 'passing':
        ca = str(d.get('C/ATT', '0/0')).split('/')
        return {'pass_yds': num(d.get('YDS')) or 0, 'pass_td': num(d.get('TD')) or 0, 'pass_att': num(ca[1]) if len(ca) > 1 else 0}
    if cat == 'rushing':
        return {'rush_yds': num(d.get('YDS')) or 0, 'rush_att': num(d.get('CAR')) or 0}
    if cat == 'receiving':
        return {'rec': num(d.get('REC')) or 0, 'rec_yds': num(d.get('YDS')) or 0}
    if cat == 'defensive':
        return {'tkl': num(d.get('TOT')) or 0, 'sacks': num(d.get('SACKS')) or 0}
    if cat in ('kicking', 'punting', 'kickReturns', 'puntReturns', 'fumbles', 'interceptions'):
        return {'_seen': 1}
    return None


def build(repo, sport, hub):
    games = box_games(repo, sport)
    team_games = defaultdict(list)            # abbr -> [(day, gid)]
    plines = defaultdict(lambda: defaultdict(dict))   # athlete id -> gid -> merged line
    pinfo = {}
    team_alias = {}
    for day, box in games:
        gid = box.get('id')
        for t in box.get('teams') or []:
            tm = t.get('team') or {}
            ab = tm.get('abbreviation')
            if ab:
                team_games[ab].append((day, gid))
                team_alias[ab] = tm.get('location') or ''
        for pl in box.get('players') or []:
            ab = (pl.get('team') or {}).get('abbreviation')
            for cat in pl.get('statistics') or []:
                lab = cat.get('labels') or []
                for a in cat.get('athletes') or []:
                    ath = a.get('athlete') or {}
                    aid = ath.get('id')
                    if not aid or not a.get('stats'):
                        continue
                    ln = played_line(sport, cat.get('name'), lab, a.get('stats'))
                    if ln is None:
                        continue
                    pinfo[aid] = (ath.get('displayName'), ab)
                    cur = plines[aid][gid]
                    cur['_day'] = day
                    for k, v in ln.items():
                        cur[k] = cur.get(k, 0) + v
    def avg_of(aid):
        L = list(plines.get(aid, {}).values())
        L = [x for x in L if any(k for k in x if not k.startswith('_'))]
        if not L:
            return None, 0, None
        n = len(L)
        last = max(x['_day'] for x in L)
        if sport in ('nba', 'ncaam'):
            a = {k: round(sum(x.get(k, 0) for x in L) / n, 1) for k in ('pts', 'reb', 'ast', 'min')}
        elif sport == 'nhl':
            G = [x for x in L if x.get('goalie')]
            if G and len(G) >= len(L) / 2:
                sa, sv, ga, toi = (sum(x.get(k, 0) for x in G) for k in ('sa', 'sv', 'ga', 'toi'))
                a = {'goalie': True, 'sv_pct': round(sv / sa, 3) if sa else None, 'gaa': round(ga * 60 / toi, 2) if toi else None}
                n = len(G)
            else:
                a = {k: round(sum(x.get(k, 0) for x in L) / n, 2) for k in ('g', 'a', 'pts')}
                a['toi'] = round(sum(x.get('toi', 0) for x in L) / n, 1)
                a['goals'] = int(sum(x.get('g', 0) for x in L))
                a['assists'] = int(sum(x.get('a', 0) for x in L))
        else:
            a = {}
            for k in ('pass_yds', 'pass_td', 'rush_yds', 'rec', 'rec_yds', 'tkl', 'sacks'):
                tot = sum(x.get(k, 0) for x in L)
                if tot:
                    a[k] = round(tot / n, 1)
            pa = sum(x.get('pass_att', 0) for x in L)
            if pa < 5 * n:
                a.pop('pass_yds', None)
                a.pop('pass_td', None)
            ra = sum(x.get('rush_att', 0) for x in L)
            if ra < n and 'rush_yds' in a and len(a) > 1:
                a.pop('rush_yds', None)
        return a, n, last

    def missed_of(ab, last):
        tg = team_games.get(ab) or []
        if not last:
            return len(tg)
        return sum(1 for d, _ in tg if d > last)

    files = sorted(glob.glob(os.path.join(repo, 'season/data/espn', sport, '*', 'injuries.json.gz')))
    I = load(files[-1]) if files else None
    teams = defaultdict(list)
    name_idx = {}
    for aid, (nm, ab) in pinfo.items():
        name_idx[(ab, nm)] = aid
    for T in (I or {}).get('injuries') or []:
        for e in T.get('injuries') or []:
            ath = e.get('athlete') or {}
            ab = (ath.get('team') or {}).get('abbreviation')
            nm = ath.get('displayName')
            aid = str((ath.get('links') or [{}])[0].get('href', '')).split('/id/')[-1].split('/')[0] if ath.get('links') else None
            if aid not in plines:
                aid = name_idx.get((ab, nm), aid)
            if str(e.get('status') or '').lower() in ('active', 'available'):
                continue
            sc = e.get('shortComment') or ''
            m = DESIG.search(sc)
            fs = ((e.get('details') or {}).get('fantasyStatus') or {}).get('description')
            gs = m.group(1).lower() if m else (e.get('status') or '')
            if gs in ('ruled out', 'out for the season', 'out indefinitely', 'not expected to play'):
                gs = 'out'
            if gs in ('will play', 'expected to play'):
                gs = 'probable'
            det = e.get('details') or {}
            note = ' '.join(x for x in [det.get('side'), det.get('type'), det.get('detail')] if x and x != 'Not Specified').strip()
            avg, gp, last = avg_of(aid)
            teams[ab].append({'name': nm, 'pos': ((ath.get('position') or {}).get('abbreviation')), 'status': e.get('status'),
                              'game_status': gs, 'fantasy': fs, 'note': note.lower(), 'return_date': det.get('returnDate'),
                              'missed': missed_of(ab, last), 'gp': gp, 'last_played': last, 'avg': avg, 'source': 'ESPN injuries ' + files[-1].split(os.sep)[-2]})
    if hub:
        for f in glob.glob(os.path.join(hub, 'sports', sport, 'games', '*.json')):
            try:
                g = json.load(open(f))
            except Exception:
                continue
            for i in g.get('injuries') or []:
                ab, nm = i.get('team'), i.get('player')
                if not ab or not nm or any(x['name'] == nm for x in teams.get(ab, [])):
                    continue
                aid = name_idx.get((ab, nm))
                avg, gp, last = avg_of(aid) if aid else (None, 0, None)
                teams[ab].append({'name': nm, 'pos': i.get('pos'), 'status': i.get('status'), 'game_status': str(i.get('status') or '').lower(),
                                  'note': str(i.get('note') or '').lower(), 'missed': missed_of(ab, last) if aid else None, 'gp': gp,
                                  'last_played': last, 'avg': avg, 'source': 'game doc'})
    if sport == 'nhl':
        nhl_override(repo, teams)
    out = {}
    for ab, L in teams.items():
        for k in {ab, code_of(team_alias.get(ab, ''))}:
            if k:
                out[k] = L
    return {'sport': sport, 'teams': out, 'injury_file': files[-1].split(os.sep)[-2] if files else None}


def nhl_override(repo, teams):
    """NHL: season numbers from the NHL API logs (the ESPN box scores here start in November)."""
    fs = sorted(glob.glob(os.path.join(repo, 'season/data/nhl', '*', 'skater_logs.json.gz')))
    J = load(fs[-1]) if fs else None
    if not J:
        return
    for ab, L in teams.items():
        sk = (J.get('skaters') or {}).get(ab) or []
        gl = (J.get('goalies') or {}).get(ab) or []
        dates = sorted({x['date'] for p in sk for x in p.get('log') or []})
        by = {}
        for p in sk:
            by[(p.get('name') or '').lower()] = ('s', p)
        for p in gl:
            by.setdefault((p.get('name') or '').lower(), ('g', p))
        for x in L:
            hit = by.get((x.get('name') or '').lower())
            if not hit:
                continue
            kind, p = hit
            log = p.get('log') or []
            last = max((y['date'] for y in log), default=None)
            x['last_played'] = last
            x['missed'] = sum(1 for d in dates if last and d > last) if last else len(dates)
            if kind == 's':
                se = p.get('season') or {}
                gp = se.get('gp') or len(log)
                g_tot, p_tot = se.get('g_tot') or 0, se.get('pts_tot') or 0
                x['gp'] = gp
                x['avg'] = {'goals': g_tot, 'assists': p_tot - g_tot, 'points': p_tot, 'pts': se.get('pts'), 'sog': se.get('sog')}
            else:
                st = [y for y in log if y.get('started') or y.get('sa')]
                sa, ga, sv = (sum(y.get(k) or 0 for y in st) for k in ('sa', 'ga', 'saves'))
                x['gp'] = len(st)
                w = sum(1 for y in st if y.get('decision') == 'W')
                x['avg'] = {'goalie': True, 'starts': len(st), 'wins': w, 'sv_pct': round(sv / sa, 3) if sa else None, 'ga_per_start': round(ga / len(st), 2) if st else None}


def main():
    repo, outd = sys.argv[1], sys.argv[2]
    hub = sys.argv[3] if len(sys.argv) > 3 else None
    os.makedirs(os.path.join(outd, 'inj'), exist_ok=True)
    for sp in SPORTS:
        R = build(repo, sp, hub)
        p = os.path.join(outd, 'inj', sp + '.json')
        json.dump(R, open(p, 'w'), separators=(',', ':'))
        n = sum(len(v) for v in R['teams'].values())
        print(sp, len(R['teams']), 'team keys,', n, 'lines ->', p, os.path.getsize(p) // 1024, 'KB')


if __name__ == '__main__':
    main()
