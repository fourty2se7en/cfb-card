set -e
cd /home/claude/season/nfl/dec12
python3 /home/claude/cfb-card/season/src/hub/writeups.py out/preview --write > /tmp/n12_wu.log 2>&1; tail -n1 /tmp/n12_wu.log
python3 tools/fix_model_sent.py out/preview/*.json
python3 tools/experts12.py
rm -rf eo; for D in 2026-12-13 2026-12-14; do REPO=/home/claude/season/nfl/dec12/lo READ_AT="2026-12-12 ~8:35 AM Phoenix" python3 /home/claude/cfb-card/season/experts/experts.py build nfl $D experts_raw vhub eo/$D; done
