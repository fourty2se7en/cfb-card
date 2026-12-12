"""Dec 4: merge news/move_why into game docs, QB notes from web search, move_why rewrites for big moves."""
import json, glob
from pathlib import Path
W = Path('/home/claude/season/fbs/dec04'); OUT = W / 'out'
SRCW = 'web search Dec 4'
QBN = {
 ('2026-12-04_TexasTech-Utah', 'away'): dict(name='Thomas Castellanos', depth='QB1', status='Confirmed', note="Thomas Castellanos is Texas Tech's starter: coach Joey McGuire benched Will Hammond (back from an ACL tear) after the 37-24 loss at Cincinnati, and Castellanos has started the last 5 games (5-0, about 41 points a game). Not an injury change. Hammond is the backup.", source='Deseret News Nov 30 (looking ahead to the Big 12 title game); ESPN box scores (repo)'),
 ('2026-12-04_NorthDakotaState-NewMexico', 'home'): dict(name='Luke Moga', depth='QB1', status='Confirmed', note="Luke Moga (junior, Oregon transfer) is New Mexico's starter: Jack Layne is out for the season, Toa Fa'avae started after that and was benched for Moga, who is 2-0 as the starter (22 of 40 Nov 20, 19 of 26 Nov 27).", source='SI betting preview Dec 1; ESPN box scores (repo)', season_qb1="Toa Fa'avae"),
 ('2026-12-04_NorthDakotaState-NewMexico', 'away'): dict(name='Preston Brown', depth='QB2', status='Questionable', note="Season starter Nathan Hayes (three Mountain West offensive player of the week awards, 15 of 23 for 247 yards and 4 TDs Nov 21) did not play Nov 27; Preston Brown started and threw for 226 yards in the 38-31 win at San José State. No reason was reported and no availability report names the Mountain West title game starter, so the NDSU starter is not confirmed. Brown has 1 start (1-0).", source='Valley News Live Nov 23 and Nov 29; ESPN box scores (repo)', season_qb1='Nathan Hayes'),
 ('2026-12-05_NorthTexas-UTSA', 'away'): dict(name='James Tyre', depth='QB2', status='Questionable', note="Tayven Jackson reportedly broke his collarbone Nov 14 at UTSA; Chris Jimerson Jr. played Nov 21, then wide receiver James Tyre moved to quarterback and won his first start 23-8 over UAB Nov 28 (9 of 10 for 122 yards, 78 rushing). Pickswise wrote Dec 4 that North Texas likely gets its starter back for this game; no official report confirms Jackson. Starter not confirmed; passing and receiving props are held.", source='Heavy Nov 29; Pickswise Dec 4; ESPN box scores (repo)', season_qb1='Tayven Jackson'),
}
MW = {
 '2026-12-04_NorthDakotaState-NewMexico': {
   'spread': "The spread moved from New Mexico -7 (Action Network open; Odds API first open -7.5 Dec 3) to -9.5. New Mexico has 59% of the money on 42% of the bets. News that fits the move: NDSU season starter Nathan Hayes did not play Nov 27 and his status for this game is unreported, while New Mexico is settled on Luke Moga (2-0). Jason Eck agreed Dec 1 to become TCU coach; no report says he will miss this game. Sources: Valley News Live Nov 29, SI Dec 1, ESPN news Dec 1.",
   'total': "The total fell from 41.5 (Action Network open; Odds API first open 39.5 Dec 3) to 38.5. Under has 51% of the money on 29% of the bets with sharp action and big money on the Under. The first meeting Oct 24 ended New Mexico 21, NDSU 16 (37 points). No injury news explains it beyond the NDSU quarterback question. Sources: Action Network sharp report, Valley News Live Oct 25."},
 '2026-12-04_SanDiegoState-BoiseState': {
   'spread': "Most of this move is the opener: Action Network's book 30 open was Boise State -14.5, but the Odds API first open on Dec 3 was -17 and SI listed -17 on Dec 1, so the market has moved only half a point to -17.5. Boise State has 74% of the money on 58% of the bets. No injury news found; San Diego State won the first meeting (Boise's only conference loss). Sources: SI Dec 1, Odds API reads."},
 '2026-12-05_NorthTexas-UTSA': {
   'spread': "The spread moved from North Texas +7.5 (open) to +5 (Odds API now; VegasInsider shows +4.5 consensus Dec 3). News that fits: Pickswise reports North Texas likely gets starting QB Tayven Jackson back from his collarbone injury, and the Mean Green won 23-8 with James Tyre at quarterback Nov 28. Sharp action is on North Texas. Sources: Pickswise Dec 4, Heavy Nov 29, VegasInsider Dec 3.",
   'total': "The total rose from 53 (open) to 57. Over has 85% of the money on 49% of the bets with sharp action and big money on the Over, and the possible return of QB Tayven Jackson would lift the North Texas offense. Sources: Action Network splits and sharp report, Pickswise Dec 4, VegasInsider Dec 3 (57.5 consensus)."},
}
for f in sorted((OUT / 'games').glob('*.json')):
    gid = f.stem; g = json.load(open(f))
    nf = W / 'news' / f'{gid}.json'
    if nf.exists():
        n = json.load(open(nf))
        g['news'] = [x for x in n.get('news', []) if x.get('headline')] or g.get('news') or []
        g['move_why'] = n.get('move_why') or {}
    g.setdefault('move_why', {})
    for k, v in MW.get(gid, {}).items(): g['move_why'][k] = v
    for side in ('away', 'home'):
        q = QBN.get((gid, side))
        if q: g['qbs'][side] = q
    g['backup_qb'] = [f"{(g['away'] if s=='away' else g['home'])['short']}: {g['qbs'][s]['name']} ({g['qbs'][s]['depth']}). {g['qbs'][s]['note']}" for s in ('away', 'home') if g['qbs'][s].get('depth') == 'QB2']
    if gid == '2026-12-04_TexasTech-Utah':
        g['notes'].append("Model injury watch cleared: Texas Tech's starter is Thomas Castellanos (coach's decision, 5 straight starts), not Will Hammond. Check the Big 12 gameday availability report about 90 minutes before kickoff.")
    json.dump(g, open(f, 'w'), ensure_ascii=False, indent=1)
# QB line in pick write-ups
ADD = {'2026-12-04_JacksonvilleState-Liberty': ('for', "Why the line moved: Liberty opened -13.5 in the Odds API median (Dec 3) and is now -11.5 while Jacksonville State has only 46% of spread tickets, so the bigger, sharper money is on the Gamecocks (sharp action tag on the Action Network report); no injury or lineup news was found for either team."),
       '2026-12-04_LouisianaTech-GeorgiaSouthern': ('for', "Why the line moved: this is a rematch of Georgia Southern's 41-3 win on Nov 28; the spread went from Georgia Southern -3 to -3.5 with the Action Network sharp tag on Georgia Southern, and Georgia Southern has 93% of moneyline money. No injury news found."),
       '2026-12-04_TexasTech-Utah': ('for', "Texas Tech is 5-0 with Thomas Castellanos starting since the coaching staff benched Will Hammond, averaging about 41 points a game in that run (Deseret News Nov 30)."),}
for d in ('picks', 'preview'):
    for f in (OUT / d).glob('*.json'):
        p = json.load(open(f)); gid = p['game_id']
        if gid in ADD and p['market'] != 'Total' and (gid != '2026-12-04_TexasTech-Utah' or 'Texas Tech' in p['pick']) and not p.get('shadow') or (gid=='2026-12-04_TexasTech-Utah' and p['market']!='Total' and 'Texas Tech' in p['pick']):
            k, s = ADD[gid]; p['summary'][k] = p['summary'][k] + ' ' + s
        if gid == '2026-12-05_NorthTexas-UTSA' and p['market'] != 'Total':
            s = "North Texas's quarterback is not confirmed: Tayven Jackson (collarbone) may return per Pickswise, otherwise James Tyre (1-0 as a starter) plays."
            if 'North Texas' in p['pick']: p['summary']['against'] += ' ' + s
        json.dump(p, open(f, 'w'), ensure_ascii=False, indent=1)
print('ok')
