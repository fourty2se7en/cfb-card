set -e
cd /home/claude/season/nba/dec11
python3 w/setup11.py > /dev/null 2>&1
rm -f hub_picks.json
bash w/run11.sh > /tmp/nba11_run.txt 2>&1
python3 w/patch11.py
python3 w/lu_merge11.py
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
cd /home/claude/cfb-card && REPO=/home/claude/cfb-card READ_AT="Fri Dec 11 12:55 PM Phoenix" python3 season/experts/experts.py build nba 2026-12-11 /home/claude/season/nba/dec11/experts_raw11 /home/claude/season/nba/dec11/vhub /home/claude/season/nba/dec11/experts_out
cd /home/claude/season/nba/dec11 && python3 w/apply_experts05.py
