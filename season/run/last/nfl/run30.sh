set -e
cd /home/claude/season/nfl/nov30
export NFL_WX_GLOB="/home/claude/cfb-card/season/data/espn/nfl/*/weather.json.gz"
PICK_DATE=2026-11-30 python3 model.py > /tmp/n30_model.log 2>&1
PICK_DATE=2026-11-30 python3 render.py > /tmp/n30_render.log 2>&1
rm -rf hub_out out/picks; mkdir -p out/picks
PICK_DATE=2026-11-30 python3 hub_build.py hub > /tmp/n30_hb.log 2>&1
python3 hub_trends.py hub_out hub/sports/nfl/games > /tmp/n30_ht.log 2>&1
PICK_AS_OF=2026-11-30 python3 build_preview.py hub '' > /tmp/n30_bp.log 2>&1
PICK_AS_OF=2026-11-30 python3 a31_fits.py hub > /tmp/n30_a31.log 2>&1
python3 tools/fill30.py
tail -n 2 /tmp/n30_render.log; tail -n 3 /tmp/n30_bp.log
