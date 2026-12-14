# Run All Cards: main chat runbook (written Dec 12, 2026 from the Dec 6 to Dec 11 runs that worked)

Read this before the first step of any Run All Cards in a new chat. It is the exact order that worked, plus every
problem found along the way. Times are Phoenix (MST, UTC-7). Season Cards slug 229a9fac-ea94-417d-9c6d-ed2b62afa6d8.
TAG below = the run's folder tag, e.g. dec12. DATE = YYYY-MM-DD.

## 0. Gates (stop if either fails)
1. Chrome: `tabs_context_mcp` with createIfEmpty true. If it says not connected, call list_connected_browsers once. Still
   not connected: stop before any picks, say so in one line (project rule). Do not grade or build first.
2. Hub: db_write set runs/_writecheck_DATE {check:true}, then delete it with ifVersion 1. Note documents used vs 25,000.

## 1. Repo and last night
```
cd /home/claude && GIT_LFS_SKIP_SMUDGE=1 git clone --depth 50 https://github.com/fourty2se7en/cfb-card   # or git pull
cd cfb-card && git stash -q 2>/dev/null; git pull -q
python3 season/apply_updates.py prepare --out /tmp/apply_updates
```
- The summary it prints is last night's record (card picks, graded at the close) and tier switches.
- Unpinned writes: follow season/apply_updates.md (need, query versions, pin).
- Convert each /tmp/apply_updates/batch_XX.json into db_write ops (op update, path collection/doc_id, ifVersion, data;
  skip meta/<sport> writes, see step 5) and send them, 50 ops per call, 2 s apart. A general-purpose subagent
  (model sonnet) can send them; it writes results.json [{collection, doc_id, ok, version}].
- `python3 season/apply_updates.py done /tmp/apply_updates --results results.json`, touch season/ledger/updates/<day>.applied
  for each applied day, then `bash season/push_retry.sh`.
- If no updates file exists for a day that had games, run season/nightly_grade.py for it first (see apply_updates.md).

## 2. Fresh lines
Push odds/run.txt line 1: `now nba,nhl,ncaam,nfl,fbs periods <HH:MM:SS>` (only sports with games). Never push props_now
(props are read once per game by the loop, odds/props_once.txt). Wait for the "odds now" commit, git pull.
Odds API window is 30 hours: Sunday NFL lines are not there on Friday (preview uses ESPN DraftKings).
Automatic pause (A112): if odds/pause.txt says AUTO, game lines come from ESPN DraftKings; reason text says so.

## 3. Sport subagents (parallel, background)
- Copy season/run/brief_example_dec11.md to /home/claude/season/runTAG_common.md and update: date and start time,
  which nightlies were applied and the tier switches, the now read time, game counts and first tip per sport,
  which sports preview (NFL midweek, FBS weekdays), last run folder per sport.
- First run in a new container: the previous per sport folders are NOT on disk. Each subagent copies its sport's scripts
  from season/run/last/<sport>/ (the Dec 11 run folder, scripts only, no data) into /home/claude/season/<sport>/TAG/
  and changes dates. Data comes from the repo (odds/data, season/data/espn, ledger unpack /tmp/hub).
- `python3 season/ledger.py unpack /tmp/hub` before spawning (subagents read /tmp/hub/meta for tier status).
- One general-purpose subagent per sport, run_in_background true, prompt: "Run <SPORT> Card for DATE. Read
  /home/claude/season/runTAG_common.md first and follow it exactly. Load the <sport>-card skill and anthropic-skills:season-cards."
  Sport skills: nba-card, nhl-card, ncaam-card, nfl-card, cfb-card (FBS). No NCAAW (deleted Dec 4).
- Subagents never publish, never push, never run ledger.py add; they save hub writes as files plus ledger_versions.json.
- If a subagent reports a permission refusal, do not do that action for it; tell Trina.
- NHL goalies: the NHL subagent returns the confirmed starters map for lineups_build (NHL_GOALIES).

## 4. Merge ledgers
```
cd /home/claude/cfb-card && git pull -q
python3 season/run/ledadd.py TAG            # merges /home/claude/season/<sport>/TAG/ledger into season/ledger
python3 season/ledger.py count
```
Commit changed sport code the subagents list (season/src/<sport>/...) and their HANDOFF notes.

## 5. Tiers, meta counts, lineups, data check
```
rm -rf /tmp/hub && python3 season/ledger.py unpack /tmp/hub
TODAY=DATE python3 season/rebuild_tiers.py /tmp/hub /tmp/rt
```
- Merge the rebuilt rules and counts into ledger meta. Hub meta: write only a small merge {counts} per sport with ifVersion
  (meta rule docs are about 50 KB, too big for db_write by hand; the page reads tier status from the snapshot). Set ledger
  meta _v to the returned versions.
- `NHL_GOALIES='{"CHI":"Spencer Knight",...}' python3 season/lineups_build.py /tmp/hub /tmp/lu DATE`, write lineups to the
  game docs (hub and ledger).
- `python3 season/src/hub/validate.py /tmp/hub DATE` must show 0 FAIL (or no more than the last run). Stop before publishing
  if it rose.

## 6. Build the publish folder (/home/claude/season/pubTAG)
```
ALL=1 python3 season/schedule_docs.py /tmp/hub /tmp/sched DATE && python3 season/schedule_docs.py --bundle /tmp/sched <dir>
python3 season/src/hub/make_snap.py /tmp/hub <dir>/snap "<Mon D>, <h:mm AM/PM> Phoenix"
python3 season/gap_build.py <dir> DATE          # gap/<sport>.json: ledger docs not yet in the hub (fixes "records did not load")
python3 season/team_log.py <dir> <sport>        # each sport: tlog/<sport>.json (NFL pass and rush yards allowed)
python3 season/qb_tab.py /tmp/hub <next NFL game date> <dir>   # qb/nfl.json for the QBs tab
cp /home/claude/season/<sport>.html <dir>/sports/
python3 season/tstats_build.py . <dir>           # tstats/<sport>.json: season stats with ranks (B311)
python3 season/injury_build.py . <dir> /tmp/hub  # inj/<sport>.json: Injuries row (status, games missed, season averages) (A118)
python3 season/rain_history.py . <dir>           # rain/nfl.json, rain/fbs.json: rain game history (A118)
```
- Game summary (A118, Dec 14): table plus Full analysis is on (GSX true in index_live.html). Publish inj, rain and tstats files every run.

## 7. Publish Season Cards (publish_files, patch mode)
- First list_files and note index.html sha256 (B275). Two calls: snap/ncaam.json alone (about 27 MB), then everything else.
- Never list index.html unless the page itself changed. The clean page is season/page/index_live.html; if the live
  index.html sha differs from it or has a doubled wrapper, republish index_live.html.
- A 409 conflict means base_version is stale: retry with the live version named in the error.
- Page code edits: custom CSS lives in style blocks id="sc-qb" and id="sc-pop" (the platform rewrites the first style block);
  after any page change copy it to season/page/index_live.html and push (the props tasks restore from it).

## 8. Close out
- Push season/ledger and code (bash season/push_retry.sh; if pull says commit or stash, `git stash -q` first).
- Live check in Chrome: open https://claude.ai/artifact/5GqYCVJXkXE6nxnwVa1p8P, reload (cmd+r: a hash change does not
  reload), confirm today's date, game counts and no "Data check: some records did not load" line.
- Write project doc claude/run-DATE.md (records, picks, switches, B items, A items), update the open items.
- Reply: each sport's picks, last night's record, rule changes, Needs Trina table, Season Cards link, changed docs,
  Project update line.

## Problems seen and their fixes (do not repeat)
- Doubled page wrapper from the props tasks (Dec 6, Dec 8): page guard A111 in both tasks; check the index sha each run.
- "Records did not load" on phones (big snapshots): gap files (step 6). Rebuild them every publish.
- Missing unlined games: schedule_docs lists today's games without a line; page mergeSched keeps today's rows.
- NFL weather skipped (Dec 6) and WSH team code (Dec 11): fixed in season/src/nfl/model.py; check the model log.
- Odds API window: Sunday NFL lines come from DraftKings until the 30 hour window opens.
- Subagent wrote into the shared publish path (Nov 17): subagents write only under /home/claude/season/<sport>/TAG/.
- Stale Chrome tab date: reload, do not trust a hash change.
- Hub database is near its 25,000 document cap (20,776 on Dec 12, B137): report the count each run.
