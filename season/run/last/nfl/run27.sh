set -e
cd /home/claude/season/nfl/nov27
PICK_DATE=2026-11-27 python3 model.py > /tmp/n27_model.log 2>&1
PICK_DATE=2026-11-27 python3 render.py > /tmp/n27_render.log 2>&1
rm -rf hub_out out/picks; mkdir -p out/picks
PICK_DATE=2026-11-27 python3 hub_build.py hub > /tmp/n27_hb.log 2>&1
python3 hub_trends.py hub_out hub/sports/nfl/games > /tmp/n27_ht.log 2>&1
PICK_AS_OF=2026-11-27 python3 build_preview.py hub '' > /tmp/n27_bp.log 2>&1
PICK_AS_OF=2026-11-27 python3 a31_fits.py hub > /tmp/n27_a31.log 2>&1
python3 tools/fill27.py
python3 tools/seed27.py
python3 /home/claude/cfb-card/season/src/hub/writeups.py out/picks --write > /tmp/n27_wu.log 2>&1
python3 tools/finish27.py > /tmp/n27_fin.log
python3 tools/post27.py
tail -1 /tmp/n27_render.log; tail -1 /tmp/n27_bp.log
