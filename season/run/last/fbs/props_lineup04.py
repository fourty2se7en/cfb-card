import json,glob
from pathlib import Path
H=Path('hub/sports/fbs')
need={}
for f in glob.glob('hub/sports/fbs/picks/2026-12-0[45]_*_prop_*.json'):
    p=json.load(open(f)); p=p.get('data',p); need.setdefault(p['game_id'],[]).append((p['player'],p.get('team'),p.get('stat')))
for gid,pl in need.items():
    if not Path(f'out/games/{gid}.json').exists(): continue
    g=json.load(open(f'out/games/{gid}.json')); old=json.load(open(f'/tmp/hub/sports/fbs/games/{gid}.json')); old=old.get('data',old)
    names={x['player'] for s in ('away','home') for x in g['lineups'][s]}
    for name,team,stat in pl:
        if name in names: continue
        side=None; ent=None
        for s in ('away','home'):
            for x in old.get('lineups',{}).get(s,[]):
                if x['player']==name: side=s; ent=x
        if side is None:
            side='away' if team in (g['away']['short'],g['away']['code']) else 'home'
            ent=dict(player=name,pos='RB' if 'rush' in (stat or '') else 'WR',role='Rotation',starter=False,status='Expected',source='Props task (Odds API props), ESPN game logs')
        g['lineups'][side].append(ent); names.add(name)
    json.dump(g,open(f'out/games/{gid}.json','w'),ensure_ascii=False,indent=1)
print('props lineup ok')
