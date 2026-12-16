set -e
cd /home/claude/season/ncaam/dec15/w
rm -rf out/hubw; READ_AT="6:31 PM Dec 15" python3 src/extras.py 2026-12-15 20261214 | tail -1
python3 src/newrules_nov12.py 2026-12-15 > /tmp/ncaam_nr14.log 2>&1; tail -2 /tmp/ncaam_nr14.log
python3 src/post_nov11.py 2026-12-15 > /tmp/ncaam_post14.log 2>&1; tail -1 /tmp/ncaam_post14.log
cd ../tools; rm -rf pd gd; mkdir -p pd gd; python3 enrich.py
cd ../nb; rm -rf in out2; mkdir -p in/sports/ncaam/games out2; cp ../tools/gd/*.json in/sports/ncaam/games/; python3 news_build_local.py in ncaam 2026-12-15 out2 | tail -1
