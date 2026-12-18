"""Dec 18 (B327): add every prop player from the props task's pick docs and t222_props.txt to the game doc lineup as a rotation entry."""
import json, glob
from pathlib import Path
W = Path('/home/claude/season/fbs/dec18')
POS = {'passing yards': 'QB', 'rushing yards': 'RB', 'receiving yards': 'WR'}
for f in glob.glob(str(W / 'out/games/2026-12-18_*.json')):
    gid = Path(f).stem; g = json.load(open(f))
    names = {x['player'] for s in ('away', 'home') for x in g['lineups'][s]}
    team_side = {g['away']['short']: 'away', g['home']['short']: 'home'}
    add = {}
    for pf in glob.glob(f'/tmp/hub/sports/fbs/picks/{gid}_prop_*.json'):
        d = json.load(open(pf)); d = d.get('data', d)
        if d['player'] not in names: add[d['player']] = (team_side.get(d.get('team')), POS.get((d.get('stat') or '').lower(), d.get('pos') or 'WR'), d.get('team'))
    for p in add:
        side, pos, team = add[p]
        if side is None: print('no side', gid, p, team); continue
        g['lineups'][side].append(dict(player=p, pos=pos, role=pos, starter=False, status='Expected', source='prop player (Odds API props, props task), added to the lineup per B327', note='Rotation player with a posted prop.'))
        print('added', gid, side, p, pos)
    json.dump(g, open(f, 'w'), ensure_ascii=False, indent=1)
