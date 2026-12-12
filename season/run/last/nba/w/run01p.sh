set -e
cd /home/claude/season/nba/dec02
python3 render.py > /tmp/nba01p_render.txt 2>&1
rm -rf run; mkdir -p run/final run/yday
STANDINGS_PREV=/tmp/hub/standings/nba.json python3 hub_build.py 2026-12-01 /tmp/hub/sports/nba/picks run/yday run/hub '9:30 PM Mon Nov 30 (preview)' > /dev/null
cd run
python3 ../post.py 2026-12-01 hub p1 '9:30 PM' | tail -1
python3 ../post2.py 2026-12-01 p1 ../w/meta_post01.json ../w/lineups01.txt final | tail -1
cd .. && python3 nr_drive.py 2026-12-01 > /tmp/nba01p_nr.txt && cp newrules_today.json run/ && cd run
ln -s .. w
LOGGED='9:30 PM' python3 ../newdocs.py 2026-12-01 w/w/meta_post01.json > /dev/null
python3 ../b91_post.py 2026-12-01 final ../w/meta_post01.json > /dev/null
TSDATE=2026-11-30 python3 ../post15.py 2026-12-01 final /home/claude/cfb-card ../w/meta_post01.json | tail -1
ls final | sed 's/__.*//' | sort | uniq -c
