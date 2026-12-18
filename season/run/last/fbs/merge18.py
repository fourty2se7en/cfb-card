"""Dec 18 2026 FBS: news, injuries, QBs, move_why (web search Dec 18) and analysis paragraphs for Indiana @ BYU (CFP first round),
plus the no-pick fixes for the two games that started before the run (UConn @ Florida Atlantic 9:00 AM, Cincinnati @ Alabama 12:30 PM).
Run after build18.py and before lineups, experts and writeups.py."""
import json, glob
from pathlib import Path
W = Path('/home/claude/season/fbs/dec18'); OUT = W / 'out'
S = json.load(open(W / 'slate_fbs.json'))
IB = '2026-12-18_Indiana-BYU'; UF = '2026-12-18_UConn-FloridaAtlantic'; CA = '2026-12-18_Cincinnati-Alabama'
DN = ('Deseret News availability report (Dec 15)', 'https://deseret.com/sports/2026/12/15/which-byu-players-are-on-the-latest-injury-report-ahead-of-cougars-cfp-matchup-with-indiana')
AP = ('AP via TSN (Dec 16)', 'https://www.tsn.ca/ncaa/article/reigning-national-champion-indiana-gets-a-test-it-didnt-want-at-byu-in-cfp-opener/')
KU = ('AP via KUTV (Dec 14)', 'https://kutv.com/sports/college/no-8-indiana-hopes-3-healthy-backs-give-ground-game-jolt-in-playoff-opener-at-no-1-byu')
SI = ('SI Betting opening odds (Dec 7)', 'https://si.com/betting/indiana-vs-byu-opening-odds-for-college-football-playoff-first-round-byu-set-as-slight-favorite')
A7 = ('ABC7 / ESPN (Dec 6, updated Dec 9)', 'https://abc7chicago.com/post/byu-opens-first-cfp-home-underdog-sportsbooks/20125779/')
VS = ('VSiN, Zachary Cohen (Dec 15)', 'https://vsin.com/college-football/indiana-vs-byu-prediction-college-football-playoff-december-18-2026/')
INJ = [
 dict(team='BYU', player='Sione Moa', pos='RB', status='OUT', missed='listed out on the CFP availability report', note='Backup back; LJ Martin (missed 4 games, back since Nov 7) carries the load.', source=DN[0]),
 dict(team='BYU', player='Bodie Schoonover', pos='DE', status='OUT', missed='listed out', note='Edge depth lost; two BYU defensive ends out.', source=DN[0]),
 dict(team='BYU', player='Vincent Tautau', pos='DE', status='OUT', missed='listed out', note='Second defensive end out.', source=DN[0]),
 dict(team='BYU', player='Roger Saleapaga', pos='TE', status='QUESTIONABLE', missed='questionable on the initial report', note='', source=DN[0]),
 dict(team='BYU', player='Will Zundel', pos='TE', status='QUESTIONABLE', missed='questionable on the initial report', note='', source=DN[0]),
 dict(team='Indiana', player='A.J. Harris', pos='DB', status='OUT', missed='listed out', note='', source=DN[0]),
 dict(team='Indiana', player='Drew Clausen', pos='LB', status='OUT', missed='listed out', note='', source=DN[0]),
 dict(team='Indiana', player='Joe Brunner', pos='OL', status='OUT', missed='listed out', note='Offensive line depth.', source=DN[0]),
 dict(team='Indiana', player='Bray Lynch', pos='OL', status='OUT', missed='listed out', note='Offensive line depth.', source=DN[0]),
 dict(team='Indiana', player='Josh Hoover', pos='QB', status='AVAILABLE', missed='hurt his throwing shoulder Oct 17 vs Ohio State; benched the second half vs Minnesota, missed USC and the first half at Washington', note='Expected near 100% after two weeks off; threw only 13 times vs UCLA in the Big Ten title game.', source=AP[0] + '; ' + KU[0]),
]
NEWS = [
 dict(kind='injury', team='Indiana', text='Indiana QB Josh Hoover (throwing shoulder, hurt Oct 17) is expected near full health after two weeks off; RBs Turbo Richard and Khobie Martin are healthy, giving Indiana three backs with Lee Beebe Jr. (1,012 yards).', source=AP[0], url=AP[1]),
 dict(kind='injury', team='BYU', text='BYU lists DEs Bodie Schoonover and Vincent Tautau and RB Sione Moa out, TEs Roger Saleapaga and Will Zundel questionable; RB LJ Martin is healthy after missing four games.', source=DN[0], url=DN[1]),
 dict(kind='news', team='Indiana', text='Big Ten champion Indiana plays on the road at the Big 12 third place team; coach Curt Cignetti and Big Ten commissioner Tony Petitti objected to the placement.', source=AP[0], url=AP[1]),
 dict(kind='weather', team='BYU', text='Kickoff near freezing in Provo (38F, wind 5 mph, dry); a CFP crew approved the grass field after a frozen ground concern.', source=AP[0] + '; ESPN Open-Meteo forecast (repo)', url=AP[1]),
]
QBS = dict(away=dict(name='Josh Hoover', depth='QB1', status='Confirmed', note='Season starter (254 of 322 Indiana attempts, 79%; the rest came while he sat with a throwing shoulder injury from Oct 17: second half vs Minnesota, all of USC, first half at Washington). Led the passing in the Big Ten title win over UCLA (13 attempts). AP (Dec 14 and Dec 16) expects him near 100%; his props are posted.', source=AP[0] + '; ' + KU[0]),
           home=dict(name='Bear Bachmeier', depth='QB1', status='Confirmed', note='Season starter (327 of 333 BYU attempts, 98%): 2,631 passing yards, 17 TD, 7 INT, plus 569 rushing yards and 13 rushing TD (AP). Props posted.', source=AP[0]))
MOVE = dict(
 spread=("Indiana opened about 2.5 point favorites at Action Network and DraftKings (Dec 6 to 9) after BYU was briefly favored (FanDuel opened BYU -1.5, SI Dec 7; ESPN Dec 9). The market then swung to BYU -2 by the first Odds API read Dec 11 and held there through Dec 14, went to pick em Dec 15 (Circa PK, VSiN) and back to Indiana -1 Dec 16 to 18. "
         "No injury or lineup news explains the swings: the only changes found are good news for Indiana (Hoover's shoulder near 100%, Turbo Richard and Khobie Martin healthy, AP Dec 14 and 16) and two BYU defensive ends out (Deseret News Dec 15), which fits the late move back to Indiana."),
 total=("Total opened 42.5 at Action Network and 43.5 at the Odds API first read Dec 11, touched 44 to 44.5 Dec 14 to 16 and is 43.5 now. No news found beyond the forecast: near freezing and dry at kickoff, light wind, so the model takes nothing off."))
STORY = dict(
 side=("Our model has this as a coin flip: BYU by 0.1 on ratings (Indiana 14.5, BYU 10.5, with BYU's home field making up the gap) against a market at Indiana -1. "
       "Both teams win with defense. Indiana allows 14.4 points a game (6th of 138) and 94 rushing yards (7th), and BYU allows 18.7 (19th) and 115 rushing (29th), so the matchup turns on whether Bear Bachmeier (569 rushing yards, 13 rushing TD) can make plays with his legs against the Indiana front, and whether Indiana's three back rotation (Beebe 1,012 yards, Richard 877, Martin) can move a BYU front missing two defensive ends. "
       "Indiana's case is quarterback health and the better full season (11-2, Big Ten champion, losses to Ohio State and Washington by a combined seven points). BYU's case is the setting: home in Provo at night near freezing, 4-1 in its last five, and a defense that held 19 of 138 in scoring."),
 total=("The total is 43.5, the lowest on the bowl slate, and the numbers back a low scoring game: Indiana allows 14.4 and BYU 18.7 a game, both top 20, and both run the ball at about 175 yards a game against run defenses ranked 7th and 29th. "
        "Kickoff is near freezing (38F) but dry with 5 mph wind, so weather takes nothing off the model total. Indiana's Josh Hoover threw only 13 times in the Big Ten title game after a shoulder injury, which points to a run heavy plan; BYU's offense leans on Bachmeier's legs."))

def money(g, mk):
    an = g.get('an') or {}; P = (an.get('pub') or {}).get(mk) or {}; shp = (an.get('sharp') or {}).get(mk) or []
    a, h = g['away'], g['home']
    nm = {'a': a, 'h': h} if mk != 'TOTAL' else {'a': 'the Over', 'h': 'the Under'}
    lab = {'SA': 'sharp action', 'BM': 'big money', 'PRO': 'PRO systems', 'MP': 'the Action Network model', 'EXP': 'top experts'}
    bits = []
    if P.get('bets') is not None and P.get('money') is not None:
        t, m = P['bets'], P['money']
        side = 'a' if m >= 50 else 'h'; mm = m if side == 'a' else 100 - m; tt = t if side == 'a' else 100 - t
        bits.append(f"{mm}% of the {'spread' if mk == 'SPREAD' else ('total' if mk == 'TOTAL' else 'moneyline')} money is on {nm[side]} on {tt}% of tickets")
    for sd in ('a', 'h'):
        L = [lab[c[:-1]] for c in shp if c.endswith(sd) and c[:-1] in lab]
        if L: bits.append(f"{' and '.join(L)} on {nm[sd]}")
    return ('Action Network: ' + '; '.join(bits) + '.') if bits else 'Action Network shows no sharp signal in this market.'

SG = {f"{g['date']}_{g['away'].replace(' ', '')}-{g['home'].replace(' ', '')}": g for g in S['games']}
# Indiana @ BYU
f = OUT / 'games' / f'{IB}.json'; d = json.load(open(f)); g = SG[IB]
d['news'] = NEWS; d['injuries'] = INJ
d['move_why'] = dict(spread=MOVE['spread'] + ' ' + money(g, 'SPREAD'), total=MOVE['total'] + ' ' + money(g, 'TOTAL'))
d['qbs'] = QBS; d['backup_qb'] = []
d['picks']['side']['none'] = ("No side rule fits. Action Network puts sharp action, its model and its top experts on BYU, but 61% of the spread money and 61% of tickets are on Indiana, so there is no money against the tickets, and the line moved toward Indiana with the tickets (BYU -2 Dec 11 to Indiana -1 now), not toward BYU. "
                              "BYU is a -102 underdog, and the underdog rules need a line move toward the underdog against the tickets or a last season edge; sharp action alone (lead 2) does not reach the strong spread rule.")
d['picks']['total']['none'] = ("No total rule fits. Sharp action is on the Under, but 73% of the total money and 71% of tickets are on the Over, so money vs tickets does not back the Under and no PRO system is lit. The total rules need money vs tickets or PRO on one side.")
for slot in ('side', 'total'):
    d['picks'][slot]['analysis'] = STORY[slot] + ' ' + d['move_why']['spread' if slot == 'side' else 'total']
d['changes'] = [c for c in d.get('changes', []) if not (c.get('as_of') == '2026-12-18' and c.get('market') == 'Moneyline')]
for c in d['changes']:
    if c.get('as_of') == '2026-12-18' and c.get('market') == 'Total':
        c['reason'] = 'Game day splits: 73% of the total money is now on the Over with 71% of tickets, so money vs tickets no longer backs the Under; only sharp action remains on the Under (no PRO), and FG Two-Signal Total no longer fits. Total unchanged at 43.5. No news found.'
d['notes'] = ["Game day card 2026-12-18 (College Football Playoff first round, LaVell Edwards Stadium, Provo UT, BYU home). Lines: Odds API median of 11 books 12:28 PM Phoenix (Indiana -1 -109, total 43.5, Indiana -118 / BYU -102). Line history: Action Network book 30 open Indiana -2.5, total 42.5; Odds API first read Dec 11 BYU -2, 43.5; pick em Dec 15; Indiana -1 Dec 16 to 18. Kickoff weather (ESPN Open-Meteo, repo pull 11:43 AM): 38F, wind 5 mph, rain 1%. Model number: ratings only, BYU by 0.1."]
json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
# started games
for gid, ko in ((UF, '9:00 AM'), (CA, '12:30 PM')):
    f = OUT / 'games' / f'{gid}.json'; d = json.load(open(f))
    txt = f'Started before the run (kickoff {ko} Phoenix; the Dec 18 card run read lines at 12:28 PM), so no pick was made.'
    d['picks']['side']['none'] = txt; d['picks']['total']['none'] = txt
    for c in d.get('changes', []):
        if c.get('as_of') == '2026-12-18':
            c['to'] = 'No pick (game started before the run)'; c['reason'] = f'The game kicked off at {ko} Phoenix, before the Dec 18 card run could post game day picks, so the preview pick was not posted. Preview picks never count as card picks.'
    d['pick_history'] = [p for p in d.get('pick_history', []) if p.get('as_of') != '2026-12-18']
    d['status'] = 'in_progress'
    d['started_before_run'] = True
    if gid == UF:
        d['splits'] = []; d['reasons'] = dict(side_away=[], side_home=[], total_over=[], total_under=[])
        d['splits_note'] = 'The Action Network read at 12:30 PM came with the game in the fourth quarter (live betting numbers), so no splits or sharp signals are shown for this game.'
        d['lines']['read_at'] = 'Dec 18 8:43 AM Phoenix (Odds API median, 11 books, close_1543, the last read before kickoff)'
        d['lines']['book'] = d['lines']['line_source'] = 'Odds API median of books (11 books), close read 8:43 AM Phoenix Dec 18 (close_1543)'
        d['notes'] = ['Started 9:00 AM Phoenix, before the Dec 18 card run. Lines shown are the last Odds API read before kickoff (8:43 AM, UConn -1, total 69.5). No game day pick; the Dec 17 preview picks (Florida Atlantic +2, Florida Atlantic ML) were not posted.']
    else:
        d['lines']['read_at'] = 'Dec 18 12:28 PM Phoenix (Odds API median, 11 books, now_1928, the last read before kickoff)'
        d['notes'] = ['Started 12:30 PM Phoenix, before the Dec 18 card run could post picks. Lines are the 12:28 PM Odds API read (Alabama -14, total 56.5); Action Network splits read 12:30 PM at kickoff. At that read no rule fit either market (side: Cincinnati signals lead 4 at +410 with no line move toward it; total: sharp action and top experts on the Over without money vs tickets or PRO). The Dec 17 preview pick Over 54.5 was not posted.']
    for side in ('away', 'home'):
        q = d['qbs'][side]; q['note'] = q['note'].replace(' No official availability report read for this preview.', ' No availability report read (game started before the run).')
    json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
print('merged')
