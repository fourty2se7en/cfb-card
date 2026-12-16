## Nov 17 run (Run All Cards subagent, 4:46 to about 5:10 PM Phoenix; picks posted first, then grading)

- Order reversed for the clock (Trina's brief): picks seeded about 4:50 PM before the 5 PM tips, then grade, tier rebuild, backtest. Hub meta ncaam v44 was used for today's picks; rebuild after grading wrote v45.
- Inputs: fresh clone at /home/claude/season/ncaam/repo, Odds API open_1413 vs now_2345 (4:45 PM). adapt_college.py 55 lined of 68 on the ESPN slate (13 non D1 opponents, minimal game docs). an_m.txt emptied (no Chrome, no Action Network splits). 1H lines 47 games. Scripts in scripts/ now point at /home/claude/season/ncaam/repo and /home/claude/season/ncaam/w.
- Games started before posting (no picks, picks.none "Game started before the run posted picks"): HOF@MUR 10a, RUTG@HOU 12p, ND@FLA 2:30p, MRST@ARMY, SPU@UML, LIB@SIU 4p, LIP@PUR 4:30p (plus unlined NYPM@STBK, UMA@DART 4:30p).
- A57 gap guard applied (extras.py, newrules_nov12.py from src): 65 card pick docs (53 card bets), 230 would-be docs; no card spread more than 10 from the model, the one card Over (SHU@PROV 154) has a 13.3 model gap.
- Graded Nov 16 (133 docs incl. FAMU@UTEP): card docs 15-20 -6.23u (deduped bets 11-14 -3.90u), would-be 41-57 -19.07u. CLV on 128.
- B129: FAMU@UTEP six docs re-dated to 2026-11-16 (field date, ids kept, redated note) and graded (UTEP 79-46). PEPP@ORE two docs void (push, 0u, void true; ESPN STATUS_POSTPONED, no makeup date). WASH@UTAH: no final in the repo ESPN files Nov 14 to 17 or on the web; five would-be docs stay pending (not on ESPN D1 schedule).
- Season files: y_20261115 and y_20261116 built with scripts/mky.py; games_M/box_M now 658 games through Nov 16. Backtest +64 Nov 16 docs (source "backtest Nov 17"); Nov 15 docs were already in the hub.
- Tiers (season/rebuild_tiers.py, TODAY 2026-11-17): MODEL_ONLY_SPREAD Strong turns off (18-18 -1.68u). Today's SHU +30.5 card pick (Model Only Spread Strong) was posted before the rebuild and stays as posted.
- Standings doc v11 (Nov 17 ESPN standings, AP Week 3).

## Nov 16 A57 gap guard (Trina approved Nov 16; live from the Nov 17 run)

- New src/gapguard.py: one function, apply_gap_guard(picks, game, limits), used for every NCAAM rule at the point that decides card pick or would-be pick. Limits come from hub meta/ncaam policy.gap_guard (spread_max 10, over_min 10, since 2026-11-17, written Nov 16 at meta v43); defaults 10 and 10 when the field is missing.
  - Spread gap guard: any full game spread pick (SPREAD_MOVE_05, SPREAD_MOVE_1, ROAD1DAY_FADE, MODEL_EDGE, EFF_SPREAD, MODEL_ONLY_SPREAD, NCAAM_SP_CAL, any spread rule) whose model gap is more than 10 points (|model home margin + home spread| at the line the run reads) is a would-be pick (shadow true) with conflict "Gap guard: model 12.3 points from the market (limit 10)" and gap_guard {gap, limit, kind: spread}.
  - Over gap requirement: a full game Over (OVER_ANY, OVER_2, EFF_OVER, EARLY_OVER_OPEN, MODEL_ONLY_TOTAL Over, any Over rule) needs model total minus market total of 10 or more; under 10 it is a would-be pick with conflict "Over gap guard: model 6.1 points above the market (needs 10)" and gap_guard {gap, limit, kind: over}.
  - Unders, moneylines and 1st half picks (NCAAM_1H_UNDER) are unchanged. Guarded picks count toward their tier status record like any would-be pick (rebuild_tiers.py counts them: the conflict text does not match its "another rule took the game" pattern).
- extras.py: GG.apply_gap_guard(fits, GG.ctx_build(g), GGL) right after R.candidates; eligible() returns False for a guarded fit, so it can never win the market or displace an opposing pick; shadow_doc writes the guard conflict and gap_guard. Model numbers: g['emar'] (efficiency margin) and g['etot'] against g['sp'] and g['tot'].
- newrules_nov12.py: the same guard on MODEL_ONLY_SPREAD, NCAAM_SP_CAL and MODEL_ONLY_TOTAL before the card or would-be step (game doc model.our_spread and our_total against lines), plus a final sweep over every card pick from any step: a guarded card pick moves to would-be and its game doc market entry becomes "Held back as a would-be pick" (prints the count; expected 0).
- Test on the Nov 16 working tree (rerun of extras.py and newrules_nov12.py, nothing written to the hub): card picks 34 to 26, the 8 moved docs are the four big dog spreads below; 40 would-be docs carry the guard (spreads over 10 and every Over under 10, most already off tier).
- Nov 16 check, information only, no writes (the games were under way or final): 4 card bets, 8 card pick docs, would have been would-be picks: ALCN +34.5 (gap 17.8; Spread Move 1+ Solid and Model Only Spread Strong), LBSU +30.5 (10.8; same two rules), SELA +33.5 (10.1; same), WIU +33.5 (10.5; Spread Move 1+ Lean and Model Only Spread Strong). No Nov 16 card Over picks.

## Nov 16 run (Run All Cards subagent, 1:20 to 1:40 PM Phoenix)

- Graded Nov 15: card 22-30-1 -9.87u, would-be 45-43-2 -1.55u; 13 docs left pending (FAMU@UTEP played Mon Nov 16; WASH@UTAH no ESPN final; PEP@ORE postponed). 127 pick docs (34 card, 93 would-be) for 21 lined games; 33 game docs. Odds API read now_2020 vs open_1413; no Action Network splits (cloud run). Scripts (paths now /home/claude/season/ncaam/repo) published with the A57 republish. The Nov 16 raw files and season files (games_M, box_M) are still only in the run folder /home/claude/season/ncaam/w: publish them on the next run.

## Nov 15 run (Run All Cards subagent, 6:40 to about 7:40 AM Phoenix)

- Graded Nov 14 with season/grade.py (194 picks, 0 ungraded): card 21-20 -0.58u, would-be 69-84 -21.31u. CLV on 191 (scripts/clv.py). Run folder /home/claude/ncaam1115 (scripts/ paths point at cfb15_ncaam and ncaam1115/w).
- y_20261114 from saved ESPN finals (57 games, 57 Odds API closes); season files 601 games. Backtest +144 Nov 14 docs (source "backtest Nov 15").
- Tiers (cfb-card season/rebuild_tiers.py, TODAY=2026-11-15): on ROAD1DAY_FADE Solid (3-1 +1.73u), EFF_SPREAD Solid (36-31-2 +1.36u); none off. Hub meta ncaam v38. recheck.py wanted EARLY_UNDER_OPEN, DOG_ML_1, UNDER_DROP_ANY, UNDER_DROP_2 on (rule level); not applied, rules_state_M.json restored (status follows hub meta tiers).
- Inputs: Odds API open_1413 and now_1413 (same minute, so no line moves: every move rule had zero fits; rerun later for move rules). adapt_college.py 36 lined of 44 on the ESPN slate (8 non D1 or unlined). Washington @ Utah and Florida A&M @ UTEP have Odds API lines but are not on the ESPN groups=50 slate. 1H lines 35 games.
- Action Network public betting 6:50 AM: 38 games, tickets and money on 10. AN_ALIAS Nov 15 line added to build.py. Sharp report not read.
- Standings doc rebuilt (AP plus 32 conferences, 365 teams, Overall, Conf, Streak, PPG, Opp PPG). Game docs carry away.stats and home.stats from season/data/espn/ncaam/<date>/team_stats.json.gz.
- 145 pick docs (54 card, 91 would-be) and 36 game docs seeded; Nov 14 game docs marked final (57).

## Nov 14 A48 (Trina approved 10:41 AM): split rules are disjoint

- rules.py: the looser rule of each nested pair now fires only on the band the stricter rule misses, so a game fits at most one rule of a family. moves() adds home05/away05 (0.5 to under 1 at both books), drop_lt2, drop2_out (2+ but not the 4.5 to 6.5 band) and up_lt2.
  - FAV_ML_2 "FG Favorite ML Lead 2+" -> "FG Favorite ML Lead 2" (lead exactly 2); FAV_ML_3 Lead 3+ unchanged.
  - DOG_ML_1 "FG Underdog ML Lead 1+" -> "FG Underdog ML No Line Move" (no spread move toward the dog); DOG_ML_MOVE unchanged.
  - SPREAD_MOVE_05 "FG Spread Move 0.5+" -> "FG Spread Move 0.5 to 1"; SPREAD_MOVE_1 unchanged.
  - UNDER_DROP_ANY "FG Total Drop Under" -> "FG Total Drop Under 2 Under"; UNDER_DROP_2 "FG Total Drop 2+ Under" -> "FG Total Drop 2+ Outside 4.5 to 6.5 Under"; UNDER_DROP_BAND unchanged.
  - OVER_ANY "FG Total Rise Over" -> "FG Total Rise Under 2 Over"; OVER_2 unchanged. NCAAM_1H_UNDER still fires on any OVER_* fit (same games as before).
- Keys unchanged (stricter keeps its key, looser keeps its key with the new meaning). Hub meta ncaam v36: labels, desc, tiers rebuilt.
- Ledger: 5 duplicate would-be docs deleted (all Nov 14, not card picks). 54 old UNDER_DROP (lowered) docs that met a 2+ drop moved to UNDER_DROP_2 (43) or UNDER_DROP_BAND (11), and 1 UNDER_DROP_2 doc to BAND, with rule_old and an a48 note (drop size from the run read, backfill docs from the backtest close; single book, so approximate).
- Backtest: 57 duplicate Nov 13 docs deleted; 111 old UNDER_DROP docs keyed by closing total move (ANY 32, 2+ 64, BAND 15).

## Nov 14 second run (r2, about 7:50 to 8:30 AM Phoenix, update in place)

- No regrade, no tier rebuild (hub meta ncaam v33 used as is), no backtest or standings writes.
- Fresh inputs from a new cfb-card clone (cfb14r2_ncaam): Odds API open_1413 (7:13 AM) and now_1449 (7:49 AM); ESPN slate, rankings, standings, injuries from the repo (ESPN injury list is empty for NCAAM). adapt_college.py, odds/read.py (opens now present, 59 of 61 games), scripts/inputs.py (teaminfo 71, 1H 40 games). Postponed UNCG @ COR, AF @ PAC, UL @ UNCW dropped again (ESPN shows them as state f). Washington @ Utah and Idaho St @ Seattle still not on the ESPN D1 slate.
- Action Network public betting at 7:55 AM: tickets and money on 6 games only (TULN-AKR, BRAD-GMU, STO-TTU, GWEB-SC, LSU-GONZ, SUU-WAKE); sharp report columns locked/empty.
- Pipeline rerun with READ_AT='7:49 AM' (extras.py, newrules_nov12.py, post_nov11.py) in /home/claude/ncaam1114/w2. Diff vs hub: 46 new pick docs, 89 updated (line, tier, shadow or price over 10 cents), 20 deleted (no longer qualify, games not started), 64 left alone (same pick, price within 10 cents; game doc pick entries kept at the original price). 57 game docs updated (lines, moves, splits, model, picks, notes, flags).
- Card picks 41 before and after: removed IUIN-MORE Under 163.5 and JKST-WIN Under 165.5 (FG Early Season Under vs Opener no longer fits after total drops), SP_CAL on BING, LT, MRSH, SUU, UPST; added Spread Move 1+ on DSU +15.5, ARMY +7.5, WOF +5.5, Efficiency Spread Strong BELL PK, SP_CAL on FUR, LONG, LUC, UCR, WOF; GWEB +27.5 Model Only Spread now Solid card; DSU, L-MD and UCR Model Only Spread fell to Lean (would-be).

## Nov 14 run (Run All Cards subagent, about 1 AM Phoenix, early run)

- ESPN finals for Nov 13 and the Nov 14 slate were not in the repo yet (loop pulls finals after 02:00, slates after 06:00). Both read in Chrome from the ESPN API and written into the clone in the repo format: season/data/espn/ncaam/2026-11-13/scoreboard_final.json.gz plus boxscores.json.gz (team totals only, no player lines), 2026-11-14/scoreboard.json.gz (rankings, standings, injuries copied from Nov 13). Lineups for Nov 13 games are missing (no player box scores).
- Graded Nov 13 (200 picks): card 12-10 +0.94u, would-be 89-89 -8.28u. CLV on 193: the Odds API saved closes for only 4 games, so scripts/clv.py and scripts/mky.py now fall back to the last pre-tip read (now_2207) with close_source saying so.
- B91 (A39): rules.py splits FAV_ML (FAV_ML_2, FAV_ML_3), DOG_ML (DOG_ML_1, DOG_ML_MOVE), SPREAD_MOVE (SPREAD_MOVE_05, SPREAD_MOVE_1), UNDER_DROP (UNDER_DROP_ANY, UNDER_DROP_2, UNDER_DROP_BAND), OVER (OVER_ANY, OVER_2); each single version with its own FG name. Hub meta keys alias the old key into the rule whose trigger the old picks met (old history was logged on the strict version, so SPREAD_MOVE to SPREAD_MOVE_1, DOG_ML to DOG_ML_MOVE, FAV_ML to FAV_ML_3, OVER to OVER_2; UNDER_DROP lowered and backfill to UNDER_DROP_ANY). The 16 UNDER_DROP strict and band pick docs were re-keyed (rule, rule_key, rule_old). Every other rule got an FG name (1H for NCAAM_1H_UNDER).
- extras.py: every fit whose tier is on is a card pick (rules independent); same direction picks beyond the first get doc id <game>_<side|ml|total>_<RULE> and go in game doc picks_extra; opposing picks: higher tier, then season units. newrules_nov12.py: same, plus the FG vs 1H contradiction flag (game doc flags, contradiction true on both docs).
- B84 done: build.py never picks a started game, line source label from the board row (LSRC), mark_started.py and lineups.py in scripts/.
- Postponed (ESPN): UNCG @ COR, AF @ PAC, UL @ UNCW, dropped from the slate. Odds API Washington @ Utah and Idaho St @ Seattle are not on the ESPN D1 slate (groups=50); WASH @ UTAH had been mismatched to NWWA @ WSU by adapt_college.py (row dropped, NWWA @ WSU listed with no line).
- Backtest: 232 Nov 13 docs (source "backtest Nov 14") with the new keys. Full season replay docs for the new keys without an alias (FAV_ML_2, DOG_ML_1, SPREAD_MOVE_05, UNDER_DROP_2, UNDER_DROP_BAND, OVER_ANY) not written yet (bt/out_M.json has them, 786 docs).
- Action Network at 1 AM: openers only, no ticket or money percentages, sharp report locked. No 1H lines posted yet (Odds API now_periods had team totals only).


## Nov 13 run (Run NCAAM Card subagent, 3:05 to 3:45 PM Phoenix)

- Graded Nov 12 with season/grade.py (80 picks, 0 ungraded): card 19-14 +3.36u, would-be 30-17 +10.60u; CLV on 73 of 80 (scripts/clv.py).
- y_20261112 from saved ESPN finals (24 D1 games, 22 Odds API closes); season files 489 games. Backtest +40 Nov 12 docs (source "backtest Nov 13"), from the Nov 12 download plus local adds (no full re-download).
- Tiers: cfb-card season/rebuild_tiers.py (A36, A37): DOG_ML Strong turns on (2-1 +1.32u). Hub meta ncaam v30.
- recheck.py wanted SPREAD_MOVE strict to lowered; held at strict (hub meta, status records are on strict). Reported for review.
- Inputs: adapt_college.py (55 lined of 61), inputs.py (teaminfo, 1H 49 games), espn_board copied to t_<date>. Games tipped before the run (10a, 1p, 3p) marked started (scripts/mark_started.py); no picks for them.
- New scripts/lineups.py builds data/raw/lineups_m_<date>.txt from saved ESPN box scores (only Nov 11 and 12 saved, 13 of 55 games got lineups).
- Standings doc rebuilt from saved ESPN standings (32 conferences, 365 teams) plus AP Top 25 (B77 part).
- Action Network: public betting spread splits only (41 games); sharp report columns are locked placeholders (no signals readable); no totals splits. No expert pulls.

## Nov 12 run (Run NCAAM Card subagent, 3:30 to 4:00 PM Phoenix): first run on the new data path (A27/A28)

- texas222 retired. Lines: cfb-card repo `season/adapt_college.py ncaam <date> data` (t222_m.txt = The Odds API median of books with ESPN codes; espn_today_m.txt; espn_board.txt; ap_poll.json). build.py accepts ESPN codes (line ~249) and extras.py matches 1H rows by ESPN code. line_source on docs: "The Odds API median of books". User facing texas222 strings replaced.
- 1H lines: The Odds API periods_now h1 (else periods_close) written as data/raw/t222_m1h_<date>.txt in the old row format by the run's inputs step (19 of 24 lined games). teaminfo_m_<date>.txt and t_<date>.txt built from the saved ESPN scoreboard; lineups from the saved ESPN box scores (only Nov 11 boxes are in the repo, so most teams have no lineup: B46).
- Graded Nov 11 with season/grade.py (88 picks, 0 ungraded): card 11-23 -12.24u, would-be 22-31-1 -10.18u. CLV on 8 picks only: the Odds API saved closes for 6 Nov 11 games (the loop's closes started Nov 12).
- y_20261111.txt built from the saved ESPN finals and box scores (48 D1 games); closes from the saved pre-tip board where the Odds API had none. Season files 465 games. Backtest +116 Nov 11 docs (source "backtest Nov 12"); backtest.py skips meta rules that rules.py does not define (NCAAM_SP_CAL, MODEL_ONLY_*, NCAAM_1H_UNDER).
- Tier rebuild (Season Cards tools/rebuild_tiers.py.txt, status record): EARLY_UNDER_OPEN Solid on, EARLY_UNDER_OPEN Strong off, EARLY_OVER_OPEN Lean off, EFF_SPREAD Strong off. Hub meta ncaam v28.
- New: src/newrules_nov12.py (run after extras.py, before post_nov11.py): NCAAM_SP_CAL (walk-forward logistic calibration on final game docs, 229 games), MODEL_ONLY_SPREAD (off, would-be), MODEL_ONLY_TOTAL (on), NCAAM_1H_UNDER (game prop, 1st half Under when the OVER rule fits; direction_flag when the card total is Over). Tiers: model gap 1 point per 2 (cap 4); 1H Under uses the OVER fit's signal lead. No per tier replay yet for these four (no backtest docs): tiers follow the rule's All status.
- Action Network: public betting page only (spread tickets and money); no sharp report or totals splits this run.

## Nov 11 run (Run All Cards subagent, 1:15 to 2:10 PM Phoenix)

- Graded Nov 10 (111 pending): card 18-26-3, -9.63u; would-be 30-32-2, -5.27u. Every graded pick now carries close_line, close_price, clv and close_source (The Odds API closing median when the event matched, else the DraftKings close from ESPN). Grader: /grade/grade.py in the run folder (not published); logic: spread clv = pick number minus close, total clv = points beaten, moneyline clv = implied win chance gained.
- Appended Nov 10 (56 games); season files 417 games. Backtest: 141 new Nov 10 docs (source "backtest Nov 11").
- Re-check (every game): EARLY_UNDER_OPEN 52-45 +2.27u flipped the code switch to on; reverted because rule and tier status now follow the hub meta real pick tiers (Trina, Nov 11). rules_state_M.json on flags are synced to hub meta at the start of every run.
- extras.py (Nov 11): every rule fit is logged. Card pick per market = the build pick when its tier is on, else the eligible fit with the highest tier then best tier units; eligible = hub meta tiers[tier].on (rule on flag when the tier is missing). Every other fit is a would-be pick, doc id <date>_<AWAY>-<HOME>_<side|ml|total>_<RULE_KEY>, with conflict in plain words. Fixed: a card pick from another rule no longer inherits the build ledger's pick and price (PAC @ LBSU). PK lines show as PK. summary {for, against} on every pick doc and game doc pick; none plus analysis on no pick markets; market on every reason and against item; experts come from data/experts_today.json.
- post_nov11.py: game doc lineups (starting five plus top reserve from ESPN box scores of each team's last 3 games), player ratings (percentile of points + 0.7 rebounds + assists among today's pool), unit ratings (Scoring, Rebounding, Playmaking, Bench), model.adjustments (none: ESPN listed no injuries) and ESPN BPI win chance. Raw: data/raw/lineups_m_<date>.txt.
- build.py: ALIAS for COLL OF CHARLESTON, TEMPLE, PEPPERDINE, SAM HOUSTON, STEPHEN F. AUSTIN, ABILENE CHRISTIAN; AN_ALIAS Charleston, Temple.
- The Odds API: no open pull for Nov 11 in odds/data (only a 9:06 AM close); today's opens came from the Nov 10 1:47 PM open file (games starting Nov 11). Credits 19,794.
- The rendered sport page (index.html) still shows only the build's live rule fits; the 48 card picks live in the Season Cards hub.

## Nov 10 run (Run All Cards subagent, 2:45 PM Phoenix)

- Graded Nov 9: no card picks; 84 would-be picks 49-34-1, +9.68u (SPREAD_MOVE 12-6 +4.59u, UNDER_DROP 8-3 +4.04u, EFF_SPREAD 13-10 +1.70u, EFF_OVER 5-3 +1.55u, EARLY_UNDER_OPEN 8-7 +0.08u, EARLY_OVER_OPEN 2-2 -0.18u, OVER 1-3-1 -2.09u).
- Appended Nov 9 (34 games); season files 361 games. append.py now skips missing women's files and negates the saved board's spread open when the board listed home and away the other way round (that bug had flipped the Nov 8 HOU-CAL and USC-WICH opens in games_M and box_M; both rows fixed).
- Re-check (season only policy, 7 pick minimum): no switches. EARLY_UNDER_OPEN 44-40, 0.00u (Close: turns on at any green). Live: DOG_ML 6-3 +4.96u, ROAD1DAY_FADE 1-0 +0.91u.
- Tiers (hub meta, Season Cards Nov 9): extras.py now logs picks from upgraded tiers of inactive rules as card picks (tier_upgrade true; one per market, highest tier season units first) and moves downgraded tiers of active rules to would-be picks. Today 47 card picks (4 from live rules, 43 from upgraded tiers) and 64 would-be picks.
- B5: build.py reads data/raw/odds_ncaam_<date>.json (The Odds API median open, cfb-card odds/read.py) and uses it when the Action Network or DraftKings opener is missing; names matched through teaminfo (56 of 56 today). Openers line on game docs lists it.
- B6: extras.py ids are letters and digits only (M-OH becomes MOH, same as the backtest). backtest.py takes GAMES_DIR (download of hub sports/ncaam/games) and uses the card's away/home order for neutral site games listed the other way round. Old Nov 7 and Nov 8 docs left as they are.
- B7: closing first half lines come from The Odds API periods_close (odds_ncaam_<YD>_close.json) onto yesterday's game docs (periods_close) and GAMELOG plines. Nov 9 had one game with a close (paid key started late Nov 9); full coverage from Nov 10.
- B24: US English in rules.py, build.py, results.js, card.css, backtest writeup and hub meta labels (Favorite moneyline).
- New raw files: y_20261109, t_20261110, espn_board_20261110, an_m_20261110, t222_m_20261110, t222_m1h_20261110, teaminfo_m_20261110, odds_ncaam_20261110.json (open), odds_ncaam_20261109_close.json.
- Experts (Action Network profiles, named people only): Colby Marchio 7 picks and Stuckey 2 picks on FLA-FSU, MSU-DUKE, MEM-VAN, ILL-TTU, KU-UK (EXP block in extras.py). JMann (handle only) skipped. No CBS, ESPN, FOX, VSiN or Covers pull this run.

## Nov 9 run (project chat, 4:15 PM Phoenix, late start)

- Graded Nov 8: card 3-4 -1.31u (EARLY_UNDER_OPEN 3-3 -0.31u, DOG_ML 0-1 -1.00u); would-be picks 33-32 -2.69u. HOU-CAL and USC-WICH ledger docs list home and away the other way round from ESPN (neutral site, Stateline NV); graded by team code, finals correct. Game docs for both now carry neutral true and status final; season rows carry nu=1 from ESPN.
- Appended Nov 8 (29 games); season files now 327 games, Nov 2 to Nov 8. append.py stops with FileNotFoundError on season/games_W.txt after writing the men's rows (this artifact has no women's season files); harmless, men's rows are written first.
- Re-check: EARLY_UNDER_OPEN off (policy, hold ended Nov 8): season and Nov 36-33, -0.27u at the closing total. UNDER_DROP variant moved to strict (strict -13.00u vs lowered -13.73u); rules_state season record patched to the strict record by hand because recheck.py writes the record before it moves the variant.
- Live rules now: DOG_ML (5-2 +4.82u), ROAD1DAY_FADE (1-0 +0.91u). Nov 9 slate: 34 lined games, no card picks; 84 would-be (shadow) picks logged for games not yet started.
- Backtest: 76 new Nov 8 docs (source "backtest Nov 9"). Backtest ids follow ESPN home and away (2026-11-08_CAL-HOU_*, WICH-USC_*), ledger ids follow the card (HOU-CAL, USC-WICH). Nov 7 BELL @ M-OH: ledger id BELL-M-OH (extras.py safe keeps the hyphen), backtest id BELL-MOH. Not fixed.
- extras.py: finals on game docs now also match when ESPN lists home and away the other way round; EXP block emptied (no expert pulls on Nov 9, late start).
- build.py: ALIAS for APPALACHIAN ST, GRAMBLING, ALABAMA AM (texas222 names).
- The Odds API: opening lines for 71 men's games saved as data/raw/odds_ncaam_20261109.json (from the cfb-card clone, odds/read.py). Not wired into build.py yet; no Odds API data exists before Nov 9.
- New raw files: y_20261108, t_20261109, espn_board_20261109, an_m_20261109, t222_m_20261109 (MEN plus EXTRA GAMES), t222_m1h_20261109 (1H for all 17 main menu games), teaminfo_m_20261109, odds_ncaam_20261109.json.

## Dec 2 run (Run All Cards subagent, about 10:00 to 11:20 AM Phoenix; folder /home/claude/season/ncaam/dec02)

- No regrade, no tier changes (Dec 2 nightly applied by the main chat; tiers from /tmp/hub/meta/ncaam.json: FG Favorite ML Lead 2 Solid and FG Efficiency Spread 3+ Strong now off).
- Inputs: adapt_college.py with ESPN DraftKings lines (credit pause), open_1413 vs now_1658; 71 games on the slate, 63 lined. espn_board label fixed to ESPN DraftKings before build. Every opener sign checked against the moneyline: no flips needed (NAVY@NJIT, CAM@LONG, COR@LIU, CAL@UTAH are real moves through zero; Action Network book 30 opens differ for NAVY and UNLV).
- Season files: Nov 30 rows taken from dec01c, Dec 1 appended (mky.py + append.py): games_M/box_M 1353 rows. Backtest replay +191 docs (Nov 30 28, Dec 1 163), ledger only.
- Started before posting: UMBC@ARMY 9a, BOBJ@GWEB 9a (no line), JKST@MEM 10a. No 11 AM games.
- Action Network in Chrome 10:05 AM: public betting page data (book 15, open book 30); spread splits 0/0 on 38 of 66 games (not posted yet). Sharp report pro_report on 2 games only (CAL@UTAH, UNLV@SF).
- Pipeline: tools/pipeline.sh (extras, newrules, post_nov11, enrich, news_build_local), gen30.py, fin.py, then new tools: apply_experts.py (experts.py patches), finalize.py (lineups from season/lineups_build.py, line source text), fixgame.py (game doc picks.side pointed at a would be pick dropped by the opposing picks rule on UTM@EKU and BELL@MORE; now the kept card pick), short.py (hub short forms), standings.py (ESPN standings + AP Week 5), mkledger2.py.
- Experts (experts.py): CBS 124, Action Network 6 named, Covers 2, VSiN 1 (Burke ND +7.5); 3 FG Expert Consensus would be picks (NEB -7.5, ULM@LAM Under 162.5, ND +5.5 Solid).
- Validator 0 FAIL on vhub. Hub: 74 card picks and 63 game docs (short form), runs doc. Ledger only: 250 would be picks, 133 experts, 52 Dec 1 finals, 191 backtest, standings.

## Dec 4 run (Run All Cards subagent, about 11:35 AM to 12:40 PM Phoenix; folder /home/claude/season/ncaam/dec04)
- No regrade, no tier changes (Dec 4 nightly applied by the main chat). Tiers from /tmp/hub/meta/ncaam.json; Dec 3 nightly switches used: FG Spread Move 0.5 to 1 Lean, FG Total Drop 2+ Outside 4.5 to 6.5 Under Lean, FG Efficiency Spread 3+ Lean on.
- Inputs: adapt_college.py on Odds API median of books (credit pause over), now_1831 vs open_1413, 1H lines from now_periods_1831 (scripts/inputs.py). 21 games on the slate, 18 lined (JVCU@PV, AUGC@LUC, WTBG@UNI non D1, no line). No sign flips; largest Odds API move SHSU@RICE total 158 to 156.
- Season files: Dec 3 appended (open board rebuilt with adapt_college for 2026-12-03, mky.py, append.py): games_M/box_M 1440 rows. Backtest Dec 2 (187) and Dec 3 (73) docs, ledger only.
- post_nov11.py needs data/raw/t_<date>.txt (copy of espn_board.txt) and data/raw/lineups_m_<date>.txt (scripts/lineups.py <YYYYMMDD>) before it runs.
- Action Network in Chrome about 11:45 AM: public betting page data (book 15, open book 30), 19 games; spread splits posted on all lined games. ML and total ticket percentages read 90%+ on one side in most games (as posted). Sharp report: FAMU@NORF only.
- NCAAM_1H_UNDER fires again with 1H lines: 5 fits (CONN@ILL, MSM@NIA, QUIN@IONA, MRMK@SIE, BRAD@UNT), all would be (Lean tier off).
- Experts: CBS 36, Action Network 9 named (ncaab/picks page data initialExpertsResponse; Action CBB Model skipped), VSiN 2 (Burke), Covers 0 (computer picks only). 2 FG Expert Consensus would be picks (ILL -4.5 Solid, RID@CAN Under 139.5 Lean).
- Bug fixed in season/experts/experts.py load_lines: it took the last now_*.csv.gz, which is now_periods_*, so consensus found no full game lines. Work copy skips _periods_ files (src/experts/experts.py).
- Write ups: srcfix.py replaced leftover "DraftKings" opener wording with Odds API median wording; openers string drops the DraftKings piece.
- Validator 0 FAIL for NCAAM on vhub. Hub (short form): 28 card picks, 58 would be picks, 18 game docs, runs doc. Ledger only: 47 experts, 128 Dec 2 expert grades, 63 Dec 2 finals, 260 backtest, standings.
## Dec 7 run (Run All Cards subagent, about 11:50 AM to 12:40 PM Phoenix; folder /home/claude/season/ncaam/dec07)
- No regrade, no tier changes (Dec 7 nightly applied by the main chat; no NCAAM switches). Tiers from /tmp/hub/meta/ncaam.json.
- Inputs: adapt_college.py on the Odds API median of books (now_1847 vs open_1413), 1H lines from now_periods_1847 (scripts/inputs.py): 20 games on the ESPN slate, 14 lined (SOVA@WCU tipped 9 AM; 5 other non D1 opponents unlined). Every line checked against its moneyline: no sign flips, no hash event ids. Earliest lined tip 5 PM; all picks posted about 11:55 AM.
- Season files: Dec 6 appended (mky.py 34 rows, append.py): games_M/box_M 1605 rows. Backtest: 76 Dec 6 docs (backtest.py with GAMES_DIR, BT_SOURCE "backtest Dec 7"), ledger only.
- Action Network in Chrome (own tab, closed) about 12:05 PM: public-betting page data (book 15, open book 30), spread splits on all 14 games (an/splits_dec07.txt written by a JS map over __NEXT_DATA__ scoreboardResponse.games, same line format as before). Sharp report: pro_report on 1 game (IND@IOWA). Expert picks page held only Dec 6 picks.
- Pipeline (same as Dec 6): tools/pipeline.sh, gen30.py, fin.py, post3.py, season/lineups_build.py vhub lu, finalize.py, fixgame.py, srcfix.py, DraftKings -> Odds API median text swap on today's docs, apply_experts.py, standings.py, short.py (plus s_ chunks for would be docs), mkledger5.py. Old Dec 6 tools/w, fin, led, wu outputs moved to tools/old06 (gen30/fin read every tools/w/*.json, so stale chunks must be moved out first). mk_an.py date prefix ('12-08T' if UTC hour <10 else '12-07T') must be updated by hand each day.
- Card: 17 docs (15 bets). Opposing picks: DOG_ML_1 Lean on NOLA, SELA, LAF dropped for the FG Model Spread Calibrated Lean side on the other team; FDU +17 FG Efficiency Spread Lean dropped for FOR -17 FG Spread Move 1+ Strong. NCAAM_1H_UNDER: 5 fits, all would be.
- Experts: CBS 27 (NJIT@HALL Over 136.5 unmatched), Action Network 0, VSiN 0, Covers 0. No FG Expert Consensus picks.
- Validator 0 FAIL on vhub. Hub (short form): 17 card picks, 56 would be, 14 game docs, runs doc. Ledger only: 27 experts, 68 Dec 6 expert grades, 34 Dec 6 finals, 76 backtest, standings. Hub at 20,046 of 25,000 documents.
## Dec 8 run (Run All Cards subagent, about 9:36 to 10:00 AM Phoenix; folder /home/claude/season/ncaam/dec08)
- No regrade. Tiers from /tmp/hub/meta/ncaam.json with the Dec 8 nightly switch: FG Efficiency Spread 3+ Strong off (49-45 -0.52u); its 4 fits today are would be picks.
- Inputs: adapt_college.py on the Odds API median of books (now_1635 vs open_1413), 1H lines from now_periods_1635 (scripts/inputs.py): 56 games on the ESPN slate, 43 lined. Every spread sign matches its moneyline (espn_board field 15 is the home spread, field 18 the home moneyline). No spread move 2+ or total move 3+.
- Season files: Dec 7 appended (mky.py 14 rows, append.py): games_M/box_M 1619 rows. Backtest: 42 Dec 7 docs (backtest.py with GAMES_DIR, BT_SOURCE "backtest Dec 8"), ledger only. tools/board_check.py is stale (Nov 28 paths); do the sign check inline.
- Action Network in Chrome (own tab, closed) about 9:40 AM: public betting page data (__NEXT_DATA__ scoreboardResponse, book 15, open book 30) written as an/splits_dec08.txt by a JS map (line: AWAY|HOME|names|HH:MM UTC|bets|S<home spread>@<price>:<home tix>/<home money>|M<away ml>/<home ml>:<home tix>/<home money>|T<total>:<over tix>/<over money>|O<open home spread>,<open total>|status). Output truncates near 900 characters: read 850 character slices. Spread splits on 27 of 43 lined games. Sharp report: BEL@UAB only. HOU@ALA listed home/away reversed on Action Network (mk_an.py swaps it).
- Pipeline: tools/pipeline.sh, gen30.py, fin.py, post3.py, season/lineups_build.py vhub lu, finalize.py, fixgame.py, srcfix.py, sed "· DraftKings " and "DraftKings spread/total opened" to "Odds API median" on today's docs, experts.py build (hub arg = vhub), apply_experts.py, standings.py, short.py, mkledger5.py. ESPN news for Dec 8 landed after the pipeline: news_build_local.py rerun on the vhub game docs and merged (53 items).
- Action Network experts: experts.py reads them only from sports/ncaam/experts docs, not from a raw lines file; two docs written to vhub (Mike Calabrese UMBC -4.5, Colby Marchio USC -10.5). CBS 86 (UT-RIO GRANDE VALLEY renamed in the raw line to match). Covers 0, VSiN no article. No FG Expert Consensus picks.
- Card: 46 docs (41 bets). No opposing card picks. NCAAM_1H_UNDER: 11 fits, all would be.
- Validator 0 FAIL on vhub. Hub (short form): 46 card picks, 43 game docs, runs doc. Ledger only (pending_hub): 172 would be picks (too many for a reliable hub write), 88 experts, 25 Dec 7 expert grades, 14 Dec 7 finals, 42 backtest, standings.
## Dec 11 run (Run All Cards subagent, about 12:25 to 1:10 PM Phoenix; folder /home/claude/season/ncaam/dec11)
- No regrade. Tiers from /tmp/hub/meta/ncaam.json with the Dec 9 to 11 nightly switches: FG Efficiency Spread 3+ Solid and Strong on (Lean already on). 3 Solid card picks (COLU -10.5, PV +18.5, UNI +11.5); no Strong fits.
- Inputs: adapt_college.py on the Odds API median of books (now_1921 vs open_1413), 1H lines from now_periods_1921 (scripts/inputs.py): 17 games on the ESPN slate, 14 lined (KCU@LIB, CMBL@UNA non D1; BRES@EVAN unlined). DEN@UTSA and BRES@EVAN tipped 10 AM: no picks. Every spread sign matches its moneyline (WYO@CSU near pick: CSU +1 with ML -105/-115, consistent). No spread move 2+ or total move 3+.
- Season files: Dec 8, 9, 10 appended (no runs Dec 9 and 10: boards for those dates rebuilt with adapt_college into data/raw/espn_board_2026120{9,10}.txt, then mky.py + append.py): games_M/box_M 1715 rows. Backtest: 287 Dec 8 to 10 docs (backtest.py with GAMES_DIR=/tmp/hub games, BT_SOURCE "backtest Dec 11"), ledger only.
- Action Network in Chrome (own tab, closed) about 12:40 PM: public betting page data written as an/splits_dec11.txt (same line format; JS map over __NEXT_DATA__ scoreboardResponse.games, markets['15'].event spread/moneyline/total with bet_info, markets['30'] for the open). Sharp report: no pro_report on any game. Experts: ncaab/picks initialExpertsResponse.response.profiles (Bitler UNCG@NCSU Under 150.5, DiSturco TENN -1.5, Minion MEM ML; game ids resolved via actionnetwork.com/ncaab-game/x/<id>), written by hand as vhub experts docs; CBS 26 (snippet from season/experts/SOURCES.md). Covers and VSiN not read.
- Pipeline unchanged from Dec 8: tools/pipeline.sh, gen30.py, fin.py, post3.py (fresh vhub = copy of /tmp/hub meta, standings and sports/ncaam), season/lineups_build.py vhub lu, finalize.py, fixgame.py, srcfix.py, openers regex drops the " · DraftKings ..." piece, experts.py (dec04 work copy) build, apply_experts.py, standings.py, short.py and mkledger5.py now skip the props task's _prop_ docs.
- Card: 18 docs (18 bets). No opposing card picks. NCAAM_1H_UNDER: 3 fits, all would be.
- Validator 0 FAIL on vhub. Hub (short form): 18 card picks, 13 game docs, runs doc. Ledger only (pending_hub): 42 would be picks, 29 experts, 287 backtest, standings.

## Dec 12 run (Run All Cards subagent, about 7:43 to 8:50 AM Phoenix; folder /home/claude/season/ncaam/dec12)
- No regrade, no tier changes. Tiers from /tmp/hub/meta/ncaam.json (FG Efficiency Spread 3+ Solid off per the Dec 12 nightly; its fits are would be).
- New container: scripts from season/run/last/ncaam (w/src) plus repo data/ and season/ moved to w/data and w/season, with symlinks w/src/season and w/src/data (extras.py and build.py read src/season; without the link build.py runs with no current season efficiency ratings and extras.py stops).
- Season files: the repo copy (season/src/ncaam/season) ended Nov 29. Nov 30 to Dec 11 rebuilt here (adapt_college boards per date, mky.py, append.py): games_M/box_M 1729 rows. Updated copies in src/ncaam/games_M.txt and box_M.txt (repo path season/src/ncaam/season/).
- NCAAM_SP_CAL needs w/hub/sports/ncaam/games (copy of /tmp/hub games): without it newrules prints "SP_CAL history 0" and the rule (Lean on) silently makes no picks. With it: 801 history games, 68 card picks today.
- gapguard.py: the run copy returns [] (A57 retired Nov 19, A68); the repo copy still applies the guard. Use src/ncaam/gapguard.py (repo path season/src/ncaam/gapguard.py).
- Inputs: Odds API median of books now_1441 vs open_1413, 1H from now_periods_1441 (79 games). 102 on the ESPN slate, 91 lined (11 non D1 or unlined). All spread signs match moneylines.
- Action Network in Chrome 7:58 AM (own tab, closed): public betting __NEXT_DATA__ written straight to the page as text and read with get_page_text (no 900 character slicing needed). Spread splits on about 25 games (early), ML and total tickets on most. Book 30 openers differ in sign from now on near pick games (VILL-WIS, KU-CONN, OSU-ND, MIA-TEX, GONZ-CREI); build.py uses them as the AN opener (SPREAD_MOVE rules). Sharp report: no pro data. mk_an.py date prefix now 12-13T/12-12T.
- Experts: CBS 177 (staff), Action Network 9 named (vhub experts docs). Covers and VSiN not read. 2 FG Expert Consensus would be picks.
- Pipeline: pipeline.sh, gen30, fin, post3, lineups_build, finalize, fixgame (TNTC-ARIZ side to TNTC +23.5 SP_CAL), srcfix, openers regex, "DraftKings spread opened" relabeled Odds API median, experts.py (repo copy, periods fix included), apply_experts, standings, short, mkledger5.
- Card: 117 docs (SP_CAL Lean 68, OVER_ANY Lean 20, EFF_SPREAD Lean 18 and Strong 1, DOG_ML_1 Lean 4, SPREAD_MOVE_1 Solid 3, DOG_ML_MOVE Solid 2, UNDER_DROP_2 Lean 1). No opposing card picks. Validator 0 FAIL.
- Hub (short form): 117 card picks, 91 game docs, runs doc. Ledger only (pending_hub): 307 would be, 186 experts, 29 Dec 11 expert grades, 13 Dec 11 finals, 40 Dec 11 backtest, standings.

## Dec 13 run (Run All Cards subagent, about 7:55 to 8:15 AM Phoenix; folder /home/claude/season/ncaam/dec13)
- No regrade, no tier changes. Tiers from /tmp/hub/meta/ncaam.json (Dec 13 nightly: FG Efficiency Spread 3+ Lean off, Solid on; FG Model Only Spread Strong on).
- Folder copied from dec12; every tool path and date shifted with one sed (dec12 to dec13, 2026-12-12 to 2026-12-13, 2026-12-11 to 2026-12-12; mk_an UTC date prefixes 12-14T/12-13T). B287: w/hub/sports/ncaam/games = copy of /tmp/hub games (SP_CAL history 814).
- Inputs: adapt_college.py on Odds API median of books, now_1455 vs open_1413 (about 90 minutes apart, so no spread move 2+ or total move 3+); 36 on the ESPN slate, 28 lined; 1H lines 23 games. All spread signs match moneylines.
- Season files: Dec 12 appended (mky.py + append.py, 91 games, 91 Odds API closes): games_M/box_M 1820 rows (src/ncaam/, repo season/src/ncaam/season/).
- Action Network in Chrome 7:59 AM (own tab, closed): public betting __NEXT_DATA__ (book 15 bet_info, book 30 open) written to the page and read with get_page_text; spread splits on 3 games only (early), ML and total tickets on most. Sharp report: DOM signal buttons (columns 3 to 7, two buttons each, lit class css-1m5q1hm), keyed by away rotation; rows without a rotation number mapped by team names by hand (an/sharp_raw.txt -> sharp_dec13.txt); 27 games with signals. AN lists McNeese @ LMU, ESPN LMU @ MCN (mk_an swap).
- Experts: CBS 54 (staff), Covers 1 (Colby Marchio TTU -5.5), Action Network 0 pending at 8 AM, VSiN not read. 1 FG Expert Consensus would be (TTU -6 Lean).
- Pipeline: pipeline.sh, gen30, fin, post3 (vhub = full copy of /tmp/hub sports/ncaam + meta + standings), lineups_build, finalize, fixgame (CCSU-LMD side L-MD ML -> CCSU -1.5), srcfix, openers regex (drops " · DraftKings ..."), experts.py, apply_experts, standings, short, mkledger5. Backtest Dec 12: 246 new docs (BT_SOURCE "backtest Dec 13").
- Card: 26 docs (SP_CAL Lean 17, EFF_SPREAD Solid 3, OVER_ANY Lean 4, DOG_ML_1 Lean 1, SPREAD_MOVE_1 Strong 1). No opposing card picks. Validator 0 FAIL.
- Hub (short form): 26 card picks, 28 game docs, runs doc (all version 1). Ledger only (pending_hub): 95 would be, 55 experts, 182 Dec 12 expert grades, 91 Dec 12 finals, 246 backtest, standings.

## Dec 14 run (Run All Cards subagent, 8:24 to 9:20 AM Phoenix; folder /home/claude/season/ncaam/dec14)
- No regrade, no tier changes. Tiers from /tmp/hub/meta/ncaam.json (Dec 14 nightly: FG Underdog ML No Line Move Solid on; no fit today).
- Folder copied from dec13, dates shifted with one sed (12-14 to 12-15 first, then 13 to 14, then 12 to 13). B287: w/hub/sports/ncaam/games = copy of /tmp/hub games.
- Action Network did not load in Chrome 8:25 to 8:45 AM (agent proxy logged www/api.actionnetwork.com connect_rejected 403); run paused before picks and resumed 8:46 when AN loaded.
- Inputs: adapt_college.py on Odds API median of books, now_1523 vs open_1413; 16 on the ESPN slate, 11 lined (5 non D1 unlined); 1H lines on 11. Spread signs match moneylines.
- Season files: Dec 13 appended (mky.py + append.py, 28 games, 28 Odds API closes): games_M/box_M 1848 rows. Backtest Dec 13: 76 new docs (BT_SOURCE "backtest Dec 14", run from bt/ with ROOT=w).
- AN public betting: __NEXT_DATA__ scoreboardResponse.games, book 15 bet_info and book 30 open, written as an/splits_dec14.txt with a JS map (see run). AN lists McNeese @ Santa Clara, ESPN SCU @ MCN (mk_an swap). Sharp report: DOM rows, td[3..7], 2 buttons each, lit class css-1m5q1hm; Spread/Total/Moneyline via the second select (set value + change event).
- Experts: CBS 20 (staff), AN 6 named (initialExpertsResponse profiles; Action CBB Model excluded as a model), Covers 0 posted, VSiN not read. 1 FG Expert Consensus would be (SCU-MCN Over Lean, tier off).
- New: tools/fill_reasons.py (repo season/src/ncaam/fill_reasons.py) fills empty reasons.side/side_against/total/total_against on every game doc from splits (money vs tickets, fade the public 65%+), AN sharp report tags, Odds API open to now move, AN open to now move, model vs line, rest, home court; no pick markets get side_lean/total_lean. Expert consensus rows added after experts.py. All 11 game docs have signals.
- move_why filled on every game (ASU-ORST web searched: no news, market driven).
- Card: 12 docs (11 bets): OVER_ANY Lean 5, EFF_SPREAD Solid 3, UNDER_DROP_2 Lean 2, NCAAM_SP_CAL Lean 2 (STET +29.5 shared with EFF_SPREAD). 36 would be. Validator 0 NCAAM FAIL.
- Hub: 12 card picks (short), 11 game docs (trimmed copy: reasons, trends without game logs, lineups, experts, picks kept), runs doc. Ledger only (pending_hub): 36 would be, 26 experts, 53 Dec 13 expert grades, 28 Dec 13 finals, 76 backtest, standings.
## Dec 15 run (Run All Cards subagent; prep 7:20 AM, picks 6:26 to 6:40 PM Phoenix; folder /home/claude/season/ncaam/dec15)
- Chrome was not connected until 6:26 PM: only the 8 games not yet started got picks (SHSU@OMA 6:45, CLEM@SC, CP@COLO, GWEB@WAKE, MER@UNM, PAC@NMSU, WEB@BYU 7:00, APSU@SEA 8:00). 27 earlier lined games: no picks, drafted game docs ledger only (picks.none "Game started before the run posted picks").
- Lines: Odds API median, now_0126 (6:26 PM) vs open_1413. mark_started.py on every tip before 6:45 PM.
- AN public betting: __NEXT_DATA__ scoreboardResponse.games, book 15 bet_info, book 30 open, away/home by away_team_id (JS in run). AN abbreviations: NEOM=OMA, WEBB=GWEB, SCAR=SC, PEAY=APSU (mk_an matches by name). Sharp report: td[3..7] buttons, class css-1m5q1hm, second select value setter + change event works.
- Experts: AN ncaab/picks initialExpertsResponse: 1 named pending pick in the 8 games (DiSturco CLEM +5). CBS, Covers, VSiN not read.
- Card 8: SP_CAL Lean 3 (SHSU -7.5, PAC +3, APSU +14.5), EFF_SPREAD Solid 2 (WEB +34, MER +21.5), OVER_ANY Lean 2 (CP-COLO o157.5, APSU-SEA o146.5), UNDER_DROP_2 Lean 1 (GWEB-WAKE u146.5). 31 would be. Validator 0 FAIL.
- Hub: 8 card picks (short), 8 full game docs, runs doc. Ledger only: 31 would be, 27 drafted started game docs, 11 Dec 14 finals, 26 Dec 14 expert grades + 1 expert, 26 backtest, standings.
