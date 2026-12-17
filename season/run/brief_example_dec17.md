# Run All Cards, Thu Dec 17 2026 (started 10:07 AM Phoenix) — common brief for every sport subagent

You are running ONE sport's card for Trina's Season Cards. Load and follow the sport's own skill (Skill tool) plus the
`anthropic-skills:season-cards` skill. Where they conflict, season-cards wins. These limits win over both:

## Already done by the main chat (do NOT redo)
- Chrome connected 10:07 AM (tabs_context_mcp works). Hub write check passed (22,539 of 25,000 docs). Repo at /home/claude/cfb-card
  (git pull before you start; do not push; return files instead).
- Your last run is on disk in /home/claude/season/<sport>/dec16/ (NFL: /home/claude/season/nfl/dec14/, the MNF run, plus
  season/run/last/nfl/). Copy what you need into /home/claude/season/<sport>/dec17/ and change dates. Data: repo (odds/data,
  season/data/espn, season/data/nhl) and the ledger unpack at /tmp/hub.
- The Dec 17 nightly (Dec 16 games) is being applied to the hub by the main chat now (314 writes, 166 would-be ledger only).
  Do not regrade and do not write meta docs. Switches from the nightly (apply them to today's tier statuses):
  NHL FG Contrarian Total 2 Solid OFF (22-21 -0.45u); NCAAM FG Favorite ML Lead 3+ Solid ON (15-10 +0.12u),
  FG Spread Move 0.5 to 1 Lean ON (20-18 +0.25u), FG Total Drop 2+ Outside 4.5 to 6.5 Under Lean ON (90-79 +2.68u).
- Lines: The Odds API median of all books. Fresh lines WITH periods were requested at 10:08 AM for nba,nhl,ncaam,nfl: git pull until
  odds/data/<sport>/2026-12-17/now_periods_*.csv.gz exists; use the newest BY SNAP TIME (file names are UTC and wrap at midnight);
  the day's open_ file is the opener. Props: the props tasks build props; do not build props. Do not push odds/run.txt.
- ESPN slates, injuries and news: season/data/espn/<sport>/2026-12-17/. NFL weather: season/data/espn/nfl/2026-12-17/weather.json.gz.
- Every hub write result gives a version: record it in ledger_versions.json (B295). db_write_files writes docs from files (up to 50 a call).
- Hub game docs: ALWAYS keep reasons, trends, lineups, experts, injuries, move_why and picks (with would_be lists and analysis text).
- Every player you or the props task list on a prop must be on the game doc lineup (B327): add missing prop players to the lineup.
- Write-ups: never raw rule keys; always the rule label from meta. Write picks.side.analysis and picks.total.analysis as full paragraphs.
- Splits rule (B324): never keep a card pick in a market whose Action Network splits are not posted (0/0). Hold it in /home/claude/season/<sport>/dec17/held/
  and list the game in your report; the main chat schedules a re-read. Action Network public betting API now puts odds under g.markets (B323).
- NBA: read Action Network splits HOME team first; keep the orientation guard (setup16.py).

## Work folder
Only write under /home/claude/season/<sport>/dec17/ (B140: never write into another sport's folder or a shared publish path).
Your last run scripts are in /home/claude/cfb-card/season/run/last/<sport>/: copy them into dec17 and change the dates
rather than rebuilding anything. Sport code
lives in /home/claude/cfb-card/season/src/<sport>/ (entry points in season/src/README.md), props in season/props_build.py
(META_DIR=/tmp/hub/meta), grading season/grade.py, tiers season/rebuild_tiers.py.

## New this run (Trina Nov 24, A92): why lines moved
After you build today's game docs, run
`python3 /home/claude/cfb-card/season/news_build.py <dir holding sports/<sport>/games/2026-12-17_*.json> <sport> 2026-12-17 <out dir>`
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
would-be pick docs (shadow:true), game docs (sports/<sport>/games/2026-12-17_*), preview docs where your sport previews,
standings, experts, yesterday's backtest docs, runs log doc runs/2026-12-17_<sport>. Every hub write is also recorded for the
repo ledger: save each written doc as JSON under /home/claude/season/<sport>/dec17/ledger/<collection with / as __>/<id>.json
with the returned version in a sidecar list /home/claude/season/<sport>/dec17/ledger/ledger_versions.json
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
model.py from the repo into your folder; run with TODAY=2026-12-17. Check the model log has no "no repo weather files" warning and that
an outdoor game with 10+ mph effective wind (max of sustained and 60% of gust) shows a nonzero weather adjustment. FBS model.py has the
same weather points on its total now (A110): use the repo copy.

## Timing today (Thu Dec 17)
- NCAAM 18 games: JUDU@IUIN 12:00 PM (no line likely), the rest from 4:00 PM. Post all by 3:30 PM.
- NHL 8 games, first puck 5:00 PM: goalies from Daily Faceoff and RotoWire; return the NHL_GOALIES map.
- NBA 3 games (DAL@PHI 5:00, POR@IND 5:00, ATL@DEN 7:00).
- NFL: Thursday Night Football SF @ LAC 6:15 PM, game day card with weather, QBs, inactives check, props handled by the props task.
- FBS: no game today.
- Gap files and snapshots are built by the main chat; do not publish.
