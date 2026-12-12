set -e
cd /home/claude/season/nfl/dec11
export TODAY=2026-12-11
export NFL_WX_GLOB="/home/claude/cfb-card/season/data/espn/nfl/*/weather.json.gz"
PICK_DATE=2026-12-11 python3 model.py 14 > /tmp/n11_model.log 2>&1
PICK_DATE=2026-12-11 python3 render.py > /tmp/n11_render.log 2>&1
rm -rf hub_out out/picks; mkdir -p out/picks
PICK_DATE=2026-12-11 python3 hub_build.py hub > /tmp/n11_hb.log 2>&1
python3 hub_trends.py hub_out hub/sports/nfl/games > /tmp/n11_ht.log 2>&1
PICK_AS_OF=2026-12-11 python3 build_preview.py hub '' > /tmp/n11_bp.log 2>&1
PICK_AS_OF=2026-12-11 python3 a31_fits.py hub > /tmp/n11_a31.log 2>&1
tail -n 2 /tmp/n11_render.log; tail -n 3 /tmp/n11_bp.log
