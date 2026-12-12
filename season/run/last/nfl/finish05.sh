set -e
cd /home/claude/season/nfl/dec05
bash run05.sh
python3 tools/fill05.py
rm -rf out; python3 tools/seed05.py
python3 /home/claude/cfb-card/season/src/hub/writeups.py out/preview --write > /tmp/n05_wu.log 2>&1; tail -n1 /tmp/n05_wu.log
python3 tools/fix_model_sent.py out/preview/*.json
python3 tools/fix_lineups05.py
python3 tools/experts05.py
rm -rf eo; for D in 2026-12-06 2026-12-07; do REPO=/home/claude/season/nfl/dec05/lo READ_AT="2026-12-05 ~2:00 PM Phoenix" python3 /home/claude/cfb-card/season/experts/experts.py build nfl $D experts_raw vhub eo/$D; done
python3 tools/post05.py
python3 tools/post05b.py
python3 - <<'EOF'
import json,glob
for f in glob.glob('out/games/*.json'):
    g=json.load(open(f)); g['lines'].pop('draftkings_now',None); json.dump(g,open(f,'w'),ensure_ascii=False)
EOF
