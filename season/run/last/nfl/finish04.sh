set -e
cd /home/claude/season/nfl/dec04
bash run04.sh
python3 tools/fill04.py
rm -rf out; python3 tools/seed04.py
python3 /home/claude/cfb-card/season/src/hub/writeups.py out/preview --write > /tmp/n04_wu.log 2>&1; tail -n1 /tmp/n04_wu.log
python3 tools/fix_model_sent.py out/preview/*.json
python3 tools/fix_lineups04.py
python3 tools/experts04.py
rm -rf eo; for D in 2026-12-06 2026-12-07; do REPO=/home/claude/season/nfl/dec04/lo READ_AT="2026-12-04 ~12:00 PM Phoenix" python3 /home/claude/cfb-card/season/experts/experts.py build nfl $D experts_raw vhub eo/$D; done
python3 tools/post04.py
