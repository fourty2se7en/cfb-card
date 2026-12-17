set -e
cd /home/claude/season/nba/dec17
python3 w/setup17.py > /dev/null 2>&1
rm -f hub_picks.json
bash w/run17.sh > /tmp/nba17_run.txt 2>&1
python3 w/patch17.py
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
rm -rf lu17 && python3 /home/claude/cfb-card/season/lineups_build.py vhub lu17 2026-12-17 nba | tail -2
python3 w/lu_merge17.py
python3 - <<'P'
import json,glob,os
V='vhub/'
for f in glob.glob('run/final/sports_nba_games__*.json'):
    b=os.path.basename(f); coll,did=b[:-5].split('__'); d=json.load(open(f)); d=d.get('data',d)
    json.dump(d,open(f'{V}sports/nba/games/{did}.json','w'),indent=1)
P
rm -rf experts_out
cd /home/claude/cfb-card && REPO=/home/claude/cfb-card READ_AT="Thu Dec 17 11:00 AM Phoenix" python3 /home/claude/season/nba/dec17/src/experts/experts.py build nba 2026-12-17 /home/claude/season/nba/dec17/experts_raw17 /home/claude/season/nba/dec17/vhub /home/claude/season/nba/dec17/experts_out | tail -5
cd /home/claude/season/nba/dec17 && python3 w/apply_experts05.py
python3 w/patch17b.py
# Dec 16 additions: why lines moved, NFL style analysis, injuries enrichment, validate
rm -rf newsout && mkdir -p newsout
NEWS_DAY=$( [ -f /home/claude/cfb-card/season/data/espn/nba/2026-12-17/news.json.gz ] && echo 2026-12-17 || echo 2026-12-16 ) python3 w/news_build_local14.py vhub nba 2026-12-17 newsout | tail -3
python3 w/news_merge17.py
python3 w/patch17c.py
python3 w/analysis17.py run/final/ w/facts17.json
python3 - <<'Q'
import json,glob,os
V='vhub/'
for f in glob.glob('run/final/*.json'):
    b=os.path.basename(f)
    if b=='writes.json': continue
    coll,did=b[:-5].split('__'); coll=coll.replace('_','/')
    d=json.load(open(f)); d=d.get('data',d)
    os.makedirs(V+coll,exist_ok=True); json.dump(d,open(f'{V}{coll}/{did}.json','w'),indent=1)
Q
python3 /home/claude/cfb-card/season/src/hub/validate.py vhub 2026-12-17 2>&1 | grep -i "nba\|fail" | tail -15
