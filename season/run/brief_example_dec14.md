# Run All Cards, Mon Dec 14 2026 (started 8:22 AM Phoenix) — common brief for every sport subagent

You are running ONE sport's card for Trina's Season Cards. Load and follow the sport's own skill (Skill tool) plus the
`anthropic-skills:season-cards` skill. Where they conflict, season-cards wins. These limits win over both:

## Already done by the main chat (do NOT redo)
- Hub write check passed (21,631 of 25,000 docs). Chrome (Claude in Chrome) is connected: checked at 8:23 AM. Repo at
  /home/claude/cfb-card (git pull before you start; do not push; return files instead).
- Yesterday's run of your sport is on disk in /home/claude/season/<sport>/dec13/ (scripts, season files, notes): copy what
  you need into /home/claude/season/<sport>/dec14/ and change dates (dec13 to dec14, 2026-12-13 to 2026-12-14).
  Data: repo (odds/data, season/data/espn) and the ledger unpack at /tmp/hub (fresh 8:30 AM, includes last night's grades and tiers).
- The Dec 14 nightly (Dec 13 games) is being applied to the hub now; it is in the repo ledger. Do not regrade and do not write
  meta docs. Build today's picks on the tier statuses in /tmp/hub/meta/<sport>.json. Switches from the nightly:
  NHL FG Sharp Puck Line Only Lean OFF (61-44 -0.32u), FG Backup Goalie Moneyline Lean OFF (28-33 -0.63u);
  NFL FG Spread Lead 3+ Strong ON (24-20 +2.11u), FG Underdog ML Lead 2+ Strong ON (8-5 +6.58u), FG Expert Consensus Strong ON (8-5 +2.33u);
  NCAAM FG Underdog ML No Line Move Solid ON (9-11 +2.33u).
- Lines: The Odds API median of all books (no pause; about 9,490 credits). Fresh lines WITH periods: odds/data/<sport>/2026-12-14/now_periods_1523.csv.gz
  (15:23 UTC); the day's open_ file is the opener. Props: the props tasks build props; do not build props. Do not push odds/run.txt.
- ESPN slates, injuries and news: season/data/espn/<sport>/2026-12-14/. NFL weather: season/data/espn/nfl/2026-12-14/weather.json.gz.
- Every hub write result gives a version: record it in ledger_versions.json (B295).
- Hub game docs: if a game doc is too big to send, send a trimmed copy but ALWAYS keep reasons, trends, lineups, experts and
  picks (with would_be lists) on it; the page now also fills missing fields from the snapshot, but the hub copy should stand alone.
- Write-ups: never show raw rule keys (EXPERT_CONSENSUS, spread, fav_ml); always the rule label from meta.

## Work folder
Only write under /home/claude/season/<sport>/dec14/ (B140: never write into another sport's folder or a shared publish path).
Your last run scripts are in /home/claude/cfb-card/season/run/last/<sport>/: copy them into dec14 and change the dates
rather than rebuilding anything. Sport code
lives in /home/claude/cfb-card/season/src/<sport>/ (entry points in season/src/README.md), props in season/props_build.py
(META_DIR=/tmp/hub/meta), grading season/grade.py, tiers season/rebuild_tiers.py.

## New this run (Trina Nov 24, A92): why lines moved
After you build today's game docs, run
`python3 /home/claude/cfb-card/season/news_build.py <dir holding sports/<sport>/games/2026-12-14_*.json> <sport> 2026-12-14 <out dir>`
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
would-be pick docs (shadow:true), game docs (sports/<sport>/games/2026-12-14_*), preview docs where your sport previews,
standings, experts, yesterday's backtest docs, runs log doc runs/2026-12-14_<sport>. Every hub write is also recorded for the
repo ledger: save each written doc as JSON under /home/claude/season/<sport>/dec14/ledger/<collection with / as __>/<id>.json
with the returned version in a sidecar list /home/claude/season/<sport>/dec14/ledger/ledger_versions.json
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
model.py from the repo into your folder; run with TODAY=2026-12-14. Check the model log has no "no repo weather files" warning and that
an outdoor game with 10+ mph effective wind (max of sustained and 60% of gust) shows a nonzero weather adjustment. FBS model.py has the
same weather points on its total now (A110): use the repo copy.

## Timing today (Mon Dec 14, started 8:22 AM Phoenix)
- NCAAM 16 games, first tips 9:00 AM Phoenix: post the 9 AM games FIRST (within minutes), skip any game already started.
- NHL 5 games, first puck 12:00 PM: goalies from Daily Faceoff and RotoWire in Chrome; return the NHL_GOALIES JSON map with statuses.
- NBA 11 games, first tip 5:00 PM.
- NFL: Monday Night Football PIT @ JAX 6:15 PM, GAME DAY: post card picks (reread Action Network in Chrome, QBs, weather, injuries).
- FBS: no games today (bowls start Tue); the 10:35 props task refreshes previews. No FBS run.
- Props: the props tasks handle props; do not build props.
- Gap files and snapshots are built by the main chat; do not publish.
