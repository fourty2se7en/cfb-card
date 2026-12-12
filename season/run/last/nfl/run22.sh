set -e
cd /home/claude/season/nfl/nov23
PICK_DATE=2026-11-23 python3 model.py > /tmp/n23_model.log 2>&1
PICK_DATE=2026-11-23 python3 render.py > /tmp/n23_render.log 2>&1
rm -rf hub_out
PICK_DATE=2026-11-23 python3 hub_build.py /tmp/hub23 > /tmp/n23_hb.log 2>&1
python3 hub_trends.py hub_out /tmp/hub23/sports/nfl/games > /tmp/n23_ht.log 2>&1
PICK_AS_OF=2026-11-23 python3 build_preview.py /tmp/hub23 '' > /tmp/n23_bp.log 2>&1
PICK_AS_OF=2026-11-23 python3 a31_fits.py /tmp/hub23 > /tmp/n23_a31.log 2>&1
tail -1 /tmp/n23_bp.log; head -1 /tmp/n23_a31.log
