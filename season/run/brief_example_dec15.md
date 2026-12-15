# Run All Cards, Tue Dec 15 2026 (picks part started 7:20 AM Phoenix) — common brief for every sport subagent

You are running ONE sport's card for Trina's Season Cards. Load and follow the sport's own skill (Skill tool) plus the
`anthropic-skills:season-cards` skill. Where they conflict, season-cards wins. These limits win over both:

## Already done by the main chat (do NOT redo)
- Hub write check passed at 7:21 AM (21,931 of 25,000 docs). Repo at /home/claude/cfb-card (git pull before you start; do not push;
  return files instead).
- Yesterday's run of your sport is on disk in /home/claude/season/<sport>/dec14/ (FBS: dec13, no FBS run Dec 14): copy what you need
  into /home/claude/season/<sport>/dec15/ and change dates (dec14 to dec15, 2026-12-14 to 2026-12-15).
  Data: repo (odds/data, season/data/espn, season/data/nhl) and the ledger unpack at /tmp/hub (fresh 7:25 AM, includes last night's grades).
- The Dec 15 nightly (Dec 14 games) is APPLIED to the hub (207 writes) and the ledger. Do not regrade and do not write meta docs.
  Build today's picks on the tier statuses in /tmp/hub/meta/<sport>.json. Switches from the nightly:
  NBA Points Under Strong ON (29-24 +1.26u), NBA FG Model Only Spread Lean ON (24-22 +0.11u); NHL FG Expert Consensus Lean ON (14-7 +7.69u).
- Lines: The Odds API median of all books. Fresh lines WITH periods were requested at 7:25 AM: git pull until
  odds/data/<sport>/2026-12-15/now_periods_*.csv.gz exists (about 2 minutes), use the newest; the day's open_ file is the opener.
  Props: the props tasks build props; do not build props. Do not push odds/run.txt.
- ESPN slates, injuries and news: season/data/espn/<sport>/2026-12-15/. FBS weather: season/data/espn/fbs/2026-12-15/weather.json.gz.
- Every hub write result gives a version: record it in ledger_versions.json (B295).
- Hub game docs: if a game doc is too big to send, send a trimmed copy but ALWAYS keep reasons, trends, lineups, experts, injuries,
  move_why and picks (with would_be lists and analysis text) on it.
- Write-ups: never show raw rule keys; always the rule label from meta. The page now builds an NFL style Full analysis for every
  sport from picks.<market>.analysis, move_why, trends.games (pf, pa, opp, ats, ou), lineups, injuries, splits and experts: fill
  every one of those fields, and write picks.side.analysis and picks.total.analysis as full paragraphs (key players and who is out,
  model vs line, recent form, why the line moved, splits and sharp report), the way the NFL run writes them.

## Work folder
Only write under /home/claude/season/<sport>/dec15/ (B140: never write into another sport's folder or a shared publish path).
Your last run scripts are in /home/claude/cfb-card/season/run/last/<sport>/: copy them into dec15 and change the dates
rather than rebuilding anything. Sport code
lives in /home/claude/cfb-card/season/src/<sport>/ (entry points in season/src/README.md), props in season/props_build.py
(META_DIR=/tmp/hub/meta), grading season/grade.py, tiers season/rebuild_tiers.py.

## New this run (Trina Nov 24, A92): why lines moved
After you build today's game docs, run
`python3 /home/claude/cfb-card/season/news_build.py <dir holding sports/<sport>/games/2026-12-15_*.json> <sport> 2026-12-15 <out dir>`
and merge each output's `news` and `move_why` into the game doc. For every spread move of 2+ points or total move of 3+
with no news found, do a quick WebSearch on the matchup (injuries, suspensions, coaching changes, travel, lineup news) and
rewrite that move_why with what you find plus the source; if nothing turns up keep the market driven sentence. Never invent a
reason. Use what you find in the pick write ups (summary.for/against) too: the Why should say WHY the money/line moved, not
just that it moved.

## Chrome: NOT CONNECTED at 7:21 AM (read this first)
Every card run uses Chrome for Action Network splits, sharp report and experts (and NHL goalies from Daily Faceoff). Right now
Chrome is not connected. Do ALL the work that needs no browser now: copy scripts, build the board from the fresh lines, model,
trends, lineups, injuries, news and move_why, game doc drafts, and everything up to reading splits. Then STOP before any pick and
before any hub write. Write /home/claude/season/<sport>/dec15/RESUME_dec15.md (exact next steps) and return a short message:
"READY, waiting for Chrome", with what is prepared. The main chat will message you when Chrome is back; then call
mcp__claude-in-chrome__tabs_context_mcp, open your OWN new tab (tabs_create_mcp), read splits, finish, write the hub and return
the normal report. Never post picks with missing or neutral splits. Never type credentials.

## Hub writes
Season Cards hub: slug 229a9fac-ea94-417d-9c6d-ed2b62afa6d8 (mcp__claude-artifacts__db_write / db_get / db_query; load
with ToolSearch). Max 50 ops per call, wait 2 s between calls. Existing docs need ifVersion. Write: today's card pick docs,
would-be pick docs (shadow:true), game docs (sports/<sport>/games/2026-12-15_*), preview docs where your sport previews,
standings, experts, yesterday's backtest docs, runs log doc runs/2026-12-15_<sport>. Every hub write is also recorded for the
repo ledger: save each written doc as JSON under /home/claude/season/<sport>/dec15/ledger/<collection with / as __>/<id>.json
with the returned version in a sidecar list /home/claude/season/<sport>/dec15/ledger/ledger_versions.json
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
model.py from the repo into your folder; run with TODAY=2026-12-15. Check the model log has no "no repo weather files" warning and that
an outdoor game with 10+ mph effective wind (max of sustained and 60% of gust) shows a nonzero weather adjustment. FBS model.py has the
same weather points on its total now (A110): use the repo copy.

## Timing today (Tue Dec 15)
- NCAAM about 45 games, first tips 9:00 AM Phoenix: post the earliest games FIRST once Chrome is back, skip any game already started.
- NHL 11 games, first puck 5:00 PM: goalies from Daily Faceoff and RotoWire in Chrome; return the NHL_GOALIES JSON map with statuses.
- NBA 2 games (SA @ CLE 6:00 PM, DEN @ POR 9:00 PM).
- FBS: 2 bowls, KENN vs TLSA 3:30 PM and BUFF vs UNT 7:00 PM, neutral sites, GAME DAY card picks with weather. Check B318: the
  Dec 13 preview doc had the model at North Texas -2.1 against a market near -12; find why (inputs, sign, home and away flip vs ESPN's
  Buffalo at North Texas) and fix it before picks. Match ESPN's home and away for neutral games (B315).
- NFL: no game today. No NFL run.
- Props: the props tasks handle props; do not build props.
- Gap files and snapshots are built by the main chat; do not publish.
