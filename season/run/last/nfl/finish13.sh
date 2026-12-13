set -e
cd /home/claude/season/nfl/dec13
python3 /home/claude/cfb-card/season/src/hub/writeups.py out/preview --write > /tmp/n13_wu.log 2>&1; tail -n1 /tmp/n13_wu.log
python3 tools/fix_model_sent.py out/preview/*.json
python3 tools/experts13.py
rm -rf eo; for D in 2026-12-13 2026-12-14; do REPO=/home/claude/season/nfl/dec13/lo READ_AT="2026-12-13 ~8:20 AM Phoenix" python3 /home/claude/cfb-card/season/experts/experts.py build nfl $D experts_raw vhub eo/$D; done
python3 tools/post13.py
python3 tools/post13b.py
python3 tools/fix_lineups13.py
