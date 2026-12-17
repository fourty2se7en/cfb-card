## Dec 16 run (Wed, 4 games; 10:10 to 10:25 AM Phoenix)
- Work dir dec16 (copy of dec15, scripts redated). Odds API now_1710 (10:10 AM), open_1413. AN read ~10:13 AM, DFO and RotoWire ~10:15 AM.
- review/ng.txt, review/dk.txt and w/pull/linescores.txt appended with Dec 15 (11 games; linescores from ESPN scoreboard_final). divs_raw.txt: Dec 15 cross-division games added (7).
- tier_flags.json rebuilt from /tmp/hub/meta/nhl.json (nightly applied): only change PL1_SA Lean ON. Aliases ML1=ML1_2, PL1=PL1_SA, TOT1=TOT1_DIV, TOT2=TOT2_2.
- w/sch.json built from review/ng.txt (new snippet in this run, not a tool). OUT: COL MacKinnon only.
- Card picks: PHI ML -150 (ML1_3 Strong, same bet as EXPERT_CONSENSUS Lean), VAN-ANA Over 7 +105 (TOT2_3 Strong), SJS-VGK Under 6.5 +110 (TOT2_2 Solid). 17 would-be.
- experts.py again logged the NHL side consensus as a puck line: fixed to the moneyline by hand (NYR-PHI card, VAN-ANA would-be).
- tools/keys1216.py: replaces raw rule keys (TOT2, P1O, ML1) in reasons and stale "Would-be pick" notes on card picks. Run it after exp in future runs.
- r2 (about 2:35 PM): goalie re-check from Daily Faceoff stored copy 2:25 PM (no Chrome): COL Nabokov, VGK Hill. Card picks unchanged; 2 new would-be (SJS-VGK backup goalie ML, SJS team total Under). Hub game docs v3 kept props_note from the props task.
## Dec 17 run (Thu, 8 games; 10:05 to 11:30 AM Phoenix)
- Work dir dec17 (copy of dec16, tools redated). Odds API now_1707 (10:07 AM), open_1413. AN read 10:09 AM (publicbetting API books 15/30 plus sharp report select; lit button class css-1m5q1hm = blue), DFO and RotoWire 10:12 AM.
- review/ng.txt, review/dk.txt and w/pull/linescores.txt appended with Dec 16 (4 games). w/sch.json from ng.txt (no back to backs today).
- Meta: the Dec 17 nightly NHL meta (rules patch in season/ledger/updates/2026-12-17.json) merged into w/m_nhl.json; tier_flags.json rebuilt (TOT2_2 Solid OFF, alias TOT2 too). tools/fix1217.py now reads w/m_nhl.json, not /tmp/hub meta (stale before the main chat applies the nightly; it had posted the CGY-TBL TOT2_2 would-be as the game's total pick).
- w/ledger picks refreshed from /tmp/hub plus the 40 Dec 16 NHL grade updates.
- OUT: STL Thomas (DTD, off DFO lines), BOS E. Lindholm, TBL Hagel, WSH Chychrun and Kyrou, SEA Samoskevich and Catton, UTA Sergachev. Back in: Kucherov (DFO line 1 and PP1), Pastrnak (activated Dec 16). tools/lu1217b.py adds both to the lineups (Sabourin and Steeves marked projected scratches).
- Repo skater_logs files Dylan Larkin (traded to MTL Nov 23 per DFO) under DET: repo B item.
- Card picks 12, would-be 42. STL-BOS puck line splits 0/0 at Action Network (no card pick there). Covers had no NHL picks at 10:30 AM; Action Network experts not read. CBS 16.
- Hub writes: 54 picks, 8 games, 8 inputs, 16 experts, standings (v16), runs/2026-12-17_nhl. validate.py on /tmp/vh_nhl17: 0 NHL FAIL.
