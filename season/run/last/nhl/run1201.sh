set -e
cd /home/claude/season/nhl/dec01c
rm -rf hub; mkdir hub
python3 render.py > render_out.txt
python3 hubdocs.py
python3 hubx.py
python3 extra_nov14.py
python3 gamefix_nov14.py
RUN_DATE=2026-12-01 python3 b91_nov14.py
python3 ttflag.py
python3 /home/claude/cfb-card/season/src/hub/writeups.py hub --write | tail -1
python3 stdoc.py
