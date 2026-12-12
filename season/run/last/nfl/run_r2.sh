set -e
cd /home/claude/season/nfl
PICK_DATE=2026-11-20 python3 model.py > /tmp/nfl_model.log 2>&1
PICK_DATE=2026-11-20 python3 render.py > /tmp/nfl_render.log 2>&1
rm -rf hub_out
PICK_DATE=2026-11-20 python3 hub_build.py /tmp/hub_nfl > /tmp/nfl_hb.log 2>&1
rm -f hub_out/games/2026-11-19_IND-HOU.json
python3 hub_trends.py hub_out /tmp/hub_nfl/sports/nfl/games > /tmp/nfl_ht.log 2>&1
PICK_AS_OF=2026-11-20 python3 build_preview.py /tmp/hub_nfl '' > /tmp/nfl_bp.log 2>&1
PICK_AS_OF=2026-11-20 python3 a31_fits.py /tmp/hub_nfl > /tmp/a31.log 2>&1
tail -1 /tmp/nfl_bp.log; head -1 /tmp/a31.log
