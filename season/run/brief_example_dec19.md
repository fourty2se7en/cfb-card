# Run All Cards, Sat Dec 19 2026 (main chat started 9:50 AM Phoenix; NHL already run) — common brief for every sport subagent

You are running ONE sport's card for Trina's Season Cards. Load and follow the sport's own skill (Skill tool) plus the
`anthropic-skills:season-cards` skill. Where they conflict, season-cards wins. These limits win over both:

## Already done by the main chat (do NOT redo)
- Chrome connected (it dropped once 10:03 to 10:06 AM). Hub write check passed (23,447 of 25,000 docs at 9:50 AM; 23,532 after NHL). Repo at /home/claude/cfb-card
  (git pull before you start; do not push; return files instead).
- The Dec 19 nightly (Dec 18 games) is ALREADY applied to the hub and ledger (367 hub writes, 73 NCAAM would-be ledger only). Do not regrade, do not write meta docs.
  Switches: NBA Assists Under Strong ON, Points Under Solid ON, FG Model Total Calibrated Solid and Strong ON, FG Model Total With Line Move Strong OFF, FG Expert Consensus Lean ON.
  NHL FG Model Only Total Strong ON, FG Contrarian Total 2 Solid OFF. NCAAM FG Favorite ML Lead 3+ Solid OFF. FBS none. /tmp/hub (ledger unpack ~10:12 AM) has these.
- NHL is DONE (10 card, 37 would-be, hub written, ledger pushed). Do not run NHL.
- No per sport folders for Dec 12 to 18 exist in this container: copy the newest on disk (/home/claude/season/<sport>/dec11 or older) plus season/run/last/<sport>/ scripts, and append the missing days of season data from the repo (see season/src/nhl/HANDOFF.md Dec 19 for how NHL did it).
- Action Network splits already read at ~10:20 AM: /home/claude/season/dec19/an/ (nba_an_raw.txt, nba_sharp.txt, nfl_sharp_sat.txt). Read them again close to posting (they move), in your own tab.
- Games that already started get NO picks: write a no-pick game doc ("started before the run"). Check the ESPN start time against the time you post.
- Fresh lines WITH periods were requested at 9:56 AM (now_1656). Push no odds/run.txt yourself; ask the main chat. odds/read.py now keeps the event with the most rows when one game has two Odds API event ids (B330, DAL-WPG).
- Props: today's props come from the 12:28 PM late props task (props times moved to 7:35 AM and 12:28 PM; the 10:35 task did not run). Do not build props. B327: every prop player must be on the game doc lineup.
## Work folder
Only write under /home/claude/season/<sport>/dec19/ (B140: never write into another sport's folder or a shared publish path).
Your last run scripts are in /home/claude/cfb-card/season/run/last/<sport>/: copy them into dec19 and change the dates
rather than rebuilding anything. Sport code
lives in /home/claude/cfb-card/season/src/<sport>/ (entry points in season/src/README.md), props in season/props_build.py
(META_DIR=/tmp/hub/meta), grading season/grade.py, tiers season/rebuild_tiers.py.

## New this run (Trina Nov 24, A92): why lines moved
After you build today's game docs, run
`python3 /home/claude/cfb-card/season/news_build.py <dir holding sports/<sport>/games/2026-12-19_*.json> <sport> 2026-12-19 <out dir>`
and merge each output's `news` and `move_why` into the game doc. For every spread move of 2+ points or total move of 3+
with no news found, do a quick WebSearch on the matchup (injuries, suspensions, coaching changes, travel, lineup news) and
rewrite that move_why with what you find plus the source; if nothing turns up keep the market driven sentence. Never invent a
reason. Use what you find in the pick write ups (summary.for/against) too: the Why should say WHY the money/line moved, not
just that it moved.

## Chrome (Claude in Chrome is connected)
Every card run uses Chrome for Action Network splits, sharp report and experts (and NHL goalies from Daily Faceoff).
Open your OWN new tab (tabs_create_mcp), never reuse another tab; close it when done. If Chrome errors, retry once, then
report. Never type credentials. If you cannot get splits, stop before posting picks and say so.

## Hub writes
Season Cards hub: slug 229a9fac-ea94-417d-9c6d-ed2b62afa6d8 (mcp__claude-artifacts__db_write / db_get / db_query; load
with ToolSearch). Max 50 ops per call, wait 2 s between calls. Existing docs need ifVersion. Write: today's card pick docs,
would-be pick docs (shadow:true), game docs (sports/<sport>/games/2026-12-19_*), preview docs where your sport previews,
standings, experts, yesterday's backtest docs, runs log doc runs/2026-12-19_<sport>. Every hub write is also recorded for the
repo ledger: save each written doc as JSON under /home/claude/season/<sport>/dec19/ledger/<collection with / as __>/<id>.json
with the returned version in a sidecar list /home/claude/season/<sport>/dec19/ledger/ledger_versions.json
[{collection, doc_id, version}] (version null for ledger-only docs). Do NOT run season/ledger.py add yourself (other sports run
at the same time and share the ledger files) and do NOT git commit or push; the main chat adds everything and pushes once. If a batch is too big to write reliably
(e.g. hundreds of would-be docs), write card picks and game docs to the hub and add the rest to the ledger only with
pending_hub: true, and report the counts.

## Do NOT publish anything (A97, Trina Nov 30: sport artifacts retired)
Do NOT publish Season Cards and do NOT publish your sport's own artifact. Put changed sport code in your work folder under
src/ and list each file with its repo path (season/src/<sport>/...) in your report; the main chat commits it, plus your notes as
season/src/<sport>/HANDOFF.md. Save the rendered sport page to /home/claude/season/<sport>.html (Season Cards serves it).

## Return (final message, short)
- last night's record line from the nightly summary for your sport (given below) is already known; report only today's:
  card picks table (pick, price, rule, tier), would-be count, prop card picks count, tier switches you applied (should be none),
  hub docs written (counts by collection), ledger-only counts, data gaps, any permission refusal (do not work around it).

## Also from Nov 25 (fixes now in the repo; use them)
- Lineups: season/lineups_build.py (NHL UTA fix), season/src/nfl/lineups.py (DB to CB/S by ESPN depth chart), season/lineups_fbs.py
  (FBS 22 man lineups). Every game doc you write must pass season/src/hub/validate.py (run it on a private copy of /tmp/hub
  with your docs swapped in, and fix every FAIL for your sport before returning). The data check must not rise.
- ESPN depth charts (NFL) are in season/data/espn/nfl/2026-11-25/depth.json.gz.
- Reason text must name the real line source: "Odds API median of books" (the credit pause ended Dec 2).
- news_build.py matches league news on a team's first word; use /home/claude/season/ncaam/nov27/nb/news_build_local.py instead.

- (Only if you fall back to ESPN DraftKings lines for a game the Odds API lacks) The Nov 26 runs found ESPN DraftKings feed bugs: some now rows carry hash event ids (adapt_college keeps the opener as current; see /home/claude/season/ncaam/nov26 tools/board_fix.py) and opener spread signs flipped vs the moneyline. Check every line you use against the moneyline and the Action Network book 30 open.

## NFL weather (Dec 6 fix, B266)
The NFL model now reads repo weather itself (season/src/nfl/model.py, finds the repo and today's forecast first). Copy the CURRENT
model.py from the repo into your folder; run with TODAY=2026-12-19. Check the model log has no "no repo weather files" warning and that
an outdoor game with 10+ mph effective wind (max of sustained and 60% of gust) shows a nonzero weather adjustment. FBS model.py has the
same weather points on its total now (A110): use the repo copy.

## Timing today (Fri Dec 19)
- NCAAM 41 games: 5 already started (9:00 to 12:00 PM, no picks, no-pick docs). Next tip 2:30 PM: post games before 2:30 first, then the rest by 4:30 PM.
- NHL 8 games: CHI@OTT started 11:00 AM (no-pick doc). The rest from 5:00 PM: goalies from Daily Faceoff and RotoWire; return the NHL_GOALIES map.
- NBA 12 games, all 5:00 to 6:00 PM.
- FBS bowls: CONN@FAU (9 AM) and CIN vs ALA (12:30 PM, neutral) already started: no-pick docs. IU @ BYU 6:00 PM gets the full card.
- NFL: no games today. Week 15 Saturday and Sunday previews only (no card picks).
- Gap files and snapshots are built by the main chat; do not publish.
