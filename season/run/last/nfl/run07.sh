set -e
cd /home/claude/season/nfl/dec07
export NFL_WX_GLOB="/home/claude/cfb-card/season/data/espn/nfl/*/weather.json.gz"
PICK_DATE=2026-12-07 python3 model.py 13 > /tmp/n07_model.log 2>&1
PICK_DATE=2026-12-07 python3 render.py > /tmp/n07_render.log 2>&1
rm -rf hub_out out/picks; mkdir -p out/picks
PICK_DATE=2026-12-07 python3 hub_build.py hub > /tmp/n07_hb.log 2>&1
python3 hub_trends.py hub_out hub/sports/nfl/games > /tmp/n07_ht.log 2>&1
PICK_AS_OF=2026-12-07 python3 build_preview.py hub '' > /tmp/n07_bp.log 2>&1
PICK_AS_OF=2026-12-07 python3 a31_fits.py hub > /tmp/n07_a31.log 2>&1
tail -n 2 /tmp/n07_render.log; tail -n 3 /tmp/n07_bp.log
