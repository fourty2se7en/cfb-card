## Nov 27 run (Black Friday, Week 12 game day DEN@PIT 1:00 PM; preview refresh Sun/Mon)
- Folder nov27 (copied from nov26). Chrome reads: /home/claude/an/splits_nfl_nov27.txt (AN publicbetting API via the page's own resource URL), sharp_nfl_nov27.txt (rot keyed, lit class 1m5q1hm), experts_nfl_nov27_raw.txt (48 picks); Open-Meteo in tools/inputs27.py.
- Lines: tools/lines27.py = adapt_football rows with ESPN DraftKings values from dk_today.txt (DEN@PIT from odds now_1635).
- Run: build_ratings, elo, bash run27.sh (model, render, hub_build, hub_trends, build_preview, a31_fits, fill27, seed27, writeups, finish27, post27), tools/vhub27.sh (validate: 0 NFL FAIL).
- Card: Over 37.5 +101 (MODEL_ONLY_TOTAL Lean). Dropped DEN -4.5 MODEL_ONLY_SPREAD (price -104 to -114). Would-be: PIT +4.5 spread and dog_spread Strong, PIT ML dog_ml Strong, Under 37.5 total_one_sided Strong.
- Hub: 5 picks, game doc v3 (props emptied for the 10:35 task), 5 backtest (Nov 26), runs. Ledger only: 11 preview game docs, 55 preview docs, standings.
- Gaps: hist/backtest_props.py KeyError 'RUSH Over LEAN' (new prop rule names).
