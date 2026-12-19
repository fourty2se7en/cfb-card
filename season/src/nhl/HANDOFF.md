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
## Dec 18 run (Fri, 8 games; 12:28 to 12:45 PM Phoenix, late start)
- Work dir dec18 (copy of dec17, tools redated 1218). Odds API now_1928 (12:28 PM), open_1413; CHI-OTT lines from close_1743 (it started 11 AM in Dusseldorf, Global Series, neutral site): no picks, no-pick game doc (fix1218 STARTED dict drops its pick docs and writes "started before the run" in every slot).
- AN read 12:31 PM via api.actionnetwork.com/web/v2/scoreboard/publicbetting/nhl?bookIds=15,30 from an actionnetwork.com tab (no credentials option; book 15 has splits, 30 empty). Sharp report: set select[1] with the native value setter plus a change event, read buttons with class css-1m5q1hm (blue = lit), order away/home.
- DFO 12:33 PM (regex on innerText misses goalies with no contract line; use the line scan in this run), RotoWire 12:33 PM.
- divs_raw.txt rebuilt with tools/divs1218.py from review/ng.txt through 12-17 (reproduces the Dec 16 file through 12-15 exactly). sch.json built from teams_raw last/rest fields (B2B: DET, SEA, PIT, CAR).
- OUT: MIN Kaprizov, COL MacKinnon, CHI Kane. Gibson DET day to day (Tarasov starts), Blackwood COL out (Wedgewood).
- Goalie status notes must not contain the word "out" (validate.py reads it as an injured starter): use "injured" or "unavailable".
- experts.py side consensus again a puck line: tools/ec1218.py converts MTL-BUF and NSH-NYR to the moneyline. tools/opp1218.py applies the opposing picks rule (MTL ML EC Lean over BUF +1.5 PL1_SA Lean). tools/final1218.py fixes card pick notes, rule_record from meta tiers, 1P rule label.
- Order: inj, t222_nhl (head -17), gen, edit, run1218.sh, nb news, fix, wu, gfix, experts.py, ec, exp, opp, keys, lineups_build (lu18), lu1218, final, validate (0 NHL FAIL), hub writes (3 calls, 102 docs + runs).
## Dec 19 run (Sat, 9 games; 10:00 to 10:20 AM Phoenix, main chat alone, no subagents)
- Work dir dec19 = copy of dec11 folder plus season/run/last/nhl scripts (1218 tools redated 1219). review/ng.txt, review/dk.txt (keep the F row, last occurrence) and w/pull/linescores.txt appended Dec 11 to Dec 18 from repo ng_yday.txt, dk.txt and ESPN scoreboard_final (ESPN codes LA, NJ, SJ, TB).
- Top level hubdocs, hubx, extra_nov14, stdoc, b91, gamefix, autosum, fatigue_back, ttflag carried Dec 15 dates: sed them to the run date every run.
- odds/read.py fix (B330): one game listed under two Odds API event ids (DAL-WPG: 12 row duplicate) hid its open, periods and team totals; build() now keeps the event with the most rows.
- t222.txt: keep only today's teams, first occurrence (tomorrow's games share team codes).
- tier_flags.json rebuilt from /tmp/hub meta (nightly Dec 19 applied).
- BOS-NJD started 10:00 AM before the run: no picks. Its validate FAIL (18 starters): Boston's sixth defenseman is a recall not in the repo skater logs.
- Card picks 10, would-be 37. Experts: CBS 18, Covers 2, no consensus. Chrome dropped once at 10:03 AM and came back.
