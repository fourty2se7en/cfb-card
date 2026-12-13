"""Dec 13 bowl preview: news, move_why (web search), QB fix for Tulsa, and pick write-up additions."""
import json, glob
from pathlib import Path
W = Path('/home/claude/season/fbs/dec13'); OUT = W / 'out'
SBD = ('SportsBettingDime 2026 bowl opt out tracker', 'https://www.sportsbettingdime.com/news/college-football/2026-bowl-opt-out-tracker-players-injuries/')
N = {
'2026-12-15_KennesawState-Tulsa': dict(
  news=[dict(kind='injury', team='Tulsa', text="Starting QB Baylor Hayes will not play in the Salute to Veterans Bowl (coach Tre Lamb); Dexter Williams II starts.", source=SBD[0], url=SBD[1])],
  move_why=dict(spread="Tulsa opened -7.5 and is -6.5 now. Tulsa will be without starting QB Baylor Hayes (Tre Lamb said Dexter Williams II starts, per the SportsBettingDime bowl tracker), and sharp action is on Kennesaw State (Action Network).",
                total="Total opened 54.5 and is 53.5 now, in line with Tulsa losing its starting QB; sharp action is on the Under (Action Network) while 65% of the money is on the Over.")),
'2026-12-15_NorthTexas-Buffalo': dict(
  news=[dict(kind='injury', team='North Texas', text="QB Tayven Jackson (collarbone, Nov 14) was reported out for the season; coach Neal Brown has not ruled out a bowl return and Jackson has resumed throwing, not confirmed. James Tyre started the conference title game.", source='PredictEm (Dec 11)', url='https://www.predictem.com/college-football/buffalo-vs-north-texas-picks-odds-frisco-football-classic/')],
  move_why=dict(spread="North Texas opened -8.5 and is -12 now. No injury or coaching news explains it (web search: PredictEm Dec 11 lists no opt outs); the money drove it: 64% of the spread money on North Texas on 47% of tickets, with big money and top experts on North Texas (Action Network). A possible return of QB Tayven Jackson is unconfirmed.",
                total="Total opened 54.5 and is 57.5 now. No news found; sharp action and top experts are on the Over (Action Network).")),
'2026-12-16_SouthAlabama-FresnoState': dict(news=[],
  move_why=dict(spread="Fresno State opened -6.5 and is -4 now. No opt out or injury news found (web search); 69% of the spread money is on South Alabama on 44% of tickets, with big money on South Alabama (Action Network). Market driven.",
                total="Total opened 54.5 and is 55.5 now: a small market move, 60% of the money on the Over.")),
'2026-12-18_UConn-FloridaAtlantic': dict(
  news=[dict(kind='news', team='Florida Atlantic', text="Head coach Zach Kittley left for UTSA; Brett Dewhurst is the interim head coach for the Boca Raton Bowl.", source=SBD[0], url=SBD[1])],
  move_why=dict(spread="UConn opened -6.5 and is -3 now, toward Florida Atlantic even though FAU lost head coach Zach Kittley to UTSA (Brett Dewhurst interim, per the SportsBettingDime bowl tracker). The game is in FAU's home stadium and sharp action is on FAU (Action Network); no UConn injury news found.",
                total="Total opened 65.5 and is 65.5 now; sharp action on the Under (Action Network).")),
'2026-12-18_Cincinnati-Alabama': dict(
  news=[dict(kind='news', team='Alabama', text="Offensive coordinator Ryan Grubb has left (Kalen DeBoer, Dec 7). TE Josh Ford is out for the season.", source=SBD[0], url=SBD[1]),
        dict(kind='news', team='Cincinnati', text="Nic Cardwell is interim head coach for the Gasparilla Bowl; new head coach Jay Hill will observe. WR Malachi Henry is out (season ending injury).", source=SBD[0], url=SBD[1])],
  move_why=dict(spread="Alabama opened -16.5 and is -13.5 now. Alabama lost offensive coordinator Ryan Grubb (DeBoer, Dec 7) and TE Josh Ford is out, per the SportsBettingDime bowl tracker; PRO systems point to Cincinnati (Action Network).",
                total="Total opened 55.5 and is 54.5 now, a small move after Alabama's coordinator change; 80% of the total money is on the Over.")),
'2026-12-18_Indiana-BYU': dict(
  news=[dict(kind='news', team='BYU', text="BYU was briefly favored when the game posted, then Indiana moved to a 2.5 point favorite; Indiana drew about twice the spread bets but the largest early bet was on BYU (Hard Rock Bet).", source='ABC7 Chicago (Dec 6, updated Dec 9)', url='https://abc7chicago.com/post/byu-opens-first-cfp-home-underdog-sportsbooks/20125779/')],
  move_why=dict(spread="Indiana opened -2.5 and BYU is -2 now, a 4.5 point swing to the home team. No injury news found for either team (web search). It is money against the public: 69% of spread tickets and 76% of the money are on Indiana, yet sharp action and PRO systems are on BYU (Action Network), and the largest early bet was on BYU (ABC7, Dec 6).",
                total="Total opened 42.5 and is 43.5 now; sharp action and money vs tickets are on the Under (Action Network).")),
'2026-12-19_Iowa-Tennessee': dict(
  news=[dict(kind='injury', team='Tennessee', text="QB Faizon Brandon is out for the playoff (knee surgery after the Vanderbilt game). George MacIntyre, who started six of the last seven games, stays the starter; Ryan Staub is the backup.", source='Chattanooga Times Free Press (Nov 30)', url='https://www.timesfreepress.com/news/2026/nov/30/brandon-out-for-tennessees-upcoming-playoff-run-with-knee-injury/'),
        dict(kind='injury', team='Iowa', text="RB Kamari Moulton is out for the season; DB Tyler Brown's status is uncertain (Ferentz, Dec 2).", source=SBD[0], url=SBD[1])],
  move_why=dict(spread="Tennessee opened -6.5 and is -4 now. Tennessee's Faizon Brandon is out, but George MacIntyre had already started six of the last seven games (Times Free Press, Nov 30), so no new QB news explains it; sharp action is on Iowa (Action Network), while big money is on Tennessee.",
                total="Total opened 38.5 and is 37 now; sharp action on the Under (Action Network).")),
'2026-12-19_BoiseState-Texas': dict(
  news=[dict(kind='injury', team='Texas', text="Out: LT Trevor Goosby (knee; Melvin Siani moved to left tackle), RB Hollywood Smothers (knee), TE Nick Townsend (season), S Kobe Black (knee); DT Hero Kanu listed out for the season.", source=SBD[0], url=SBD[1])],
  move_why=dict(spread="Texas opened -21.5 and is -20.5 now: a small move. No Boise State news found; Texas is without LT Trevor Goosby, RB Hollywood Smothers and TE Nick Townsend (SportsBettingDime bowl tracker).",
                total="Total opened 50.5 and is 51.5 now; sharp action and 75% of the money are on the Over (Action Network).")),
'2026-12-19_TexasTech-Miami': dict(news=[],
  move_why=dict(spread="Miami opened -6.5 and is -7 now: a half point, market driven; 71% of the spread money is on Texas Tech.",
                total="Total opened 63.5 and is 64.5 now; sharp action on the Over (Action Network).")),
}
ADD = {  # pick write-up additions: (doc id suffix, field, sentence)
 '2026-12-15_KennesawState-Tulsa_side': ('for', "Tulsa will be without starting QB Baylor Hayes (Dexter Williams II starts, per coach Tre Lamb), which helps explain the move from Tulsa -7.5 to -6.5."),
 '2026-12-15_KennesawState-Tulsa_total': ('against', "Tulsa loses starting QB Baylor Hayes (Dexter Williams II starts), and sharp action is on the Under."),
 '2026-12-18_UConn-FloridaAtlantic_side': ('for', "The line moved from UConn -6.5 to -3 toward Florida Atlantic with sharp action on FAU (Action Network), and the game is in FAU's home stadium."),
 '2026-12-18_UConn-FloridaAtlantic_ml': ('for', "The line moved from UConn -6.5 to -3 toward Florida Atlantic with sharp action on FAU (Action Network), and the game is in FAU's home stadium."),
 '2026-12-18_Cincinnati-Alabama_total': ('against', "Alabama's offensive coordinator Ryan Grubb has left and TE Josh Ford is out; Cincinnati plays under an interim coach and without WR Malachi Henry."),
 '2026-12-18_Indiana-BYU_ml': ('for', "The line flipped from Indiana -2.5 to BYU -2 while 69% of spread tickets sit on Indiana: sharp action and PRO systems are on BYU, and the largest early bet was on BYU (ABC7, Dec 6)."),
 '2026-12-19_BoiseState-Texas_total': ('against', "Texas is without RB Hollywood Smothers, LT Trevor Goosby and TE Nick Townsend, which can slow its offense."),
}
ADD_AG = {'2026-12-18_UConn-FloridaAtlantic_side': "Florida Atlantic lost head coach Zach Kittley to UTSA; Brett Dewhurst is the interim coach.",
          '2026-12-18_UConn-FloridaAtlantic_ml': "Florida Atlantic lost head coach Zach Kittley to UTSA; Brett Dewhurst is the interim coach."}
TULSA = dict(name='Dexter Williams II', depth='QB2', status='Expected', note="Tulsa's season starter Baylor Hayes (315 of 380 pass attempts) will not play in the bowl; coach Tre Lamb said Dexter Williams II starts. Williams has not led a Tulsa game in the repo box scores this season.", source=SBD[0], season_qb1='Baylor Hayes')
for f in glob.glob(str(OUT / 'games' / '*.json')):
    gid = Path(f).stem; d = json.load(open(f)); n = N[gid]
    d['news'] = n['news']; d['move_why'] = n['move_why']
    if gid == '2026-12-15_KennesawState-Tulsa':
        d['qbs']['home'] = TULSA; d['backup_qb'] = [f"Tulsa: Dexter Williams II (QB2). {TULSA['note']}"]
        d['injuries'] = [dict(team='Tulsa', player='Baylor Hayes', pos='QB', status='OUT', note='Will not play in the bowl (Tre Lamb); Dexter Williams II starts.', source=SBD[0])]
    if gid == '2026-12-19_Iowa-Tennessee':
        d['injuries'] = [dict(team='Tennessee', player='Faizon Brandon', pos='QB', status='OUT', note='Season ending knee surgery; George MacIntyre starts.', source='Chattanooga Times Free Press'), dict(team='Iowa', player='Kamari Moulton', pos='RB', status='OUT', note='Out for the season.', source=SBD[0])]
    if gid == '2026-12-19_BoiseState-Texas':
        d['injuries'] = [dict(team='Texas', player=p, pos=pos, status='OUT', note=nt, source=SBD[0]) for p, pos, nt in (('Trevor Goosby', 'OT', 'Knee'), ('Hollywood Smothers', 'RB', 'Knee'), ('Nick Townsend', 'TE', 'Season, knee'), ('Kobe Black', 'S', 'Knee'))]
    if gid == '2026-12-18_Cincinnati-Alabama':
        d['injuries'] = [dict(team='Alabama', player='Josh Ford', pos='TE', status='OUT', note='Season ending injury.', source=SBD[0]), dict(team='Cincinnati', player='Malachi Henry', pos='WR', status='OUT', note='Season ending injury.', source=SBD[0])]
    for slot in ('side', 'total'):
        p = d['picks'].get(slot) or {}
        key = (p.get('doc_id') or '').replace('2026-12-13_', '', 1)
        if key in ADD and p.get('summary'):
            fld, s = ADD[key]; p['summary'][fld] = (p['summary'][fld] + ' ' + s).strip()
            if key in ADD_AG: p['summary']['against'] = (p['summary']['against'] + ' ' + ADD_AG[key]).strip()
        if p.get('analysis'): p['analysis'] = (p['analysis'] + ' ' + n['move_why']['spread' if slot == 'side' else 'total']).strip()
    json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
for f in glob.glob(str(OUT / 'preview' / '*.json')):
    did = Path(f).stem; key = did.replace('2026-12-13_', '', 1); d = json.load(open(f))
    if key in ADD:
        fld, s = ADD[key]; d['summary'][fld] = (d['summary'][fld] + ' ' + s).strip()
        if key in ADD_AG: d['summary']['against'] = (d['summary']['against'] + ' ' + ADD_AG[key]).strip()
    if d['game_id'] == '2026-12-15_KennesawState-Tulsa': d['qb_note'] = d['qb_note'].replace('Baylor Hayes (QB1, expected)', 'Dexter Williams II (QB2, expected; Baylor Hayes out)')
    json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
print('ok')
