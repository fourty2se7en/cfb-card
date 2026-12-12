set -e
cd /home/claude/season/nba/dec08
python3 w/setup08.py > /dev/null 2>&1
rm -f hub_picks.json
bash w/run08.sh > /tmp/nba08_run.txt 2>&1
python3 w/patch08.py
python3 w/lu_merge08.py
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
cd /home/claude/cfb-card && REPO=/home/claude/cfb-card READ_AT="Tue Dec 8 10:20 AM Phoenix" python3 season/experts/experts.py build nba 2026-12-08 /home/claude/season/nba/dec08/experts_raw08 /home/claude/season/nba/dec08/vhub /home/claude/season/nba/dec08/experts_out
cd /home/claude/season/nba/dec08 && python3 w/apply_experts05.py
