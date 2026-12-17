set -e
cd /home/claude/season/nfl/dec17
python3 /home/claude/cfb-card/season/src/hub/writeups.py out/preview --write > /tmp/n17_wu.log 2>&1; tail -n1 /tmp/n17_wu.log
python3 tools/fix_model_sent.py out/preview/*.json
python3 tools/experts17.py
rm -rf eo; for D in 2026-12-17; do REPO=/home/claude/season/nfl/dec17/lo READ_AT="2026-12-17 ~10:35 AM Phoenix" python3 /home/claude/cfb-card/season/experts/experts.py build nfl $D experts_raw vhub eo/$D; done
python3 tools/post17.py
python3 tools/post17b.py
