set -e
cd /home/claude/season/ncaam/dec11/w
rm -rf out/hubw; READ_AT="12:45 PM Dec 11" python3 src/extras.py 2026-12-11 20261210 | tail -1
python3 src/newrules_nov12.py 2026-12-11 > /tmp/ncaam_nr11.log 2>&1; tail -2 /tmp/ncaam_nr08.log
python3 src/post_nov11.py 2026-12-11 > /tmp/ncaam_post11.log 2>&1; tail -1 /tmp/ncaam_post08.log
cd ../tools; rm -rf pd gd; mkdir -p pd gd; python3 enrich.py
cd ../nb; rm -rf in out2; mkdir -p in/sports/ncaam/games out2; cp ../tools/gd/*.json in/sports/ncaam/games/; python3 news_build_local.py in ncaam 2026-12-11 out2 | tail -1
