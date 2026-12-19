"""Dec 19 2026 FBS (CFP first round): news, injuries, QBs, move_why (web search Dec 19), analysis paragraphs, weather fix
(effective wind = max(sustained, 60% of gust)), lineups from lu_out with QB status, and the no-pick doc for Iowa @ Tennessee
(started 10:00 AM, before the run). Run after build19.py and lineups_fbs.py."""
import json
from pathlib import Path
W = Path('/home/claude/season/fbs/dec19'); OUT = W / 'out'
BT = '2026-12-19_BoiseState-Texas'; TM = '2026-12-19_TexasTech-Miami'; IT = '2026-12-19_Iowa-Tennessee'
BR = ('Bleacher Report (Dec 8), citing Orangebloods and 247Sports', 'https://bleacherreport.com/articles/25543189-arch-manning-injury-update-after-texas-qb-uses-sling-photo-ahead-cfp-game-vs-boise-state')
FL = ('Field Level Media (Dec 17)', 'https://fieldlevelmedia.com/ncaaf/heavy-drama-hovers-as-no-10-texas-tech-no-7-miami-prepare-for-cfp-opener/')
FLB = ('Field Level Media preview (Dec 17)', 'https://fieldlevelmedia.com/preview/longhorns-bank-on-defense-as-boise-state-hits-texas-for-cfp-opener/')
FOX = ('FOX Sports / AP (Dec 17)', 'https://www.foxsports.com/stories/college-football/thomas-castellanos-eligibility-update-texas-tech-ad-statement')
NBC = ('NBC Miami (Dec 15)', 'https://www.nbcmiami.com/news/sports/ncaaf/thomas-castellanos-status-cfp-texas-tech-miami')
BL = ('The Big Lead (Dec 15)', 'https://www.thebiglead.com/texas-tech-miami-odds-tommy-castellanos-eligibility-ruling-college-football-playoff/')
F4 = ('FOX 4 Dallas (Dec 16)', 'https://www.fox4news.com/news/thomas-castellanos-eligibility-ncaa-cfp-texas-tech-miami')
SI = ('SI Betting, Peter Dewey (Dec 8)', 'https://www.si.com/betting/boise-state-vs-texas-prediction-odds-and-key-players-for-college-football-playoff-first-round')

def load(g): return json.load(open(OUT / 'games' / f'{g}.json'))
def save(g, d): json.dump(d, open(OUT / 'games' / f'{g}.json', 'w'), ensure_ascii=False, indent=1)
def lineups(gid, d, marks):
    f = W / 'lu_out' / f'{gid}.json'
    if not f.exists(): return
    L = json.load(open(f))
    for s in ('away', 'home'):
        for x in L['lineups'][s]:
            if x['player'] in marks: x['status'], x['note'] = marks[x['player']]
    for k in ('lineups', 'units', 'lineups_note'):
        if k in L: d[k] = L[k]
def wxfix(d, wx):
    eff = max(wx['wind_mph'], 0.6 * wx['gust_mph'])
    d['weather'] = (f"{wx['temp_f']:.0f}°F, wind {wx['wind_mph']:.0f} mph, gusts to {wx['gust_mph']:.0f} mph, rain {wx['rain_pct']}% (ESPN Open-Meteo kickoff forecast, repo read 7:43 AM Phoenix Dec 19; "
                    f"effective wind for the model {eff:.0f} mph = the larger of sustained wind and 60% of gusts)")
    return eff
import gzip
WX = json.load(gzip.open('/home/claude/cfb-card/season/data/espn/fbs/2026-12-19/weather.json.gz'))

# ---------------- Texas Tech @ Miami ----------------
d = load(TM)
eff = wxfix(d, WX['401874298'])
d['qbs']['away'] = dict(name='Thomas Castellanos', depth='QB1', status='Questionable',
    note=("Current starter (led Texas Tech's passing in each of its last 6 games, 33 attempts Dec 4). Ruled ineligible again when the Kentucky Court of Appeals sided with the NCAA on Dec 15; "
          "a Lubbock County restraining order request and an NCAA waiver were still pending Dec 17, and the CFP says Texas Tech forfeits if he plays while ineligible. "
          "The regents chair said he will play either way (ESPN Get Up, Dec 16); coach Joey McGuire said he would decide late Friday or Saturday. If he sits, Will Hammond (season attempts leader, 207 of 365, started the first six games, in the transfer portal but staying for the playoff) starts. No final word found at run time."),
    source=f'{FL[0]}; {FOX[0]}; {F4[0]}; ESPN box scores (repo)', backup='Will Hammond')
d['qbs']['home'] = dict(name='Darian Mensah', depth='QB1', status='Confirmed', note='Season starter (426 of 452 Miami attempts, 94%), Heisman Trophy finalist; 28 of 32 for 222 yards and 2 TD in the ACC title win over Wake Forest. Props posted.', source=f'{FL[0]}; ESPN box scores (repo)')
d['injuries'] = [
    dict(team='Texas Tech', player='Thomas Castellanos', pos='QB', status='QUESTIONABLE', note='Eligibility, not injury: ineligible after the Dec 15 Kentucky appeals ruling; restraining order request and NCAA waiver pending at last report (Dec 17). Will Hammond starts if he sits.', source=FOX[0]),
    dict(team='Miami', player='Malachi Toney', pos='WR', status='AVAILABLE', note='Back from an ankle injury.', source=FL[0]),
]
d['news'] = [
    dict(kind='lineup', team='Texas Tech', text='QB Thomas Castellanos is ineligible after a Dec 15 Kentucky Court of Appeals ruling for the NCAA; Texas Tech filed for a restraining order in Lubbock and asked the NCAA for a waiver. The CFP says Texas Tech forfeits if he plays while ineligible; the regents chair says he will play either way. Will Hammond starts otherwise.', source=FOX[0] + '; ' + F4[0], url=FOX[1]),
    dict(kind='odds', team='Miami', text='DraftKings moved Miami from -6.5 to -9.5 (total 61.5, Miami -375) right after the Dec 15 ruling.', source=BL[0], url=BL[1]),
    dict(kind='injury', team='Miami', text='WR Malachi Toney is back from an ankle injury; Darian Mensah (Heisman finalist) went 28 of 32 in the ACC title game.', source=FL[0], url=FL[1]),
    dict(kind='weather', team='Miami', text=f"Hard Rock Stadium (open air): {WX['401874298']['temp_f']:.0f}F, wind {WX['401874298']['wind_mph']:.0f} mph with gusts to {WX['401874298']['gust_mph']:.0f} mph, dry. Effective wind {eff:.0f} mph takes 1.5 points off the model total.", source='ESPN Open-Meteo forecast (repo)', url=None),
]
d['move_why'] = dict(
    spread=("Miami opened -6.5 (Action Network book 30) and -7 at the first Odds API read Dec 11. It jumped to -9.5 at DraftKings on Dec 15 when the Kentucky appeals court ruled Texas Tech QB Thomas Castellanos ineligible (The Big Lead, ClutchPoints Dec 15), "
            "then came back to -7.5 as Texas Tech pushed for a Lubbock restraining order and an NCAA waiver and its regents chair said Castellanos will play either way (FOX 4 Dec 16, FOX Sports/AP Dec 17). "
            "The number now prices a real chance that he plays. Action Network: sharp action on Miami; 60% of tickets and 60% of money on Texas Tech, so the -7 to -7.5 tick came against the tickets."),
    total=("Total opened 63.5 (Action Network) and 64.5 at the first Odds API read Dec 11, dropped to 61.5 at DraftKings after the Dec 15 Castellanos ruling (The Big Lead) and sits at 62.5. "
           "The drop tracks the quarterback news: a Will Hammond start is a less explosive Texas Tech offense. Gusts near 20 mph in Miami Gardens are a second, smaller reason. "
           "Action Network: 56% of tickets on the Over but 54% of money on the Under; sharp action is on the Over, top experts on the Under."))
STORY_S = ("Our ratings make Miami an 8.1 point favorite (ratings only; bowls have no live card number), close to the 7.5 line. Miami is 11-2, unbeaten in the ACC and 7-0 at home, scores 41.9 a game (3rd of 138) and throws for 323 (4th) with Heisman finalist Darian Mensah, "
           "against a Texas Tech pass defense that allows 287 a game (137th). Texas Tech (11-2, Big 12) runs for 197 a game (23rd) but meets a Miami run defense allowing 74 (2nd). "
           "The swing factor is the Texas Tech quarterback: Castellanos (current starter, ineligible at last report) or Will Hammond (season attempts leader). The CFP says Texas Tech forfeits if Castellanos plays while ineligible.")
STORY_T = ("Both offenses rank top 12 in scoring (Miami 41.9, Texas Tech 37.8) and both pass defenses rank near the bottom (Miami 101st, Texas Tech 137th in passing yards allowed), which is the case for points. "
           "The case for fewer: Miami's run defense allows 74 a game (2nd), which takes away Texas Tech's best weapon, a Hammond start would slow the Texas Tech offense, and gusts near 20 mph can cut into the deep passing game. "
           "The market has come down from 64.5 to 62.5 since Dec 11.")
pk = d['picks']['total']
SUMF = ("FG One-Signal Total fits because 54% of the total money is on the Under on only 44% of tickets, and Action Network's top experts are also on the Under. The money backs the market drop from 64.5 (Odds API Dec 11) to 62.5, which followed the Dec 15 ruling that left Texas Tech QB Thomas Castellanos ineligible: if Will Hammond starts, Texas Tech loses its current starter. "
        "Miami's run defense allows 74 rushing yards a game (2nd of 138), which takes away Texas Tech's ground game (197 a game, 23rd). Gusts near 20 mph at Hard Rock Stadium (effective wind 12 mph) take 1.5 points off our model total.")
SUMA = ("Sharp action is on the Over at Action Network, worth as much as the two Under signals together, so this is a Lean. Both offenses score at a top 12 rate (Miami 41.9, Texas Tech 37.8) and both pass defenses rank near the bottom (Texas Tech 137th, Miami 101st in passing yards allowed), so Mensah and the Miami passing game (323 a game, 4th) have a clear path. Texas Tech's last five game totals average 70.")
pk['summary'] = dict(**{'for': SUMF, 'against': SUMA}); pk['analysis'] = STORY_T + ' ' + d['move_why']['total']
d['picks']['side']['analysis'] = STORY_S + ' ' + d['move_why']['spread']
d['picks']['side']['none'] = ("No side rule fits. Signals favor Miami by 4 points (sharp action, and the line moved from -7 to -7.5 against the 60% of tickets on Texas Tech), but Miami is -295 on the moneyline, past the -200 limit for the favorite moneyline rule, and a lead of 4 is short of the 5 the strong spread rules need. Texas Tech has no scored side signals.")
d['notes'] = ["CFP first round, Hard Rock Stadium, Miami Gardens FL (Miami home). Lines: Odds API median of 11 books, 9:56 AM Phoenix read (Miami -7.5, total 62.5, Miami -295 / Texas Tech +240). Line history: Action Network book 30 open Miami -6.5, 63.5; Odds API first read Dec 11 Miami -7, 64.5; DraftKings Miami -9.5, 61.5 after the Dec 15 Castellanos ruling. Model number: ratings only, Miami by 8.1.",
              "Texas Tech QB unconfirmed at run time: Castellanos (eligibility pending) or Will Hammond. The CFP says Texas Tech forfeits if Castellanos plays while ineligible; a forfeit after the game does not change how the total is graded (final score)."]
lineups(TM, d, {'Thomas Castellanos': ('Questionable', 'Eligibility pending (ineligible after the Dec 15 Kentucky appeals ruling); Will Hammond starts if he sits.'), 'Malachi Toney': ('Available', 'Back from an ankle injury.')})
save(TM, d)
P = OUT / 'picks' / f'{TM}_total_one_sided_1.json'; p = json.load(open(P))
p['summary'] = dict(**{'for': SUMF, 'against': SUMA}); p['qb_note'] = 'Texas Tech: Thomas Castellanos (QB1, questionable: eligibility pending; Will Hammond starts if he sits). Miami: Darian Mensah (QB1, confirmed).'
p['change']['reason'] = 'New fit on game day: 54% of the total money is on the Under on 44% of tickets and top experts are on the Under; total moved 64.5 (Odds API Dec 11) to 62.5 after the Dec 15 Castellanos eligibility ruling. Tier on (FG One-Signal Total Lean), so it is a card pick.'
p['news_note'] = 'Texas Tech QB Castellanos eligibility pending (FOX Sports/AP Dec 17); line and total moved on the ruling.'
json.dump(p, open(P, 'w'), ensure_ascii=False, indent=1)
for c in d['changes']:
    if c.get('as_of') == '2026-12-19': c['reason'] = p['change']['reason']
save(TM, d)

# ---------------- Boise State @ Texas ----------------
d = load(BT)
wxfix(d, WX['401874297'])
d['qbs']['home']['status'] = 'Confirmed'
d['qbs']['home']['note'] = ("Season starter (384 of 398 Texas attempts, 96%): 2,822 passing yards, 24 TD, 12 INT, 219 rushing yards (Field Level Media Dec 17). Wore a sling after a minor clavicle issue from a dive near the goal line in the SEC title game loss to Georgia; "
                            "Orangebloods and 247Sports called it precautionary with no reason for alarm (Bleacher Report Dec 8). Named as Texas's quarterback in the Dec 17 preview; props posted.")
d['qbs']['home']['source'] = f'{BR[0]}; {FLB[0]}; ESPN box scores (repo)'
d['qbs']['away']['status'] = 'Confirmed'
d['qbs']['away']['note'] = 'Season starter (345 of 379 Boise State attempts, 91%), led the passing in the Pac-12 title game Dec 4; 3,051 total yards (Field Level Media Dec 17). Props posted.'
d['qbs']['away']['source'] = f'{FLB[0]}; ESPN box scores (repo)'
d['injuries'] = [dict(team='Texas', player='Arch Manning', pos='QB', status='AVAILABLE', note='Minor clavicle issue from the SEC title game; sling was precautionary (Orangebloods, 247Sports). Expected to start.', source=BR[0])]
d['news'] = [
    dict(kind='injury', team='Texas', text='Arch Manning wore a sling after a minor clavicle issue in the SEC title game; Texas beat writers called it precautionary.', source=BR[0], url=BR[1]),
    dict(kind='news', team='Texas', text='Texas leans on its defense (three first team All-Americans, edge Colin Simmons); its offense averages 348 yards a game, last of the 12 CFP teams. Boise State averages 470 (11th), with RB Dylan Riley (1,511 yards, 14 TD) and WR Rasean Jones (1,150 yards).', source=FLB[0], url=FLB[1]),
]
d['move_why'] = dict(
    spread=("Texas opened -21.5 at Action Network and -20.5 at DraftKings (SI Dec 8) and the first Odds API read Dec 11, and is -17.5 now. No injury or lineup news explains the 3 to 4 point drop: the only item found is Arch Manning's minor clavicle issue (sling called precautionary, Dec 8), which came before the Dec 11 read. "
            "The move is market driven: Action Network shows sharp action on Boise State and 68% of the spread money on Boise State on 58% of tickets. Previews point to Texas's offense (348 yards a game, last of the 12 CFP teams) as the reason to doubt a 20 point margin (Field Level Media Dec 17, SI Dec 8)."),
    total=("Total opened 50.5 (Action Network) and 51.5 at the first Odds API read and has held at 51.5. Dry, 63F, light wind in Austin. Action Network: sharp action on the Over, 61% of money and 64% of tickets on the Over."))
d['picks']['side']['none'] = ("No side rule fits. Signals favor Boise State by 3 points (sharp action, and 68% of the spread money on 58% of tickets), and the line has moved toward Boise State (Texas -21.5 to -17.5), but the move came with the tickets, not against them, so the underdog spread rules do not fit, and +640 is far past the +200 limit for the underdog moneyline rules.")
d['picks']['total']['none'] = ("No total rule fits. Only sharp action is on the Over; the money (61%) roughly matches the tickets (64%), so money vs tickets does not fire, and no PRO system is lit. The total rules need money vs tickets or PRO on one side.")
STORY_S = ("Our ratings make Texas a 20.4 point favorite (ratings only; bowls have no live card number), above the 17.5 line. Texas (10-3) wins with defense: 17.0 points allowed a game (11th) and 101 rushing yards allowed (13th), which meets Boise State's strength, a run game at 214 a game (13th) behind Dylan Riley (1,511 yards). "
           "Boise State (11-2, Pac-12 champion) scores 38.0 a game (10th), while Texas scores 29.2 (53rd) and runs for only 121 a game (119th). Boise State's pass defense allows 262 a game (133rd), the matchup Arch Manning needs.")
d['picks']['side']['analysis'] = STORY_S + ' ' + d['move_why']['spread']
d['picks']['total']['analysis'] = ("Total 51.5. Boise State scores 38.0 and allows 25.8 a game; Texas scores 29.2 and allows 17.0. Texas's defense against Boise State's run game and a Texas offense that ranks last among CFP teams in yards point lower; Boise State's weak pass defense points higher. 63F, light wind, dry. " + d['move_why']['total'])
d['notes'] = ["CFP first round, DKR-Texas Memorial Stadium, Austin TX (Texas home). Lines: Odds API median of 11 books, 9:56 AM Phoenix read (Texas -17.5, total 51.5, Texas -950 / Boise State +640). Line history: Action Network book 30 open Texas -21.5, 50.5; DraftKings Dec 8 Texas -20.5, 51.5; Odds API first read Dec 11 Texas -20.5, 51.5. Model number: ratings only, Texas by 20.4."]
lineups(BT, d, {'Arch Manning': ('Available', 'Minor clavicle issue from the SEC title game; sling precautionary.')})
save(BT, d)

# ---------------- Iowa @ Tennessee (started) ----------------
d = load(IT)
wxfix(d, WX['401874296'])
txt = 'Started before the run (kickoff 10:00 AM Phoenix; the Dec 19 card run began about 10:13 AM), so no pick was made.'
d['picks']['side']['none'] = txt; d['picks']['total']['none'] = txt
d['status'] = 'in_progress'; d['started_before_run'] = True
d['lines']['read_at'] = 'Dec 19 9:56 AM Phoenix (Odds API median, 11 books, now_1656, the last read before kickoff)'
d['notes'] = ['CFP first round, Neyland Stadium. Started 10:00 AM Phoenix, before the Dec 19 card run. Lines shown are the 9:56 AM Odds API read (Tennessee -3.5, total 37.5). No game day pick; the Dec 13 preview had no pick for this game.']
d['splits'] = []; d['splits_note'] = 'Action Network read at about 10:15 AM came with the game in the first quarter (live numbers), so no splits or sharp signals are shown.'
for side in ('away', 'home'):
    q = d['qbs'][side]; q['note'] = q['note'].replace(' No official availability report read for this preview.', ' No availability report read (game started before the run).')
lineups(IT, d, {})
save(IT, d)
print('merged')
