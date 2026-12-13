set -e
cd /home/claude/season/nba/dec13
H=/home/claude/season/nba/dec13/hub
python3 render.py > /tmp/nba13_render.txt 2>&1
mv run run_old_$(date +%s) 2>/dev/null || true
mkdir -p run/final run/yday
STANDINGS_PREV=$H/standings/nba.json python3 hub_build.py 2026-12-13 $H/sports/nba/picks run/yday run/hub '8:45 AM' > /dev/null
cd run
python3 ../post.py 2026-12-13 hub p1 '8:45 AM' | tail -1
python3 ../post2.py 2026-12-13 p1 ../w/meta_post13.json ../w/lineups13.txt final | tail -1
cd .. && python3 nr_drive.py 2026-12-13 /home/claude/season/nba/dec13 > /tmp/nba13_nr.txt && cp newrules_today.json run/ && cd run
ln -s .. w
LOGGED='8:45 AM' python3 ../newdocs.py 2026-12-13 w/w/meta_post13.json > /dev/null
python3 ../b91_post.py 2026-12-13 final ../w/meta_post13.json > /dev/null
TSDATE=2026-12-12 python3 ../post15.py 2026-12-13 final /home/claude/cfb-card ../w/meta_post13.json | tail -1
python3 ../w/fix13.py
ls final | sed 's/__.*//' | sort | uniq -c
mkdir -p wu/picks wu/games && cp final/sports_nba_picks__*.json wu/picks/ && cp final/sports_nba_games__2026-12-13_*.json wu/games/
GAMES=wu/games SPORT=nba python3 /home/claude/cfb-card/season/src/hub/writeups.py wu/picks --write | tail -3
cp wu/picks/* final/
