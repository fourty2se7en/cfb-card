"""Merge news_build output (newsout/) and hand-checked w/move_why15.json into run/final game docs."""
import json,glob,os
D='/home/claude/season/nba/dec15/'
MW=json.load(open(D+'w/move_why15.json')) if os.path.exists(D+'w/move_why15.json') else {}
for f in glob.glob(D+'run/final/sports_nba_games__2026-12-15_*.json'):
    d=json.load(open(f)); g=d.get('data',d); gid=os.path.basename(f).split('__')[1][:-5]; key=gid.split('_')[1]
    n=json.load(open(D+f'newsout/{gid}.json')) if os.path.exists(D+f'newsout/{gid}.json') else {}
    g['news']=n.get('news',g.get('news',[])); g['move_why']={**(g.get('move_why') or {}),**(n.get('move_why') or {}),**(MW.get(key) or {})}
    json.dump(d,open(f,'w'),indent=1); print(gid,g['move_why'])
