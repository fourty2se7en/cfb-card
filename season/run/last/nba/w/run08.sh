set -e
cd /home/claude/season/nba/dec08
H=/home/claude/season/nba/dec08/hub
python3 render.py > /tmp/nba08_render.txt 2>&1
mv run run_old_$(date +%s) 2>/dev/null || true
mkdir -p run/final run/yday
STANDINGS_PREV=$H/standings/nba.json python3 hub_build.py 2026-12-08 $H/sports/nba/picks run/yday run/hub '10:20 AM' > /dev/null
cd run
python3 ../post.py 2026-12-08 hub p1 '10:20 AM' | tail -1
python3 ../post2.py 2026-12-08 p1 ../w/meta_post08.json ../w/lineups08.txt final | tail -1
cd .. && python3 nr_drive.py 2026-12-08 /home/claude/season/nba/dec08 > /tmp/nba08_nr.txt && cp newrules_today.json run/ && cd run
ln -s .. w
LOGGED='10:20 AM' python3 ../newdocs.py 2026-12-08 w/w/meta_post08.json > /dev/null
python3 ../b91_post.py 2026-12-08 final ../w/meta_post08.json > /dev/null
TSDATE=2026-12-07 python3 ../post15.py 2026-12-08 final /home/claude/cfb-card ../w/meta_post08.json | tail -1
python3 ../w/fix08.py
ls final | sed 's/__.*//' | sort | uniq -c
mkdir -p wu/picks wu/games && cp final/sports_nba_picks__*.json wu/picks/ && cp final/sports_nba_games__2026-12-08_*.json wu/games/
GAMES=wu/games SPORT=nba python3 /home/claude/cfb-card/season/src/hub/writeups.py wu/picks --write | tail -3
cp wu/picks/* final/
