"""Dec 16 2026 FBS bowl game day: news, injuries, QBs, move_why (web search Dec 16 morning) and the full game analysis
paragraphs (NFL style) merged into out/games and out/picks after build15.py. Run after build15.py and before writeups.py.
The money sentence in each move_why is built from the Action Network splits and sharp codes the model read (slate_fbs.json),
so it is filled only after the Chrome read. Weather and who is out show in the game card tables; the write ups mention them only
where they drive the side or the total."""
import json, glob
from pathlib import Path
W = Path('/home/claude/season/fbs/dec16'); OUT = W / 'out'
S = json.load(open(W / 'slate_fbs.json'))

VS = ('VSiN, Adam Burke (Dec 14)', 'https://vsin.com/college-football/fresno-state-vs-south-alabama-prediction-san-juan-bowl-december-16-2026/')
CV = ('Covers, Chris Hatfield (Dec 14)', 'https://www.covers.com/ncaaf/south-alabama-vs-fresno-state-picks-odds-dec-16-2026')
PE = ('PredictEm, Joe Jensen (Dec 9, updated Dec 11)', 'https://www.predictem.com/college-football/south-alabama-vs-fresno-state-odds-best-bet-san-juan-bowl/')
SF = '2026-12-16_SouthAlabama-FresnoState'

INJ = {
 SF: [dict(team='Fresno State', player='Josiah Freeman', pos='WR', status='QUESTIONABLE', missed='0 games missed; opt out candidate, no decision reported', note='Top receiver: 63 catches, 893 yards, 6 TD.', source=VS[0]),
      dict(team='Fresno State', player='Mordecai Hines', pos='DT', status='OUT', missed='0 games missed; entered the transfer portal', note='Led the interior line with 19 pressures; one of three interior linemen lost to the portal.', source=CV[0]),
      dict(team='Fresno State', player='Martin Owusu', pos='DT', status='QUESTIONABLE', missed='0 games missed; announced he is entering the portal (window opens Jan 4)', note='Played 52% of snaps; bowl status unconfirmed.', source=PE[0]),
      dict(team='Fresno State', player='Ethan Tierney', pos='S', status='OUT', missed='0 games missed; entering the portal, listed out by Covers', note='Free safety, 49% of snaps.', source=CV[0]),
      dict(team='South Alabama', player='Ethan Hubbard', pos='OT', status='QUESTIONABLE', missed='0 games missed; in the transfer portal', note='Starting right tackle, 98% of snaps; bowl status unconfirmed.', source=PE[0]),
      dict(team='South Alabama', player='Jamal Siler', pos='OG', status='QUESTIONABLE', missed='0 games missed; in the transfer portal', note='Starting left guard, 88% of snaps; bowl status unconfirmed.', source=PE[0])],
}
NEWS = {
 SF: [dict(kind='coaching', team='Fresno State', text='Fresno State fired offensive coordinator Josh Davis on Nov 30; who calls plays in San Juan has not been announced.', source=CV[0], url=CV[1]),
      dict(kind='injury', team='Fresno State', text='Three Fresno State interior defensive linemen, including pressure leader Mordecai Hines, and FS Ethan Tierney are lost to the portal; top WR Josiah Freeman is an opt out candidate.', source=CV[0], url=CV[1]),
      dict(kind='injury', team='South Alabama', text='Two South Alabama starting offensive linemen, RT Ethan Hubbard and LG Jamal Siler, are in the transfer portal; bowl status unconfirmed.', source=PE[0], url=PE[1]),
      dict(kind='news', team='Fresno State', text='VSiN ties the Monday drop toward South Alabama to Fresno State\'s long trip to Puerto Rico.', source=VS[0], url=VS[1])],
}
QBS = {
 SF: dict(away=dict(name='Bishop Davenport', depth='QB1', status='Expected', note='Opening day starter who missed the second half of September and all of October (injury). Jared Hollins started in his place and led the team in season attempts (156 of 311), completing about 12% fewer passes with twice as many interceptions. South Alabama went 3-1 after Davenport returned and he has led the passing in each of the last 4 games (211 yards in the 20-13 win over App State). 8.10 yards per dropback and 6.33 yards per carry (Covers).', source=VS[0] + '; ' + PE[0], season_qb1='Jared Hollins'),
          home=dict(name='Jayden Mandal', depth='QB1', status='Expected', note='Season starter: 332 of 356 Fresno State pass attempts (93%), 2,485 yards, 16 TD, 3 INT. Plays without fired OC Josh Davis and possibly without top WR Josiah Freeman.', source=PE[0])),
}
MOVE = {
 SF: dict(spread="Fresno State opened -6.5 at Action Network book 30 and was -4 at the Odds API first read Dec 11 (PredictEm and Covers still showed -5.5 on Dec 11 to 14). It held -4 through Dec 15 and is -3.5 this morning. VSiN (Dec 14) ties the Monday drop to Fresno State's long trip to San Juan; the news behind it is Fresno State's losses: OC Josh Davis fired Nov 30, three interior defensive linemen and a starting safety in the portal, and top WR Josiah Freeman an opt out candidate (Covers, PredictEm).",
          total="Total opened 54.5 at Action Network and sat at 55.5 in every Odds API read Dec 11 to 15, dipped to 54.5 at this morning's open read and is 56.5 at 10:10 AM. No news explains the late rise beyond the money: both defenses rank near the bottom of FBS (South Alabama 130th, Fresno State 111th in yards per play allowed, VSiN), while the kickoff forecast calls for 69% rain."),
}
STORY = {
 SF: dict(
  side=("Our model makes Fresno State a 2.6 point favorite on a neutral field (ratings only: Fresno State #87, South Alabama #103), against a market at Fresno State -3.5 that opened -6.5, so the number has come most of the way to the model. "
        "The side is about two offenses heading in opposite directions. South Alabama (7-5) has won three straight and went 3-1 once Bishop Davenport returned at QB; it runs on 61% of plays for 208 yards a game (14th) behind P.J. Martin (797 yards, 9 TD) and Keenan Phillips (673), and leads the country in explosive play rate (Covers), against a Fresno State run defense allowing 159 a game (91st). "
        "Fresno State (6-6) started 4-1 and went 2-5 after, scores 20.0 a game away from home against 35.8 at home, has failed to cover its last four as a favorite, and plays without fired OC Josh Davis. Its edge is Jayden Mandal's passing (19th in EPA per play) against a South Alabama pass defense allowing 241 a game (116th) and a defense that ranks 137th in EPA per play. "
        "South Alabama's own question is the right side of its line: RT Ethan Hubbard and LG Jamal Siler are in the portal, which matters most for a team that has to run to win."),
  total=("The total is 56.5, up from 54.5. On season numbers these defenses invite points: South Alabama allows 29.3 a game (111th) and 0.22 EPA per play (137th), Fresno State allowed 37, 42 and 38 in its final three games, and South Alabama leads FBS in explosive plays. "
         "The last three games split the picture: Fresno State's averaged 70.3 total points, South Alabama's 49.7. "
         "Rain is the main case for the Under (69% at kickoff, 12 mph wind, gusts to 19): it takes 2.5 points off the model total (A110). Neither team has played a rain game in the card's weather reads this season (Nov 7 to 28, all under 10%), so the read comes from each scheme. "
         "South Alabama's run first offense (61% runs, Davenport 6.33 yards a carry) is built for a wet field and keeps the clock moving, which shortens the game. Fresno State relies on Mandal's arm with a run game 133rd in success rate and red zone scoring 119th; a wet ball and a possible Freeman opt out cut into its best path to points.")),
}

def money(g, mk):
    """One sentence from the Action Network numbers the model read (tickets, money, sharp codes)."""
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
for f in glob.glob(str(OUT / 'games' / '*.json')):
    gid = Path(f).stem; d = json.load(open(f)); g = SG.get(gid)
    if gid not in MOVE or not g: continue
    d['news'] = NEWS[gid]; d['injuries'] = INJ[gid]
    d['move_why'] = dict(spread=MOVE[gid]['spread'] + ' ' + money(g, 'SPREAD'), total=MOVE[gid]['total'] + ' ' + money(g, 'TOTAL'))
    for side in ('away', 'home'): d['qbs'][side] = QBS[gid][side]
    d['backup_qb'] = [f"{(d[s_]['short'])}: {q['name']} ({q['depth']}). {q['note']}" for s_, q in (('away', QBS[gid]['away']), ('home', QBS[gid]['home'])) if q['depth'] != 'QB1']
    for slot in ('side', 'total'):
        p = d['picks'].get(slot) or {}
        p['analysis'] = STORY[gid][slot] + ' ' + d['move_why']['spread' if slot == 'side' else 'total']
        d['picks'][slot] = p
    json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
for f in glob.glob(str(OUT / 'picks' / '*.json')):
    d = json.load(open(f)); gid = d.get('game_id')
    if gid in QBS:
        d['qb_note'] = ' '.join(f"{d['away' if s_ == 'away' else 'home']}: {q['name']} ({q['depth']}, {q['status'].lower()})." for s_, q in QBS[gid].items())
        d['analysis'] = STORY[gid]['total' if d['market'] == 'Total' else 'side']
        json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
print('merged', len(glob.glob(str(OUT / 'games' / '*.json'))), 'games')
