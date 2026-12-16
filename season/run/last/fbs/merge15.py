"""Dec 15 2026 FBS bowl game day: news, injuries, QBs, move_why (web search Dec 15 morning) and the full game analysis
paragraphs (NFL style) merged into out/games and out/picks after build15.py. Run after build15.py and before writeups.py.
The money sentence in each move_why is built from the Action Network splits and sharp codes the model read (slate_fbs.json),
so it is filled only after the Chrome read. Weather and who is out show in the game card tables; the write ups mention them only
where they drive the side or the total."""
import json, glob
from pathlib import Path
W = Path('/home/claude/season/fbs/dec15'); OUT = W / 'out'
S = json.load(open(W / 'slate_fbs.json'))
VS_K = ('VSiN, Adam Burke (Dec 13)', 'https://vsin.com/college-football/kennesaw-state-vs-tulsa-prediction-salute-to-veterans-bowl-december-15-2026/')
PE_K = ('PredictEm (Dec 9, updated Dec 11)', 'https://www.predictem.com/college-football/kennesaw-state-vs-tulsa-prediction-salute-to-veterans-bowl/')
VS_U = ('VSiN, Adam Burke (Dec 13)', 'https://vsin.com/college-football/north-texas-vs-buffalo-prediction-frisco-football-classic-bowl-december-15-2026/')
GH_U = ('The Game Haus (Dec 8)', 'https://thegamehaus.com/college-football/2026-frisco-football-classic-preview/2026/12/08/')
KT, BU = '2026-12-15_KennesawState-Tulsa', '2026-12-15_Buffalo-NorthTexas'

INJ = {
 KT: [dict(team='Tulsa', player='Baylor Hayes', pos='QB', status='OUT', missed='0 games missed; entering the transfer portal, will not play the bowl', note='Season starter (315 of 380 Tulsa pass attempts). Dexter Williams II starts (confirmed by coach Tre Lamb).', source=PE_K[0]),
      dict(team='Tulsa', player='Tyson Williams', pos='CB', status='QUESTIONABLE', missed='0 games missed; announced he is entering the portal (window opens Jan 4)', note='One of two Tulsa starting cornerbacks in the portal per VSiN; bowl status unclear.', source=PE_K[0]),
      dict(team='Kennesaw State', player='Rickie Collins', pos='QB', status='QUESTIONABLE', missed='Missed the last 3 games (undisclosed injury)', note='Former starter (Syracuse transfer). Landon Varnes started 4 of the last 5 games and is expected to start.', source=PE_K[0])],
 BU: [dict(team='North Texas', player='Tayven Jackson', pos='QB', status='OUT', missed='Missed the last 4 games (collarbone, Nov 14)', note='Season starter (3,005 pass yards, 23 TD, 6 INT). WR James Tyre has started at QB since; coach Neal Brown has not ruled out a return, not confirmed.', source=VS_U[0]),
      dict(team='North Texas', player='Chris Jimerson', pos='', status='QUESTIONABLE', missed='Listed hurt (VSiN Dec 13)', note='Injury and games missed not reported.', source=VS_U[0]),
      dict(team='North Texas', player='Chaston Ditta', pos='', status='QUESTIONABLE', missed='Listed hurt (VSiN Dec 13)', note='Injury and games missed not reported.', source=VS_U[0]),
      dict(team='Buffalo', player='Messiah Burch', pos='RB', status='QUESTIONABLE', missed='0 games missed; ankle, was in a walking boot', note='1,460 rush yards, 11 TD; 11 carries for 20 yards in the MAC title game Dec 5. May be limited or out.', source=VS_U[0])],
}
NEWS = {
 KT: [dict(kind='injury', team='Tulsa', text='Starting QB Baylor Hayes is entering the transfer portal and will not play; Dexter Williams II, a former Kennesaw State QB, starts (Tre Lamb).', source=PE_K[0], url=PE_K[1]),
      dict(kind='news', team='Tulsa', text='Two Tulsa starting cornerbacks are in the transfer portal; Kennesaw State is mostly intact.', source=VS_K[0], url=VS_K[1]),
      dict(kind='injury', team='Kennesaw State', text='QB Rickie Collins missed the last three games and is questionable; Landon Varnes started four of the last five.', source=PE_K[0], url=PE_K[1])],
 BU: [dict(kind='injury', team='North Texas', text='QB Tayven Jackson (collarbone) has not played since mid November; WR James Tyre is the emergency starter with two starts. DC Matt Powledge is leaving for Sam Houston but coaches the bowl.', source=VS_U[0], url=VS_U[1]),
      dict(kind='injury', team='Buffalo', text='RB Messiah Burch (1,460 yards) has an ankle injury and was in a walking boot; he may be limited or unavailable.', source=VS_U[0], url=VS_U[1])],
}
QBS = {
 KT: dict(away=dict(name='Landon Varnes', depth='QB1', status='Expected', note='Started 4 of the last 5 games while Rickie Collins (questionable, missed the last 3) was out. Kennesaw State won all five.', source=PE_K[0]),
          home=dict(name='Dexter Williams II', depth='QB2', status='Confirmed', note="Season starter Baylor Hayes (315 of 380 pass attempts) is entering the portal and will not play; coach Tre Lamb named Dexter Williams II, a graduate transfer who previously played at Kennesaw State. He has not led a Tulsa game this season.", source=PE_K[0], season_qb1='Baylor Hayes')),
 BU: dict(away=dict(name='Jason Wright', depth='QB1', status='Expected', note='Season starter: 1,820 pass yards, 13 TD, 7 INT, 47.4% completions, plus 5 rushing TD. 11 of 28 for 187 in the MAC title loss.', source=GH_U[0]),
          home=dict(name='James Tyre', depth='QB2', status='Expected', note='A 5-foot-8 receiver playing emergency quarterback since Tayven Jackson broke his collarbone (Nov 14). Two starts: 10 of 17 for 149 and 18 carries for 109 in the 39-38 loss at UTSA (Dec 5). Season: 334 pass yards, 3 TD, 1 INT; 218 rush yards.', source=VS_U[0], season_qb1='Tayven Jackson')),
}
MOVE = {
 KT: dict(spread="Tulsa was Tulsa -7 at the Odds API first read (Dec 11; Action Network book 30 open -7.5) and fell to -6 by Dec 14, after the news that QB Baylor Hayes is entering the portal and Dexter Williams II starts (PredictEm). The overnight drop from -6 to -4 (Dec 14 to Dec 15) has no new news in a web search (VSiN, PredictEm, oddspedia); two Tulsa starting cornerbacks are in the portal (VSiN, Dec 13).",
          total="Total opened 54.5 at Action Network and has held at 53.5 in every Odds API read since Dec 11, the small drop tied to Tulsa losing its starting QB; the kickoff forecast is cold (41F) with gusts to 20 mph."),
 BU: dict(spread="North Texas opened -8.5 (Action Network book 30, confirmed by a Dec 7 expert pick at -8.5) and was -11.5 by the Odds API first read Dec 11, -12.5 this morning and -13.5 at 6:13 PM. No North Texas news explains it: QB Tayven Jackson was already out, and the only new availability item is Buffalo RB Messiah Burch's ankle (walking boot, VSiN Dec 13).",
          total="Total opened 54.5 at Action Network and was 57.5 by Dec 11, 56.5 now; the game is indoors, and North Texas scores 38.7 a game while allowing 29.8."),
}
STORY = {
 KT: dict(
  side=("Our model makes Tulsa an 8.3 point favorite on a neutral field (ratings only: Tulsa #53, Kennesaw State #97), against a market that has dropped from Tulsa -7 to -4. "
        "That gap is mostly the quarterback: the model rating is built on Baylor Hayes' season, and Tulsa now starts Dexter Williams II, who has not led a game for Tulsa this year, behind a secondary that may be missing two starting corners to the portal. "
        "Tulsa (7-5) scores 33.3 a game (24th) and allows 22.3 (45th), but its run defense ranks 108th (176.6 allowed), which suits a Kennesaw State team that is 5-0 in its last five behind Landon Varnes. "
        "Kennesaw State (6-6) scores 26.8 and allows 25.4, both 76th, and its pass defense ranks 104th, so Tulsa's passing game would be the edge with Hayes; with Williams it is the question mark."),
  total=("The total has sat at 53.5 since Dec 11. Tulsa's last three games averaged 55 total points and Kennesaw State's 52.7. "
         "The kickoff forecast in Montgomery is 41F with 7 mph sustained wind and gusts to 20 (effective 12 mph), which takes 1.5 points off the model total (A110). "
         "Tulsa without its starting QB and two portal corners pulls in opposite directions: less Tulsa passing, but a thinner Tulsa secondary against Varnes.")),
 BU: dict(
  side=("Our model makes North Texas a 6.3 point favorite on a neutral field (ratings only; North Texas #54, Buffalo #89), against a market at North Texas -13.5 that opened -8.5. "
        "The Dec 13 preview showed North Texas -2.1 because the model gave the listed home team a 4.2 point home edge at a neutral site and had Buffalo listed home (B318, fixed Dec 15). "
        "North Texas (8-5) scores 38.7 a game (7th) and passes for 288 (11th), but most of that came with Tayven Jackson; with WR James Tyre at QB the offense leans on Jahiem White (1,453 rush yards) and Tyre's legs (109 rush yards at UTSA). "
        "Buffalo (9-4, MAC runner up after a 17-16 loss to Toledo) passes for 159 a game (127th) and relies on Messiah Burch, who is nursing an ankle injury; its defense allows 22.2 (43rd) while North Texas allows 29.8 (113th)."),
  total=("The total moved from 54.5 to 56.5 indoors at the Ford Center. North Texas games average 68.5 points on its season numbers (38.7 for, 29.8 against), but Buffalo's last three games totaled 40 a game and Buffalo throws for 159 a game. "
         "North Texas' last three averaged 53.3 total points, all with James Tyre or a limited Jackson. A Buffalo team without a healthy Messiah Burch has the slowest offense on the field.")),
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
