set -e
cd /home/claude/season/nfl/nov21
PICK_DATE=2026-11-21 python3 model.py > /tmp/n21_model.log 2>&1
PICK_DATE=2026-11-21 python3 render.py > /tmp/n21_render.log 2>&1
rm -rf hub_out
PICK_DATE=2026-11-21 python3 hub_build.py /tmp/hub_nfl > /tmp/n21_hb.log 2>&1
python3 hub_trends.py hub_out /tmp/hub_nfl/sports/nfl/games > /tmp/n21_ht.log 2>&1
PICK_AS_OF=2026-11-21 python3 build_preview.py /tmp/hub_nfl '' > /tmp/n21_bp.log 2>&1
PICK_AS_OF=2026-11-21 python3 a31_fits.py /tmp/hub_nfl > /tmp/n21_a31.log 2>&1
tail -1 /tmp/n21_bp.log; head -1 /tmp/n21_a31.log
