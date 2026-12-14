set -e
cd /home/claude/season/nba/dec14
python3 w/setup14.py > /dev/null 2>&1
rm -f hub_picks.json
bash w/run14.sh > /tmp/nba14_run.txt 2>&1
python3 w/patch14.py
rm -rf vhub && cp -r /tmp/hub vhub
python3 - <<'P'
import json,glob,os
V='vhub/'
for f in glob.glob('run/final/*.json'):
    b=os.path.basename(f)
    if b=='writes.json': continue
    coll,did=b[:-5].split('__'); coll=coll.replace('_','/')
    d=json.load(open(f)); d=d.get('data',d)
    os.makedirs(V+coll,exist_ok=True); json.dump(d,open(f'{V}{coll}/{did}.json','w'),indent=1)
P
rm -rf lu14 && python3 /home/claude/cfb-card/season/lineups_build.py vhub lu14 2026-12-14 nba | tail -2
python3 w/lu_merge14.py
python3 - <<'P'
import json,glob,os
V='vhub/'
for f in glob.glob('run/final/sports_nba_games__*.json'):
    b=os.path.basename(f); coll,did=b[:-5].split('__'); d=json.load(open(f)); d=d.get('data',d)
    json.dump(d,open(f'{V}sports/nba/games/{did}.json','w'),indent=1)
P
rm -rf experts_out
cd /home/claude/cfb-card && REPO=/home/claude/cfb-card READ_AT="Mon Dec 14 8:55 AM Phoenix" python3 /home/claude/season/nba/dec14/src/experts/experts.py build nba 2026-12-14 /home/claude/season/nba/dec14/experts_raw14 /home/claude/season/nba/dec14/vhub /home/claude/season/nba/dec14/experts_out | tail -5
cd /home/claude/season/nba/dec14 && python3 w/apply_experts05.py
python3 w/patch14b.py
