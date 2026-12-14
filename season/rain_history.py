"""Rain game history for football (Trina, Dec 14 2026).

Usage: python3 season/rain_history.py <repo_dir> <out_dir>

For NFL and FBS, reads every season/data/espn/<sport>/<date>/scoreboard.json.gz (ESPN game day weather and
indoor flag) and boxscores.json.gz, marks each outdoor game played in rain (rain, showers, drizzle, storms,
rain and snow), and writes <out_dir>/rain/<sport>.json:

  teams: {CODE: {name, games, rain: [{date, opp, site, score, result, cond}],
                 all: {...team averages...}, wet: {...team averages in rain...},
                 scheme: 'pass leaning' | 'run leaning' | 'balanced', pass_rate_all, pass_rate_wet,
                 players: [{name, role, all: {per game}, wet: {per game}, wet_n}]}}

Team averages: points, points allowed, total yards, passing yards, rushing yards, pass rate (pass attempts
over pass plus rush attempts) and turnovers. Key players: the season's main QB, top 2 rushers and top 3
receivers by yards. Codes: the ESPN abbreviation and the school location without spaces (FBS game docs use
that, for example NorthTexas). This season only (the repo starts in late August).
"""
import glob
import gzip
import json
import os
import re
import sys
from collections import defaultdict

RAIN_RE = re.compile(r'rain|shower|drizzle|storm|t-storm|thunder|sleet', re.I)
RAIN_IDS = {'12', '13', '14', '15', '16', '17', '18', '26', '29', '39', '40', '41', '42'}


def num(x):
    try:
        return float(str(x).replace(',', ''))
    except (TypeError, ValueError):
        return None


def code_of(s):
    return re.sub(r'[^A-Za-z0-9]', '', s or '')


def rain_of(ev):
    w = ev.get('weather') or {}
    a, b = str(w.get('displayValue') or ''), str(w.get('conditionId') or '')
    txt = a if not a.isdigit() else b
    cid = a if a.isdigit() else b
    is_rain = bool(RAIN_RE.search(txt)) or cid in RAIN_IDS
    comp = (ev.get('competitions') or [{}])[0]
    indoor = bool((comp.get('venue') or {}).get('indoor'))
    return is_rain and not indoor, txt


def team_stat(t, name):
    for s in t.get('statistics') or []:
        if s.get('name') == name:
            return s.get('displayValue')
    return None


def game_rows(box):
    comps = {c['home_away']: c for c in box.get('competitors') or []}
    if len(comps) < 2:
        return []
    out = []
    teams = box.get('teams') or []
    players = box.get('players') or []
    for t in teams:
        tm = t.get('team') or {}
        ab = tm.get('abbreviation')
        me = next((c for c in comps.values() if c.get('abbr') == ab), None)
        op = next((c for c in comps.values() if c is not me), None)
        if not me or not op:
            continue
        ca = str(team_stat(t, 'completionAttempts') or '0/0').replace('-', '/').split('/')
        patt = num(ca[1]) if len(ca) > 1 else None
        ratt = num(team_stat(t, 'rushingAttempts'))
        sk = str(team_stat(t, 'sacksYardsLost') or '0-0').split('-')
        sacks = num(sk[0]) or 0
        row = {'abbr': ab, 'loc': tm.get('location'), 'name': tm.get('displayName'),
               'site': me.get('home_away'), 'opp': op.get('abbr'), 'opp_loc': op.get('location'),
               'pf': num(me.get('score')), 'pa': num(op.get('score')),
               'yds': num(team_stat(t, 'totalYards')), 'pass_yds': num(team_stat(t, 'netPassingYards')),
               'rush_yds': num(team_stat(t, 'rushingYards')), 'to': num(team_stat(t, 'turnovers')),
               'pass_plays': (patt or 0) + sacks, 'rush_plays': ratt or 0, 'players': []}
        pl = next((p for p in players if (p.get('team') or {}).get('abbreviation') == ab), None)
        for cat in (pl or {}).get('statistics') or []:
            if cat.get('name') not in ('passing', 'rushing', 'receiving'):
                continue
            lab = cat.get('labels') or []
            for a in cat.get('athletes') or []:
                st = dict(zip(lab, a.get('stats') or []))
                nm = (a.get('athlete') or {}).get('displayName')
                if cat['name'] == 'passing':
                    c_a = str(st.get('C/ATT', '0/0')).split('/')
                    row['players'].append({'name': nm, 'cat': 'passing', 'yds': num(st.get('YDS')), 'att': num(c_a[1]) if len(c_a) > 1 else None,
                                           'cmp': num(c_a[0]), 'td': num(st.get('TD')), 'int': num(st.get('INT'))})
                elif cat['name'] == 'rushing':
                    row['players'].append({'name': nm, 'cat': 'rushing', 'yds': num(st.get('YDS')), 'att': num(st.get('CAR')), 'td': num(st.get('TD'))})
                else:
                    row['players'].append({'name': nm, 'cat': 'receiving', 'yds': num(st.get('YDS')), 'rec': num(st.get('REC')), 'tgt': num(st.get('TGTS')), 'td': num(st.get('TD'))})
        out.append(row)
    return out


def avg(rows, k):
    v = [r[k] for r in rows if r.get(k) is not None]
    return round(sum(v) / len(v), 1) if v else None


def team_avgs(rows):
    pp = sum(r['pass_plays'] for r in rows)
    rp = sum(r['rush_plays'] for r in rows)
    return {'n': len(rows), 'pf': avg(rows, 'pf'), 'pa': avg(rows, 'pa'), 'yds': avg(rows, 'yds'), 'pass_yds': avg(rows, 'pass_yds'),
            'rush_yds': avg(rows, 'rush_yds'), 'to': avg(rows, 'to'), 'pass_rate': round(100 * pp / (pp + rp), 1) if pp + rp else None}


def player_line(rows, name, cat):
    gs = [p for r in rows for p in r['players'] if p['name'] == name and p['cat'] == cat]
    if cat == 'passing':
        gs = [p for p in gs if (p.get('att') or 0) >= 10]   # games he played as the passer, not mop up or trick plays
    if not gs:
        return None
    o = {'g': len(gs), 'yds': round(sum(p['yds'] or 0 for p in gs) / len(gs), 1)}
    for k in ('att', 'rec', 'tgt', 'td', 'int', 'cmp'):
        v = [p.get(k) for p in gs if p.get(k) is not None]
        if v:
            o[k] = round(sum(v) / len(gs), 1)
    if cat == 'passing' and o.get('att'):
        o['cmp_pct'] = round(100 * sum(p.get('cmp') or 0 for p in gs) / max(1, sum(p.get('att') or 0 for p in gs)), 1)
    if cat == 'rushing' and o.get('att'):
        o['ypc'] = round(sum(p['yds'] or 0 for p in gs) / max(1, sum(p.get('att') or 0 for p in gs)), 1)
    return o


def build(repo, sport):
    games = {}
    for d in sorted(glob.glob(os.path.join(repo, 'season/data/espn', sport, '*'))):
        day = os.path.basename(d)
        wx = {}
        for fn in ('scoreboard.json.gz', 'scoreboard_ahead.json.gz'):
            f = os.path.join(d, fn)
            if not os.path.exists(f):
                continue
            try:
                J = json.load(gzip.open(f, 'rt'))
            except Exception:
                continue
            for ev in J.get('events') or []:
                if ev.get('weather') or ev.get('id') not in wx:
                    wx[ev.get('id')] = rain_of(ev) + (bool(ev.get('weather')),)
        f = os.path.join(d, 'boxscores.json.gz')
        if not os.path.exists(f):
            continue
        try:
            B = json.load(gzip.open(f, 'rt'))
        except Exception:
            continue
        for gid, box in (B.items() if isinstance(B, dict) else []):
            if 'FINAL' not in str(box.get('status', '')).upper():
                continue
            rain, cond, known = wx.get(gid, (False, '', False))
            games[gid] = {'date': day, 'rain': rain, 'cond': cond, 'wx_known': known, 'rows': game_rows(box)}
    by = defaultdict(list)
    meta = {}
    for gid, G in games.items():
        for r in G['rows']:
            r = dict(r, date=G['date'], rain=G['rain'], cond=G['cond'])
            by[r['abbr']].append(r)
            meta[r['abbr']] = (r['loc'], r['name'])
    league_pr = []
    for ab, rows in by.items():
        a = team_avgs(rows)
        if a['pass_rate'] is not None:
            league_pr.append(a['pass_rate'])
    lg = sum(league_pr) / len(league_pr) if league_pr else 55.0
    teams = {}
    for ab, rows in by.items():
        rows.sort(key=lambda r: r['date'])
        wet = [r for r in rows if r['rain']]
        A, W = team_avgs(rows), team_avgs(wet) if wet else None
        pr = A['pass_rate']
        scheme = 'balanced' if pr is None or abs(pr - lg) < 3 else ('pass leaning' if pr > lg else 'run leaning')
        tot = defaultdict(float)
        for r in rows:
            for p in r['players']:
                tot[(p['cat'], p['name'])] += (p.get('att') or 0) if p['cat'] == 'passing' else (p['yds'] or 0)
        qb = sorted([k for k in tot if k[0] == 'passing'], key=lambda k: -tot[k])[:2]
        ru = sorted([k for k in tot if k[0] == 'rushing'], key=lambda k: -tot[k])[:2]
        rc = sorted([k for k in tot if k[0] == 'receiving'], key=lambda k: -tot[k])[:3]
        players = []
        for cat, nm in qb + ru + rc:
            pa = player_line(rows, nm, cat)
            pw = player_line(wet, nm, cat) if wet else None
            players.append({'name': nm, 'role': {'passing': 'QB', 'rushing': 'rusher', 'receiving': 'receiver'}[cat], 'cat': cat, 'all': pa, 'wet': pw})
        rec = {'name': meta[ab][1], 'loc': meta[ab][0], 'games': len(rows), 'league_pass_rate': round(lg, 1),
               'scheme': scheme, 'all': A, 'wet': W,
               'rain': [{'date': r['date'], 'opp': r['opp'], 'site': r['site'], 'score': '%d-%d' % (r['pf'] or 0, r['pa'] or 0),
                         'result': 'W' if (r['pf'] or 0) > (r['pa'] or 0) else ('L' if (r['pf'] or 0) < (r['pa'] or 0) else 'T'), 'cond': r['cond']} for r in wet],
               'players': players}
        for k in {ab, code_of(meta[ab][0])}:
            if k:
                teams[k] = rec
    n_rain = sum(1 for G in games.values() if G['rain'])
    return {'sport': sport, 'games': len(games), 'rain_games': n_rain, 'teams': teams,
            'note': 'This season only. Rain from ESPN game day weather (rain, showers, drizzle, storms) at outdoor venues.'}


def main():
    repo, out = sys.argv[1], sys.argv[2]
    os.makedirs(os.path.join(out, 'rain'), exist_ok=True)
    for sp in ('nfl', 'fbs'):
        R = build(repo, sp)
        path = os.path.join(out, 'rain', sp + '.json')
        json.dump(R, open(path, 'w'), separators=(',', ':'))
        print(sp, R['games'], 'games,', R['rain_games'], 'rain games,', len(R['teams']), 'team keys ->', path, os.path.getsize(path) // 1024, 'KB')


if __name__ == '__main__':
    main()
