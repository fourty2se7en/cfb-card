"""Build tstats/<sport>.json for the Season Cards page (Trina, Dec 14 2026).

Usage: python3 season/tstats_build.py <repo_dir> <out_dir>

Reads the newest season/data/espn/<sport>/<date>/team_stats.json.gz per sport and writes
<out_dir>/tstats/<sport>.json as {"built", "source", "teams": {CODE: {name, gp, stats}}}.
The page uses it for the Season stats section whenever a game doc carries no team stats.
Publish these files with every Run All Cards publish.
"""
import glob
import gzip
import json
import os
import sys

SPORTS = ['nba', 'nhl', 'ncaam', 'nfl', 'fbs']


def main():
    repo, out = sys.argv[1], sys.argv[2]
    os.makedirs(os.path.join(out, 'tstats'), exist_ok=True)
    for s in SPORTS:
        fs = sorted(glob.glob(os.path.join(repo, 'season/data/espn', s, '*', 'team_stats.json.gz')))
        if not fs:
            print(s, 'no team_stats file')
            continue
        T = json.load(gzip.open(fs[-1], 'rt'))
        t = T.get('teams') or T.get('games') or {}
        vals = t.values() if isinstance(t, dict) else t
        teams = {}
        for v in vals:
            if not isinstance(v, dict) or not v.get('stats'):
                continue
            for k in {v.get('abbr'), v.get('nba_code')}:
                if k:
                    teams[str(k).upper()] = {'name': v.get('display') or v.get('name'), 'gp': v.get('gp'), 'stats': v['stats']}
        path = os.path.join(out, 'tstats', s + '.json')
        json.dump({'built': T.get('built'), 'source': os.path.relpath(fs[-1], repo), 'teams': teams}, open(path, 'w'), separators=(',', ':'))
        print(s, len(teams), 'teams ->', path)


if __name__ == '__main__':
    main()
