set -e
cd /home/claude/season/nfl/dec02
rm -rf out; python3 tools/seed02.py
python3 /home/claude/cfb-card/season/src/hub/writeups.py out/preview --write > /tmp/n02_wu.log 2>&1; tail -n1 /tmp/n02_wu.log
python3 tools/fix_model_sent.py out/preview/*.json
python3 tools/fix_lineups02.py
python3 tools/post02.py
