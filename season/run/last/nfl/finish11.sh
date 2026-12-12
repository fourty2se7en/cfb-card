set -e
cd /home/claude/season/nfl/dec11
python3 /home/claude/cfb-card/season/src/hub/writeups.py out/preview --write > /tmp/n11_wu.log 2>&1; tail -n1 /tmp/n11_wu.log
python3 tools/fix_model_sent.py out/preview/*.json
python3 tools/experts11.py
rm -rf eo; for D in 2026-12-13 2026-12-14; do REPO=/home/claude/season/nfl/dec11/lo READ_AT="2026-12-11 ~12:55 PM Phoenix" python3 /home/claude/cfb-card/season/experts/experts.py build nfl $D experts_raw vhub eo/$D; done
