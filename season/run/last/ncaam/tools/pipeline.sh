set -e
cd /home/claude/season/ncaam/dec19/w
rm -rf out/hubw; READ_AT="9:56 AM Dec 19" python3 src/extras.py 2026-12-19 20261218 | tail -1
python3 src/newrules_nov12.py 2026-12-19 > /tmp/ncaam_nr14.log 2>&1; tail -2 /tmp/ncaam_nr14.log
python3 src/post_nov11.py 2026-12-19 > /tmp/ncaam_post14.log 2>&1; tail -1 /tmp/ncaam_post14.log
cd ../tools; rm -rf pd gd; mkdir -p pd gd; python3 enrich.py
cd ../nb; rm -rf in out2; mkdir -p in/sports/ncaam/games out2; cp ../tools/gd/*.json in/sports/ncaam/games/; python3 news_build_local.py in ncaam 2026-12-19 out2 | tail -1
