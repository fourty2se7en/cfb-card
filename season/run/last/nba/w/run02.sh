set -e
cd /home/claude/season/nba/dec02
python3 render.py > /tmp/nba02_render.txt 2>&1
rm -rf run; mkdir -p run/final run/yday
STANDINGS_PREV=/tmp/hub/standings/nba.json python3 hub_build.py 2026-12-02 /tmp/hub/sports/nba/picks run/yday run/hub '10:30 AM' > /dev/null
cd run
python3 ../post.py 2026-12-02 hub p1 '10:30 AM' | tail -1
python3 ../post2.py 2026-12-02 p1 ../w/meta_post02.json ../w/lineups02.txt final | tail -1
cd .. && python3 nr_drive.py 2026-12-02 > /tmp/nba02_nr.txt && cp newrules_today.json run/ && cd run
ln -s .. w
LOGGED='10:30 AM' python3 ../newdocs.py 2026-12-02 w/w/meta_post02.json > /dev/null
python3 ../b91_post.py 2026-12-02 final ../w/meta_post02.json > /dev/null
TSDATE=2026-12-01 python3 ../post15.py 2026-12-02 final /home/claude/cfb-card ../w/meta_post02.json | tail -1
python3 ../w/fix02.py
ls final | sed 's/__.*//' | sort | uniq -c
mkdir -p wu/picks wu/games && cp final/sports_nba_picks__*.json wu/picks/ && cp final/sports_nba_games__2026-12-02_*.json wu/games/
GAMES=wu/games SPORT=nba python3 /home/claude/cfb-card/season/src/hub/writeups.py wu/picks --write | tail -3
cp wu/picks/* final/

python3 ../w/patch02.py
