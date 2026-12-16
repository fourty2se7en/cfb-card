"""Blank section audit for Season Cards game cards (Trina, Dec 14 2026).

Usage: python3 season/audit_blanks.py <hub_dir> <YYYY-MM-DD> [out.json]

For every game doc dated <day> in every sport, checks the fields each game card section reads and
reports the sections that would render blank. Run after the ledger merge and lineups, before publishing.
"""
import glob
import json
import os
import sys

SPORTS = ['nba', 'nhl', 'ncaam', 'nfl', 'fbs']


def empty(v):
    if v is None:
        return True
    if isinstance(v, (str, list, dict)) and len(v) == 0:
        return True
    return False


def side_list(d, keys=('away', 'home')):
    """True when every side of a per team dict is empty."""
    if not isinstance(d, dict):
        return True
    return all(empty(d.get(k)) for k in keys)


def check(sport, g, picks_by_game, props_by_game):
    gid = g['_id'] if '_id' in g else g.get('id')
    out = []
    L = g.get('lines') or {}
    if empty(L) or (empty(L.get('spread')) and empty(L.get('total')) and empty(L.get('moneyline'))):
        out.append('Model and lines: no lines')
    M = g.get('model') or {}
    if empty(M):
        out.append('Model and lines: no model numbers')
    if empty(g.get('splits')):
        out.append('Model and lines: no betting splits')
    R = g.get('reasons') or {}
    if empty(R) or not any(isinstance(v, list) and v for k, v in R.items() if not k.endswith(('_against', '_lean', '_note', '_team')) and k != 'basis'):   # Dec 15: football keys side_away, side_home, total_over, total_under count too (page sigKeys)
        out.append('Signals: no signals')
    P = g.get('picks') or {}
    if empty(P):
        out.append('Picks: no picks block (card pick or "No card pick" reason)')
    else:
        for m, v in P.items():
            if isinstance(v, dict) and not (v.get('pick') or v.get('doc_id') or v.get('none')):
                out.append(f'Picks: {m} has no pick and no reason')
    T = g.get('trends') or {}
    if side_list({k: (T.get(k) or {}).get('games') for k in ('away', 'home')}):
        out.append('Trends and game log: no recent games')
    if side_list(g.get('lineups')):
        out.append('Lineups: none')
    if sport == 'nfl' and side_list(g.get('qbs')):
        out.append('QBs: none')
    A, H = g.get('away') or {}, g.get('home') or {}
    if not ((isinstance(A.get('stats'), list) and A['stats'] and isinstance(H.get('stats'), list) and H['stats'])
            or isinstance(g.get('stats'), dict)):
        out.append('Season stats: no full stats or ranks (only record and points)')
    if not any(k in M for k in ('win_pct_home', 'blended_win_pct_home', 'win_home', 'home_win')):
        out.append('Model and lines: no model win chance (moneyline shows a dot)')
    if empty(g.get('experts')):
        out.append('Experts: none')
    if empty(g.get('move_why')) and empty(g.get('moves')):
        out.append('Line moves: no move notes')
    if sport in ('nfl', 'fbs') and empty(g.get('weather')):
        out.append('Weather: none')
    if not props_by_game.get(gid) and empty(g.get('props_note')):
        out.append('Player props: no props and no props note')
    return out


def main():
    hub, day = sys.argv[1], sys.argv[2]
    outp = sys.argv[3] if len(sys.argv) > 3 else None
    report = {}
    for sp in SPORTS:
        picks, props = {}, {}
        for f in glob.glob(os.path.join(hub, 'sports', sp, 'picks', day + '_*.json')):
            d = json.load(open(f))
            gid = d.get('game_id') or '_'.join(os.path.basename(f).split('_')[:2])
            (props if d.get('market') == 'Prop' else picks).setdefault(gid, []).append(d)
        games = {}
        for f in sorted(glob.glob(os.path.join(hub, 'sports', sp, 'games', day + '_*.json'))):
            g = json.load(open(f))
            g['_id'] = os.path.basename(f)[:-5]
            if str(g.get('status', '')).lower() in ('postponed', 'canceled', 'cancelled'):
                continue
            miss = check(sp, g, picks, props)
            if miss:
                games[g['_id']] = miss
        if games:
            report[sp] = games
    if outp:
        json.dump(report, open(outp, 'w'), indent=1)
    for sp, games in report.items():
        print(f'== {sp}: {len(games)} games with blank sections')
        by = {}
        for gid, miss in games.items():
            for m in miss:
                by.setdefault(m, []).append(gid.split('_', 1)[1])
        for m, ids in sorted(by.items(), key=lambda x: -len(x[1])):
            print(f'  {m}: {len(ids)} ({", ".join(ids[:8])}{" ..." if len(ids) > 8 else ""})')
    if not report:
        print('No blank sections.')


if __name__ == '__main__':
    main()
