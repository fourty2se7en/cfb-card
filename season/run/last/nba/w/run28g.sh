set -e
cd /home/claude/season/nba/nov28
python3 render.py > /tmp/nba28_render.txt 2>&1
rm -rf run; mkdir -p run/final run/yday
STANDINGS_PREV=/tmp/hub/standings/nba.json python3 hub_build.py 2026-11-28 /tmp/hub/sports/nba/picks run/yday run/hub '8:05 AM' > /dev/null
cd run
python3 ../post.py 2026-11-28 hub p1 '8:05 AM' | tail -1
python3 ../post2.py 2026-11-28 p1 ../w/meta_post28g.json ../w/lineups28.txt final | tail -1
cd .. && python3 nr_drive.py 2026-11-28 > /tmp/nba28_nr.txt && cp newrules_today.json run/ && cd run
ln -s .. w
LOGGED='8:05 AM' python3 ../newdocs.py 2026-11-28 w/w/meta_post28g.json > /dev/null
python3 ../b91_post.py 2026-11-28 final ../w/meta_post28g.json > /dev/null
TSDATE=2026-11-27 python3 ../post15.py 2026-11-28 final /home/claude/cfb-card ../w/meta_post28g.json | tail -1
python3 ../w/fix28g.py
ls final | sed 's/__.*//' | sort | uniq -c
mkdir -p wu/picks wu/games && cp final/sports_nba_picks__*.json wu/picks/ && cp final/sports_nba_games__2026-11-28_*.json wu/games/
GAMES=wu/games SPORT=nba python3 /home/claude/cfb-card/season/src/hub/writeups.py wu/picks --write | tail -3
cp wu/picks/* final/
python3 ../w/patch28.py
python3 ../w/lu_merge28.py
