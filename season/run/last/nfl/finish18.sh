set -e
cd /home/claude/season/nfl/dec18
python3 /home/claude/cfb-card/season/src/hub/writeups.py out/preview --write > /tmp/n18_wu.log 2>&1; tail -n1 /tmp/n18_wu.log
python3 tools/fix_model_sent.py out/preview/*.json
python3 tools/experts18.py
rm -rf eo; for D in 2026-12-19 2026-12-20 2026-12-21; do REPO=/home/claude/season/nfl/dec18/lo READ_AT="2026-12-18 ~1:00 PM Phoenix" python3 /home/claude/cfb-card/season/experts/experts.py build nfl $D experts_raw vhub eo/$D; done
python3 tools/post18.py
python3 tools/post18b.py
