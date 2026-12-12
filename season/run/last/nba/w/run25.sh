set -e
cd /home/claude/season/nba/nov25
python3 render.py > /tmp/nba25_render.txt 2>&1
rm -rf run/hub run/p1 run/final run/wu; mkdir -p run/final
STANDINGS_PREV=run/standings_prev.json python3 hub_build.py 2026-11-25 /tmp/hub/sports/nba/picks run/yday run/hub '11:50 AM' > /dev/null
cd run
python3 ../post.py 2026-11-25 hub p1 '11:50 AM' | tail -1
python3 ../post2.py 2026-11-25 p1 ../w/meta_post25.json ../w/lineups25.txt final | tail -1
cd .. && python3 nr_drive.py 2026-11-25 > /dev/null && cp newrules_today.json run/ && cd run
LOGGED='11:50 AM' python3 w/newdocs.py 2026-11-25 w/w/meta_post25.json > /dev/null
python3 ../b91_post.py 2026-11-25 final ../w/meta_post25.json > /dev/null
python3 ../post15.py 2026-11-25 final /home/claude/cfb-card ../w/meta_post25.json | tail -1
python3 ../w/fix25.py
mkdir -p wu/picks wu/games && cp final/sports_nba_picks__*.json wu/picks/ && cp final/sports_nba_games__2026-11-25_*.json wu/games/
GAMES=wu/games SPORT=nba python3 /home/claude/cfb-card/season/src/hub/writeups.py wu/picks --write | tail -1
cp wu/picks/* final/
ls final | sed 's/__.*//' | sort | uniq -c
