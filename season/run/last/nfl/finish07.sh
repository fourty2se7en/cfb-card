set -e
cd /home/claude/season/nfl/dec07
python3 /home/claude/cfb-card/season/src/hub/writeups.py out/preview --write > /tmp/n07_wu.log 2>&1; tail -n1 /tmp/n07_wu.log
python3 tools/fix_model_sent.py out/preview/*.json
python3 tools/experts07.py
rm -rf eo; for D in 2026-12-07; do REPO=/home/claude/season/nfl/dec07/lo READ_AT="2026-12-07 ~12:00 PM Phoenix" python3 /home/claude/cfb-card/season/experts/experts.py build nfl $D experts_raw vhub eo/$D; done
python3 tools/post07.py
python3 tools/post07b.py
python3 - <<'PY'
import json,glob
for f in glob.glob('out/games/*.json'):
    g=json.load(open(f)); g['lines'].pop('draftkings_now',None); json.dump(g,open(f,'w'),ensure_ascii=False)
PY
