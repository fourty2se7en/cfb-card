set -e
cd /home/claude/season/nba/nov30
python3 render.py > /tmp/nba30_render.txt 2>&1
rm -rf run; mkdir -p run/final run/yday
STANDINGS_PREV=/tmp/hub/standings/nba.json python3 hub_build.py 2026-11-30 /tmp/hub/sports/nba/picks run/yday run/hub '10:05 AM' > /dev/null
cd run
python3 ../post.py 2026-11-30 hub p1 '10:05 AM' | tail -1
python3 ../post2.py 2026-11-30 p1 ../w/meta_post30g.json ../w/lineups30.txt final | tail -1
cd .. && python3 nr_drive.py 2026-11-30 > /tmp/nba30_nr.txt && cp newrules_today.json run/ && cd run
ln -s .. w
LOGGED='10:05 AM' python3 ../newdocs.py 2026-11-30 w/w/meta_post30g.json > /dev/null
python3 ../b91_post.py 2026-11-30 final ../w/meta_post30g.json > /dev/null
TSDATE=2026-11-29 python3 ../post15.py 2026-11-30 final /home/claude/cfb-card ../w/meta_post30g.json | tail -1
python3 ../w/fix30g.py
ls final | sed 's/__.*//' | sort | uniq -c
mkdir -p wu/picks wu/games && cp final/sports_nba_picks__*.json wu/picks/ && cp final/sports_nba_games__2026-11-30_*.json wu/games/
GAMES=wu/games SPORT=nba python3 /home/claude/cfb-card/season/src/hub/writeups.py wu/picks --write | tail -3
cp wu/picks/* final/
python3 ../w/patch30.py
python3 ../w/lu_merge30.py
