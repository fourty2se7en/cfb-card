set -e
cd /home/claude/season/nba/dec12
H=/home/claude/season/nba/dec12/hub
python3 render.py > /tmp/nba12_render.txt 2>&1
mv run run_old_$(date +%s) 2>/dev/null || true
mkdir -p run/final run/yday
STANDINGS_PREV=$H/standings/nba.json python3 hub_build.py 2026-12-12 $H/sports/nba/picks run/yday run/hub '7:50 AM' > /dev/null
cd run
python3 ../post.py 2026-12-12 hub p1 '7:50 AM' | tail -1
python3 ../post2.py 2026-12-12 p1 ../w/meta_post12.json ../w/lineups12.txt final | tail -1
cd .. && python3 nr_drive.py 2026-12-12 /home/claude/season/nba/dec12 > /tmp/nba12_nr.txt && cp newrules_today.json run/ && cd run
ln -s .. w
LOGGED='7:50 AM' python3 ../newdocs.py 2026-12-12 w/w/meta_post12.json > /dev/null
python3 ../b91_post.py 2026-12-12 final ../w/meta_post12.json > /dev/null
TSDATE=2026-12-12 python3 ../post15.py 2026-12-12 final /home/claude/cfb-card ../w/meta_post12.json | tail -1
python3 ../w/fix12.py
ls final | sed 's/__.*//' | sort | uniq -c
mkdir -p wu/picks wu/games && cp final/sports_nba_picks__*.json wu/picks/ && cp final/sports_nba_games__2026-12-12_*.json wu/games/
GAMES=wu/games SPORT=nba python3 /home/claude/cfb-card/season/src/hub/writeups.py wu/picks --write | tail -3
cp wu/picks/* final/
