set -e
cd /home/claude/season/nba/nov27
python3 render.py > /tmp/nba27_render.txt 2>&1
rm -rf run; mkdir -p run/final run/yday
STANDINGS_PREV=/tmp/hub/standings/nba.json python3 hub_build.py 2026-11-27 /tmp/hub/sports/nba/picks run/yday run/hub '10:10 AM' > /dev/null
cd run
python3 ../post.py 2026-11-27 hub p1 '10:10 AM' | tail -1
python3 ../post2.py 2026-11-27 p1 ../w/meta_post27g.json ../w/lineups27.txt final | tail -1
cd .. && python3 nr_drive.py 2026-11-27 > /tmp/nba27_nr.txt && cp newrules_today.json run/ && cd run
ln -s .. w
LOGGED='10:10 AM' python3 ../newdocs.py 2026-11-27 w/w/meta_post27g.json > /dev/null
python3 ../b91_post.py 2026-11-27 final ../w/meta_post27g.json > /dev/null
TSDATE=2026-11-26 python3 ../post15.py 2026-11-27 final /home/claude/cfb-card ../w/meta_post27g.json | tail -1
python3 ../w/fix27g.py
ls final | sed 's/__.*//' | sort | uniq -c
mkdir -p wu/picks wu/games && cp final/sports_nba_picks__*.json wu/picks/ && cp final/sports_nba_games__2026-11-27_*.json wu/games/
GAMES=wu/games SPORT=nba python3 /home/claude/cfb-card/season/src/hub/writeups.py wu/picks --write | tail -3
cp wu/picks/* final/
python3 ../w/patch27.py
python3 ../w/lu_merge.py
