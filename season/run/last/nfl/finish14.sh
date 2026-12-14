set -e
cd /home/claude/season/nfl/dec14
python3 /home/claude/cfb-card/season/src/hub/writeups.py out/preview --write > /tmp/n14_wu.log 2>&1; tail -n1 /tmp/n14_wu.log
python3 tools/fix_model_sent.py out/preview/*.json
python3 tools/experts14.py
rm -rf eo; for D in 2026-12-14 2026-12-15; do REPO=/home/claude/season/nfl/dec14/lo READ_AT="2026-12-14 ~8:20 AM Phoenix" python3 /home/claude/cfb-card/season/experts/experts.py build nfl $D experts_raw vhub eo/$D; done
python3 tools/post14.py
python3 tools/post14b.py
python3 tools/fix_lineups14.py
