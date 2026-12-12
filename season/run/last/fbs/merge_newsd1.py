import json, glob
from pathlib import Path
W = Path('/home/claude/season/fbs/dec01p')
TONEY = 'Miami star receiver Malachi Toney "is a go" for the ACC championship after missing the last four games with an ankle sprain (ESPN news, Nov 30).'
OV = {
 ('2026-12-05_WakeForest-Miami', 'spread'): "The spread moved from Wake Forest +2.5 (Action Network book 30 open) to +3 this morning and +3.5 tonight at DraftKings. The news that explains it: " + TONEY + " Miami has 76% of the spread money on 62% of the bets, and sharp action and PRO systems are on Miami on the spread report.",
 ('2026-12-05_WakeForest-Miami', 'total'): "The total opened 53.5 (Action Network book 30 open) and 56.5 at DraftKings (first open on ESPN), rose to 58.5 this morning and is 57.5 tonight. The rise came with Miami getting its top receiver back: " + TONEY + " Both offenses rank near the top of FBS in scoring (Wake Forest 43.3 a game, 1st; Miami 42.8, 3rd). The Over has 58% of the money on 37% of the bets with sharp action and big money on the total report; the half point drop tonight came with no news found.",
 ('2026-12-04_NorthDakotaState-NewMexico', 'total'): "The total moved from 41.5 to 39.5. No injury or quarterback news was found. ESPN reported Nov 30 that TCU is targeting New Mexico coach Jason Eck after firing Sonny Dykes; no line move followed that report tonight. The Over has 68% of the bets and 59% of the money, so the bigger bets lean Under, with sharp action on the Under.",
}
REM = {
 '2026-12-04_LouisianaTech-GeorgiaSouthern': "Rematch: Georgia Southern beat Louisiana Tech 41-3 at the same stadium on Nov 28, six days earlier.",
 '2026-12-04_SanDiegoState-BoiseState': "Rematch: San Diego State won 22-20 at Boise State on Nov 22.",
 '2026-12-04_NorthDakotaState-NewMexico': "Rematch: New Mexico beat North Dakota State 21-16 in Albuquerque on Oct 24.",
 '2026-12-05_WakeForest-Miami': "Rematch: Miami won 33-20 at Wake Forest on Sept 18. This one is at a neutral site (Bank of America Stadium, Charlotte).",
 '2026-12-05_Toledo-Buffalo': "Rematch: Buffalo won 23-8 at Toledo on Oct 10.",
 '2026-12-05_NorthTexas-UTSA': "Rematch: UTSA beat North Texas 35-16 at the Alamodome on Nov 15, where this game is played.",
}
B214 = {
 '2026-12-05_Texas-Georgia': "Opener check (B214): Action Network book 30 opened Georgia -7.5, the DraftKings first open on ESPN was Georgia -9.5 and DraftKings is still -9.5. No line move rule fit, so no pick depends on the stale open.",
 '2026-12-05_Indiana-UCLA': "Opener check (B214): Action Network book 30 opened Indiana -13.5, the DraftKings first open on ESPN was Indiana -11.5; DraftKings is now Indiana -13.5. No line move rule fit.",
 '2026-12-05_Toledo-Buffalo': "Opener check (B214): Action Network book 30 opened Toledo -7.5, the DraftKings first open on ESPN was Toledo -6; DraftKings is now Toledo -7.5. No line move rule fit.",
 '2026-12-05_WakeForest-Miami': "Opener check (B214): Action Network book 30 opened the total at 53.5, the DraftKings first open on ESPN was 56.5. The Over would-be fit rests on sharp action and money vs tickets, not on the move.",
}
QBN = {
 ('2026-12-04_NorthDakotaState-NewMexico', 'away'): "Preston Brown threw all 23 North Dakota State passes at San José State on Nov 27; season starter Nathan Hayes (271 of 305 team attempts) did not throw a pass. No report on Hayes' status was found in a web search this morning, so Brown is listed as the expected starter until a team or conference report says otherwise.",
 ('2026-12-04_NorthDakotaState-NewMexico', 'home'): "Luke Moga has started New Mexico's last games since the Nov 21 Wyoming game. Coach Jason Eck said on Nov 18 the Lobos might change quarterbacks if the play did not improve (Albuquerque Journal); Toa Fa'avae was not reported injured. Moga went 19 of 26 for 248 yards on Nov 27 (ESPN box score).",
 ('2026-12-05_NorthTexas-UTSA', 'away'): "James Tyre led North Texas' passing on Nov 28 (9 of 10, 122 yards); North Texas lost Tayven Jackson on Nov 15 and Chris Jimerson Jr. led the Nov 21 game (ESPN box scores; Nov 28 run notes). Tyre is the expected starter.",
}
n = 0
for f in sorted(glob.glob(str(W / 'news/*.json'))):
    d = json.load(open(f)); gp = W / 'out/games' / Path(f).name; g = json.load(open(gp))
    g['news'] = d['news'][:8]
    g['move_why'] = {k: OV.get((d['id'], k), s) for k, s in d['move_why'].items()}
    n += 1
    json.dump(g, open(gp, 'w'), ensure_ascii=False, indent=1)
for gp in sorted((W / 'out/games').glob('*.json')):
    g = json.load(open(gp)); gid = gp.stem
    if gid in REM: g['notes'].append(REM[gid]); g['picks']['side']['analysis'] = REM[gid] + ' ' + g['picks']['side'].get('analysis', '')
    if gid in B214: g['notes'].append(B214[gid])
    if g.get('weather_note'): g['notes'].append('Weather: ' + g['weather_note'])
    elif g.get('weather'): g['notes'].append('Weather: ' + g['weather'] + '.')
    for (i, side), note in QBN.items():
        if i != gid: continue
        q = g['qbs'][side]; q['note'] = note; q['source'] = (q.get('source') or '') + '; web search Nov 30 (rechecked 9:40 PM, no new report)'
    g['backup_qb'] = [f"{(g['away'] if s=='away' else g['home'])['short']}: {g['qbs'][s]['name']} ({g['qbs'][s]['depth']}). {g['qbs'][s]['note']}" for s in ('away', 'home') if g['qbs'][s].get('depth') == 'QB2']
    if gid == '2026-12-04_NorthDakotaState-NewMexico':
        g['model'] = dict(note='Model number not shown: the repo power ratings still rate North Dakota State on an FCS scale (rating -21.5, SP+ +10.8), so the model spread (New Mexico by 30) is not usable. List B fix.')
        sa = g['picks']['side']['analysis']; import re
        g['picks']['side']['analysis'] = re.sub(r'Our model makes New Mexico a [\d.]+ point favorite against the line \(North Dakota State \+7\)\. ', '', sa)
        ta = g['picks']['total']['analysis']; g['picks']['total']['analysis'] = re.sub(r'; our model projects [\d.]+\.', '.', ta)
    json.dump(g, open(gp, 'w'), ensure_ascii=False, indent=1)
# preview docs: NDSU total doc, strip model projection
for f in (W / 'out/preview').glob('*NorthDakotaState-NewMexico*.json'):
    d = json.load(open(f)); d.pop('model', None); json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
EXTRA = {
 '2026-12-05_WakeForest-Miami': "News Nov 30 (ESPN): " + TONEY,
 '2026-12-04_NorthDakotaState-NewMexico': "News Nov 30 (ESPN, Pete Thamel): TCU is targeting New Mexico coach Jason Eck for its head coaching job after firing Sonny Dykes. Eck is still coaching the Lobos in this game as of the report.",
}
for gp in sorted((W / 'out/games').glob('*.json')):
    g = json.load(open(gp)); gid = gp.stem
    if gid in EXTRA: g['notes'].append(EXTRA[gid])
    if gid == '2026-12-05_WakeForest-Miami':
        g['injuries'] = [dict(team='Miami', player='Malachi Toney', pos='WR', status='Available', note='Returns after missing the last four games with an ankle sprain; "is a go" for the ACC championship.', source='ESPN news Nov 30')]
        g['model']['adjustments_note'] = 'Malachi Toney returns for Miami (ESPN news Nov 30). He missed the last four games, so Miami season and recent numbers undercount him; the cfb-card model number is not adjusted for his return. ' + g['model'].get('adjustments_note', '')
        g['picks']['side']['analysis'] = TONEY + ' ' + g['picks']['side'].get('analysis', '')
    if gid == '2026-12-04_NorthDakotaState-NewMexico':
        g['picks']['side']['analysis'] = g['picks']['side'].get('analysis', '') + ' TCU is targeting New Mexico coach Jason Eck (ESPN, Nov 30); a coaching search can be a distraction in a title week, though nothing says Eck will miss this game.'
    if gid == '2026-12-04_JacksonvilleState-Liberty' and g.get('rain_impact'):
        g['rain_note'] = 'Forecast 76% chance of rain at kickoff in Lynchburg with light amounts (0.0 inches an hour) and almost no wind; this is a 4 day out forecast and can change.'
        g['picks']['total']['analysis'] = g['picks']['total'].get('analysis', '') + ' The rain chance is high but the amounts are light and the wind is calm, so the effect on the passing game should be small; it leans slightly against the Over 51.5 would-be fit and against passing and receiving props. Recheck on game day.'
    json.dump(g, open(gp, 'w'), ensure_ascii=False, indent=1)
for f in (W / 'out/preview').glob('*WakeForest-Miami_ml.json'):
    d = json.load(open(f)); d['summary']['for'] += ' ' + TONEY; json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
for f in (W / 'out/preview').glob('*WakeForest-Miami_total.json'):
    d = json.load(open(f)); d['summary']['for'] += ' Miami gets its top receiver back: ' + TONEY; json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
for f in (W / 'out/preview').glob('*JacksonvilleState-Liberty_total.json'):
    d = json.load(open(f)); d['summary']['against'] = (d['summary']['against'].replace('Nothing notable.', '') + ' Forecast 76% rain at kickoff (light amounts, 4 days out), which can slow the passing game.').strip(); json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
print('merged', n)
