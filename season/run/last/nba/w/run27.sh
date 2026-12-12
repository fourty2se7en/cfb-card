set -e
cd /home/claude/season/nba/nov26
python3 render.py > /tmp/nba26_render.txt 2>&1
rm -rf run/hub run/p1 run/final run/wu; mkdir -p run/final
STANDINGS_PREV=/tmp/hub/standings/nba.json python3 hub_build.py 2026-11-27 /tmp/hub/sports/nba/picks run/yday run/hub '11:45 AM Thu Nov 26 (preview)' > /dev/null
cd run
python3 ../post.py 2026-11-27 hub p1 '11:45 AM' | tail -1
python3 ../post2.py 2026-11-27 p1 ../w/meta_post27.json ../w/lineups27.txt final | tail -1
cd .. && python3 nr_drive.py 2026-11-27 > /tmp/nba26_nr.txt && cp newrules_today.json run/ && cd run
rm -rf w; ln -s .. w
LOGGED='11:45 AM' python3 ../newdocs.py 2026-11-27 w/w/meta_post27.json > /dev/null
python3 ../b91_post.py 2026-11-27 final ../w/meta_post27.json > /dev/null
python3 ../post15.py 2026-11-27 final /home/claude/season/nba/nov26/repo ../w/meta_post27.json | tail -1
ls final | sed 's/__.*//' | sort | uniq -c
