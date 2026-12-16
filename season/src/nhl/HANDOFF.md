## Dec 16 run (Wed, 4 games; 10:10 to 10:25 AM Phoenix)
- Work dir dec16 (copy of dec15, scripts redated). Odds API now_1710 (10:10 AM), open_1413. AN read ~10:13 AM, DFO and RotoWire ~10:15 AM.
- review/ng.txt, review/dk.txt and w/pull/linescores.txt appended with Dec 15 (11 games; linescores from ESPN scoreboard_final). divs_raw.txt: Dec 15 cross-division games added (7).
- tier_flags.json rebuilt from /tmp/hub/meta/nhl.json (nightly applied): only change PL1_SA Lean ON. Aliases ML1=ML1_2, PL1=PL1_SA, TOT1=TOT1_DIV, TOT2=TOT2_2.
- w/sch.json built from review/ng.txt (new snippet in this run, not a tool). OUT: COL MacKinnon only.
- Card picks: PHI ML -150 (ML1_3 Strong, same bet as EXPERT_CONSENSUS Lean), VAN-ANA Over 7 +105 (TOT2_3 Strong), SJS-VGK Under 6.5 +110 (TOT2_2 Solid). 17 would-be.
- experts.py again logged the NHL side consensus as a puck line: fixed to the moneyline by hand (NYR-PHI card, VAN-ANA would-be).
- tools/keys1216.py: replaces raw rule keys (TOT2, P1O, ML1) in reasons and stale "Would-be pick" notes on card picks. Run it after exp in future runs.
