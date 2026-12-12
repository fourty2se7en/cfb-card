# Run All Cards, Sat Dec 12 2026 (started 7:38 AM Phoenix) — common brief for every sport subagent

You are running ONE sport's card for Trina's Season Cards. Load and follow the sport's own skill (Skill tool) plus the
`anthropic-skills:season-cards` skill. Where they conflict, season-cards wins. These limits win over both:

## Already done by the main chat (do NOT redo)
- Hub write check passed (20,776 of 25,000 docs). Chrome (Claude in Chrome) is connected: checked at 7:40 AM. Repo at
  /home/claude/cfb-card (git pull before you start; do not push; return files instead).
- NEW CONTAINER: no earlier run folders exist on disk. Copy your sport's last run scripts from
  /home/claude/cfb-card/season/run/last/<sport>/ (the Dec 11 run folder, scripts only, no data) into your work folder and
  change every date and path (dec11 to dec12, 2026-12-11 to 2026-12-12). Data comes from the repo (odds/data,
  season/data/espn) and the ledger unpack at /tmp/hub (fresh at 7:50 AM, includes last night's grades). Read your sport's
  season/src/<sport>/HANDOFF.md first.
- The Dec 12 nightly (Dec 11 games) is applied to the hub and ledger. Do not regrade and do not write meta docs (the main
  chat writes meta.counts). Build today's picks on the tier statuses in /tmp/hub/meta/<sport>.json.
  Tier switches from the nightly: NHL FG Team Total, Model Edge Lean OFF (45-37 -1.82u); NCAAM FG Efficiency Spread 3+ Solid OFF (100-92 -0.96u).
- Lines: The Odds API, median of all books (no pause; 12,013 credits). Fresh lines WITH periods landed at 14:41 UTC (now_1441) for
  nba,nhl,ncaam,nfl,fbs: git pull; use odds/data/<sport>/2026-12-12/now_14xx.csv.gz (or the newest now_ file) once it lands;
  the day's open_ file is the opener. Rules that need period lines or team totals can fire: check they do and report it.
  Props: read once per game (odds/props_once.txt) by the 10:05 AM read and the props tasks; do not build props.
  Do not push odds/run.txt requests yourself.
- ESPN slates, injuries and news for today are in season/data/espn/<sport>/2026-12-12/. Football weather:
  season/data/espn/<nfl|fbs>/<date>/weather.json.gz.

## Work folder
Only write under /home/claude/season/<sport>/dec12/ (B140: never write into another sport's folder or a shared publish path).
Your last run scripts are in /home/claude/cfb-card/season/run/last/<sport>/: copy them into dec12 and change the dates
rather than rebuilding anything. Sport code
lives in /home/claude/cfb-card/season/src/<sport>/ (entry points in season/src/README.md), props in season/props_build.py
(META_DIR=/tmp/hub/meta), grading season/grade.py, tiers season/rebuild_tiers.py.

## New this run (Trina Nov 24, A92): why lines moved
After you build today's game docs, run
`python3 /home/claude/cfb-card/season/news_build.py <dir holding sports/<sport>/games/2026-12-12_*.json> <sport> 2026-12-12 <out dir>`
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
would-be pick docs (shadow:true), game docs (sports/<sport>/games/2026-12-12_*), preview docs where your sport previews,
standings, experts, yesterday's backtest docs, runs log doc runs/2026-12-12_<sport>. Every hub write is also recorded for the
repo ledger: save each written doc as JSON under /home/claude/season/<sport>/dec12/ledger/<collection with / as __>/<id>.json
with the returned version in a sidecar list /home/claude/season/<sport>/dec12/ledger/ledger_versions.json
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
model.py from the repo into your folder; run with TODAY=2026-12-12. Check the model log has no "no repo weather files" warning and that
an outdoor game with 10+ mph effective wind (max of sustained and 60% of gust) shows a nonzero weather adjustment. FBS model.py has the
same weather points on its total now (A110): use the repo copy.

## Timing today (Sat Dec 12, started 7:38 AM Phoenix)
- NCAAM 102 games, first tips 10 AM Phoenix: skip every game that has started when you post; post the early games first
  (write card picks for games before noon to the hub as soon as they are ready, then the rest).
- NHL 13 games, first puck 11 AM Phoenix: goalies from Daily Faceoff and RotoWire in Chrome; return the confirmed starters map
  (NHL_GOALIES JSON) for lineups_build. Early games first.
- NBA 8 games, first tip 3 PM Phoenix.
- FBS: Navy @ Army TODAY 1 PM Phoenix (game day): post the card picks (Navy -2.5 FG Strong Spread Lead 6+ Strong was waiting
  Dec 11; re-check on today's lines, splits and weather).
- NFL: no games today. Week 15 Sunday Dec 13 (13 games) and Monday: preview refresh. Sunday lines are now inside the Odds API
  30 hour window, so use the Odds API now read, not DraftKings, where it has the game (B273). Weather in the model for every outdoor game.
- Props: the 10:05 AM props read and props tasks handle props; do not build props.
- Gap files and snapshots are built by the main chat; do not publish.
