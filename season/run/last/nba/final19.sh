set -e
cd /home/claude/season/nba/dec19
python3 w/setup19.py > /dev/null 2>&1
rm -f hub_picks.json
python3 w/facts19.py
bash w/run19.sh > /tmp/nba19_run.txt 2>&1
python3 w/patch19.py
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
rm -rf lu19 && python3 /home/claude/cfb-card/season/lineups_build.py vhub lu19 2026-12-19 nba | tail -2
python3 w/lu_merge19.py
python3 - <<'P'
import json,glob,os
V='vhub/'
for f in glob.glob('run/final/sports_nba_games__*.json'):
    b=os.path.basename(f); coll,did=b[:-5].split('__'); d=json.load(open(f)); d=d.get('data',d)
    json.dump(d,open(f'{V}sports/nba/games/{did}.json','w'),indent=1)
P
rm -rf experts_out
cd /home/claude/cfb-card && REPO=/home/claude/cfb-card READ_AT="Sat Dec 19 10:20 AM Phoenix" python3 /home/claude/cfb-card/season/experts/experts.py build nba 2026-12-19 /home/claude/season/nba/dec19/experts_raw19 /home/claude/season/nba/dec19/vhub /home/claude/season/nba/dec19/experts_out | tail -5
cd /home/claude/season/nba/dec19 && python3 w/apply_experts05.py
python3 w/patch19b.py
# Dec 16 additions: why lines moved, NFL style analysis, injuries enrichment, validate
rm -rf newsout && mkdir -p newsout
NEWS_DAY=$( [ -f /home/claude/cfb-card/season/data/espn/nba/2026-12-19/news.json.gz ] && echo 2026-12-19 || echo 2026-12-16 ) python3 w/news_build_local14.py vhub nba 2026-12-19 newsout | tail -3
python3 w/news_merge19.py
python3 w/patch19c.py
python3 w/analysis19.py run/final/ w/facts19.json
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
python3 /home/claude/cfb-card/season/src/hub/validate.py vhub 2026-12-19 2>&1 | grep -i "nba\|fail" | tail -15
