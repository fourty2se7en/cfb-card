import json, glob, re
from pathlib import Path
W = Path('/home/claude/season/fbs/dec02')
TONEY = 'Miami star receiver Malachi Toney "is a go" for the ACC championship after missing four games with an ankle sprain (ESPN news, Nov 30).'
ECK = 'ESPN reported Dec 1 that New Mexico coach Jason Eck reached a deal to become TCU head coach, replacing the fired Sonny Dykes. No report found on whether Eck coaches the Lobos in this game (web search Dec 2); Pickswise calls him the outgoing coach.'
OV = {
 ('2026-12-05_WakeForest-Miami', 'spread'): "The spread moved from Wake Forest +2.5 (Action Network book 30 open) to +3 Nov 30 and +3.5 since (DraftKings). The news that explains it: " + TONEY + " Miami has 74% of the spread money on 57% of the bets, with big money and PRO systems on Miami on the spread report.",
 ('2026-12-05_WakeForest-Miami', 'total'): "The total opened 53.5 at Action Network book 30 but 56.5 at DraftKings (first open on ESPN), so most of the 3 point move is the stale book 30 open (B214). DraftKings went 56.5 to 58.5 on Nov 30 after the news that Miami gets its top receiver back (" + TONEY + ") and is back to 56.5 today. The Over has 58% of the money on 40% of the bets, with big money on the Over; no news found for today's drop.",
 ('2026-12-05_Texas-Georgia', 'spread'): "Most of this move is the opener source: Action Network book 30 opened Georgia -7.5, but DraftKings opened Georgia -9.5 (ESPN first open) and is still -9.5 (B214). Georgia has 84% of the spread money on 59% of the bets, with big money and PRO systems on Georgia and sharp action on Texas. No injury news found (web search Dec 2; the SEC availability reports start Wednesday night).",
 ('2026-12-04_NorthDakotaState-NewMexico', 'total'): "The total moved from 41.5 (Action Network book 30 open; DraftKings first open 43.5) to 39.5. No injury or quarterback news was found. " + ECK + " The Under has 51% of the money on 32% of the bets, with sharp action and big money on the Under.",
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
 '2026-12-05_UCLA-Indiana': "Opener check (B214): Action Network book 30 opened Indiana -13.5, the DraftKings first open on ESPN was Indiana -11.5; DraftKings is now Indiana -14. The UCLA +14 would-be fit rests on last season, not on the move.",
 '2026-12-05_Toledo-Buffalo': "Opener check (B214): Action Network book 30 opened Toledo -7.5, the DraftKings first open on ESPN was Toledo -6; DraftKings is now Toledo -7.5. No line move rule fit.",
 '2026-12-05_WakeForest-Miami': "Opener check (B214): Action Network book 30 opened the total at 53.5, the DraftKings first open on ESPN was 56.5. The Over fit rests on big money and money vs tickets, not on the move.",
}
QBN = {
 ('2026-12-04_NorthDakotaState-NewMexico', 'away'): "Preston Brown threw all 23 North Dakota State passes at San José State on Nov 27; season starter Nathan Hayes (271 of 305 team attempts) did not throw a pass. No report on Hayes' status was found in web searches Nov 30 and Dec 2, so Brown is listed as the expected starter until a team or conference report says otherwise.",
 ('2026-12-04_NorthDakotaState-NewMexico', 'home'): "Luke Moga has started New Mexico's games since the Nov 21 Wyoming game. Coach Jason Eck said Nov 18 the Lobos might change quarterbacks if the play did not improve (Albuquerque Journal); Toa Fa'avae was not reported injured. Moga went 19 of 26 for 248 yards on Nov 27 (ESPN box score).",
 ('2026-12-05_NorthTexas-UTSA', 'away'): "James Tyre led North Texas' passing on Nov 28 (9 of 10, 122 yards); North Texas lost Tayven Jackson on Nov 15 and Chris Jimerson Jr. led the Nov 21 game (ESPN box scores). Tyre is the expected starter; no new report found Dec 2.",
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
        q = g['qbs'][side]; q['note'] = note; q['source'] = (q.get('source') or '') + '; web search Nov 30 and Dec 2 (no new report)'
    g['backup_qb'] = [f"{(g['away'] if s=='away' else g['home'])['short']}: {g['qbs'][s]['name']} ({g['qbs'][s]['depth']}). {g['qbs'][s]['note']}" for s in ('away', 'home') if g['qbs'][s].get('depth') == 'QB2']
    if gid == '2026-12-04_NorthDakotaState-NewMexico':
        g['model'] = dict(note='Model number not shown: the repo power ratings still rate North Dakota State on an FCS scale, so the model spread (New Mexico by 30) and total (47.3) are not usable. List B fix.')
        sa = g['picks']['side']['analysis']
        g['picks']['side']['analysis'] = re.sub(r'Our model makes New Mexico a [\d.]+ point favorite against the line \(North Dakota State \+7\)\. ', '', sa)
        ta = g['picks']['total']['analysis']; g['picks']['total']['analysis'] = re.sub(r'; our model projects [\d.]+\.', '.', ta)
    json.dump(g, open(gp, 'w'), ensure_ascii=False, indent=1)
for f in (W / 'out/preview').glob('*NorthDakotaState-NewMexico*.json'):
    d = json.load(open(f)); d.pop('model', None)
    for k in ('for', 'against'): d['summary'][k] = re.sub(r'Our model projects [\d.]+ total points against [\d.]+\. ?', '', d['summary'][k]).strip() or 'Nothing notable.'
    d['summary']['against'] = (d['summary']['against'].replace('Nothing notable.', '') + ' ' + ECK).strip()
    json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
EXTRA = {
 '2026-12-05_WakeForest-Miami': "News Nov 30 (ESPN): " + TONEY,
 '2026-12-04_NorthDakotaState-NewMexico': "News (ESPN, Dec 1): " + ECK,
 '2026-12-05_UCLA-Indiana': "News (ESPN, Dec 1 and 2): Indiana moved back into the CFP top 12 at No. 11; UCLA signed coach Bob Chesney to a new six year deal after its first 10 win regular season since 1998. Action Network, ESPN and CFBD now list UCLA as the away team (Indiana home) at Lucas Oil Stadium, a neutral site; the Dec 1 preview listed it as Indiana @ UCLA (game doc 2026-12-05_Indiana-UCLA, replaced by this one).",
 '2026-12-04_SanDiegoState-BoiseState': "Weather: 38°F with wind 12 mph and gusts near 30 mph at kickoff in Boise (Open-Meteo, Dec 2), which can slow passing and kicking.",
}
for gp in sorted((W / 'out/games').glob('*.json')):
    g = json.load(open(gp)); gid = gp.stem
    if gid in EXTRA: g['notes'].append(EXTRA[gid])
    if gid == '2026-12-05_WakeForest-Miami':
        g['injuries'] = [dict(team='Miami', player='Malachi Toney', pos='WR', status='Available', note='Returns after missing four games with an ankle sprain; "is a go" for the ACC championship.', source='ESPN news Nov 30')]
        g['model']['adjustments_note'] = 'Malachi Toney returns for Miami (ESPN news Nov 30). He missed four games, so Miami season and recent numbers undercount him; the cfb-card model number is not adjusted for his return. ' + g['model'].get('adjustments_note', '')
        g['picks']['side']['analysis'] = TONEY + ' ' + g['picks']['side'].get('analysis', '')
    if gid == '2026-12-04_NorthDakotaState-NewMexico':
        g['picks']['side']['analysis'] = g['picks']['side'].get('analysis', '') + ' ' + ECK + ' A coach leaving in a title week can be a distraction.'
    if gid == '2026-12-05_UCLA-Indiana':
        g['renamed_from'] = '2026-12-05_Indiana-UCLA'
    if gid == '2026-12-04_SanDiegoState-BoiseState':
        g['picks']['total']['analysis'] = g['picks']['total'].get('analysis', '') + ' Cold and gusty (38°F, gusts near 30 mph) at kickoff, which leans toward the Under.'
    if gid == '2026-12-04_JacksonvilleState-Liberty' and g.get('rain_impact'):
        g['rain_note'] = 'Forecast 87% chance of rain at kickoff in Lynchburg with light amounts (0.0 inches an hour) and almost no wind (4 mph); a 2 day out forecast.'
        g['picks']['total']['analysis'] = g['picks']['total'].get('analysis', '') + ' Rain is likely but light with calm wind, so the effect on the passing game should be small; it leans slightly against the Over 50.5 would-be fit and against passing and receiving props. Recheck on game day.'
    json.dump(g, open(gp, 'w'), ensure_ascii=False, indent=1)
for f in (W / 'out/preview').glob('*WakeForest-Miami_ml.json'):
    d = json.load(open(f)); d['summary']['for'] += ' ' + TONEY; json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
for f in (W / 'out/preview').glob('*WakeForest-Miami_total.json'):
    d = json.load(open(f)); d['summary']['for'] += ' Miami gets its top receiver back: ' + TONEY; json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
for f in (W / 'out/preview').glob('*JacksonvilleState-Liberty_total.json'):
    d = json.load(open(f)); d['summary']['against'] = (d['summary']['against'].replace('Nothing notable.', '') + ' Forecast 87% rain at kickoff (light amounts, calm wind), which can slow the passing game.').strip(); json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
for f in (W / 'out/preview').glob('*SanDiegoState-BoiseState_total.json'):
    d = json.load(open(f)); d['summary']['for'] += ' Kickoff forecast 38°F with gusts near 30 mph in Boise.'; json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
print('merged', n)
