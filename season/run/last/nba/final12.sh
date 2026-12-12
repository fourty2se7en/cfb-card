set -e
cd /home/claude/season/nba/dec12
python3 w/setup12.py > /dev/null 2>&1
rm -f hub_picks.json
bash w/run12.sh > /tmp/nba12_run.txt 2>&1
python3 w/patch12.py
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
rm -rf lu12 && python3 /home/claude/cfb-card/season/lineups_build.py vhub lu12 2026-12-12 nba | tail -2
python3 w/lu_merge12.py
python3 - <<'P'
import json,glob,os
V='vhub/'
for f in glob.glob('run/final/sports_nba_games__*.json'):
    b=os.path.basename(f); coll,did=b[:-5].split('__'); d=json.load(open(f)); d=d.get('data',d)
    json.dump(d,open(f'{V}sports/nba/games/{did}.json','w'),indent=1)
P
rm -rf experts_out
cd /home/claude/cfb-card && REPO=/home/claude/cfb-card READ_AT="Sat Dec 12 7:48 AM Phoenix" python3 season/experts/experts.py build nba 2026-12-12 /home/claude/season/nba/dec12/experts_raw12 /home/claude/season/nba/dec12/vhub /home/claude/season/nba/dec12/experts_out | tail -5
cd /home/claude/season/nba/dec12 && python3 w/apply_experts05.py
