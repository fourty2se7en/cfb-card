set -e
cd /home/claude/season/nba/dec07
python3 w/setup07.py > /dev/null 2>&1
rm -f hub_picks.json
bash w/run07.sh > /tmp/nba07_run.txt 2>&1
python3 w/patch07.py
python3 w/lu_merge07.py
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
mv experts_out experts_out_old_$(date +%s) 2>/dev/null || true
cd /home/claude/cfb-card && REPO=/home/claude/cfb-card READ_AT="Mon Dec 7 12:20 PM Phoenix" python3 season/experts/experts.py build nba 2026-12-07 /home/claude/season/nba/dec07/experts_raw07 /home/claude/season/nba/dec07/vhub /home/claude/season/nba/dec07/experts_out
cd /home/claude/season/nba/dec07 && python3 w/apply_experts05.py
