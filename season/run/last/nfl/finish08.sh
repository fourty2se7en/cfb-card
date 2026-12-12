set -e
cd /home/claude/season/nfl/dec08
python3 tools/fill08.py || true
rm -rf out; python3 tools/seed08.py
python3 /home/claude/cfb-card/season/src/hub/writeups.py out/preview --write > /tmp/n08_wu.log 2>&1; tail -n1 /tmp/n08_wu.log
python3 tools/fix_model_sent.py out/preview/*.json
python3 tools/experts08.py
rm -rf eo; for D in 2026-12-10 2026-12-13 2026-12-14; do REPO=/home/claude/season/nfl/dec08/lo READ_AT="2026-12-08 ~10:25 AM Phoenix" python3 /home/claude/cfb-card/season/experts/experts.py build nfl $D experts_raw vhub eo/$D; done
