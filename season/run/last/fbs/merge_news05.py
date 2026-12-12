"""Dec 5: merge news/move_why into game docs, QB notes and injuries from web search, move_why for big moves."""
import json
from pathlib import Path
W = Path('/home/claude/season/fbs/dec05'); OUT = W / 'out'
QBN = {
 ('2026-12-05_NorthTexas-UTSA', 'away'): dict(name='James Tyre', depth='QB2', status='Questionable', note="Season starter Tayven Jackson was hurt in the first meeting (UTSA 35-16, Nov 14) and missed the last games; wide receiver James Tyre started and won 23-8 over UAB Nov 28 (9 of 10 for 122 yards and a TD, 78 rushing yards and a TD). Jackson was back at practice this week and coach Neal Brown said the call rests with the medical staff and Jackson's family (VSiN Dec 4); SI wrote Dec 2 that his status remains in the air. No starter named before this run, so North Texas passing and receiving props stay held. Backups Chris Jimerson Jr. and Chaston Ditta have also been hurt.", source='VSiN Dec 4 (Adam Burke); SI Dec 2; ESPN box scores (repo)', season_qb1='Tayven Jackson'),
}
MW = {
 '2026-12-05_NorthTexas-UTSA': {
   'spread': "The spread moved from North Texas +7.5 (Action Network open; Odds API first open +6.5 Dec 3) to +4.5. News that fits: season starter Tayven Jackson was back at practice this week with his status left to the medical staff (VSiN Dec 4), and VSiN wrote that the line would show his status. Sharp action is on North Texas while UTSA has 56% of spread tickets. Sources: VSiN Dec 4, SI Dec 2, Action Network sharp report.",
   'total': "The total rose from 53 (Action Network open; Odds API first open 55 Dec 3) to 57.5. Over has 90% of the money on 77% of the bets, with sharp action and top experts on the Over; the possible return of QB Tayven Jackson (back at practice, VSiN Dec 4) would lift the North Texas offense. Sources: Action Network splits and sharp report, VSiN Dec 4."},
}
INJ = {'2026-12-05_Texas-Georgia': [
  dict(team='Georgia', player='Nate Frazier', pos='RB', status='Questionable', note='Ankle; ESPN reported Dec 4 he is a game time decision.', source='SEC availability report Dec 2 (AJC Dec 3); ESPN news Dec 4'),
  dict(team='Georgia', player='Drew Bobo', pos='C', status='Questionable', note='Back.', source='SEC availability report Dec 2 (AJC Dec 3)'),
  dict(team='Georgia', player='Landon Roldan', pos='WR', status='Questionable', note='Ankle.', source='SEC availability report Dec 2 (AJC Dec 3)'),
  dict(team='Georgia', player='Amaris Williams', pos='OLB', status='Out', note='Knee.', source='SEC availability report Dec 2 (AJC Dec 3)'),
  dict(team='Georgia', player='AJ Kruah', pos='LB', status='Out', note='Lower leg.', source='SEC availability report Dec 2 (AJC Dec 3)'),
  dict(team='Georgia', player='Kyron Jones', pos='DB', status='Out', note='Foot.', source='SEC availability report Dec 2 (AJC Dec 3)'),
  dict(team='Texas', player='Colin Simmons', pos='EDGE', status='Probable', note='Ankle; questionable on the Wednesday report, then ESPN sources said Dec 4 he is ready for a full workload.', source='SEC availability report Dec 2; ESPN news Dec 4'),
  dict(team='Texas', player='Hollywood Smothers', pos='RB', status='Out', note='Knee.', source='SEC availability report Dec 2 (EssentiallySports Dec 3)'),
  dict(team='Texas', player='Trevor Goosby', pos='OT', status='Out', note='Knee.', source='SEC availability report Dec 2 (EssentiallySports Dec 3)'),
  dict(team='Texas', player='Nick Townsend', pos='TE', status='Out', note='Knee.', source='SEC availability report Dec 2 (EssentiallySports Dec 3)'),
  dict(team='Texas', player='Kobe Black', pos='S', status='Out', note='Knee.', source='SEC availability report Dec 2 (EssentiallySports Dec 3)'),
  dict(team='Texas', player='Hero Kanu', pos='DL', status='Out', note='Arm.', source='SEC availability report Dec 2 (EssentiallySports Dec 3)'),
  dict(team='Texas', player='Brandon Baker', pos='OG', status='Questionable', note='Ankle.', source='SEC availability report Dec 2 (EssentiallySports Dec 3)'),
  dict(team='Texas', player='Andre Cojoe', pos='OT', status='Questionable', note='Ankle.', source='SEC availability report Dec 2 (EssentiallySports Dec 3)'),
]}
INJ_NOTE = {'2026-12-05_Texas-Georgia': "Injuries from the SEC's first availability report (Wednesday Dec 2) and ESPN news Dec 4; the Thursday, Friday and gameday reports were not read before this run. Texas is without offensive tackle Trevor Goosby and RB Hollywood Smothers, with two more linemen questionable, against a Georgia pass rush rated 88 of 100 on the card; Georgia's RB Nate Frazier and C Drew Bobo are game time calls."}
for f in sorted((OUT / 'games').glob('*.json')):
    gid = f.stem; g = json.load(open(f))
    nf = W / 'news05' / f'{gid}.json'
    if nf.exists():
        n = json.load(open(nf))
        g['news'] = [x for x in n.get('news', []) if x.get('text') and any(k in x['text'] for k in (g['away']['short'], g['home']['short']))] or g.get('news') or []
        g['move_why'] = n.get('move_why') or {}
    g.setdefault('move_why', {})
    for k, v in MW.get(gid, {}).items(): g['move_why'][k] = v
    for side in ('away', 'home'):
        q = QBN.get((gid, side))
        if q: g['qbs'][side] = q
    g['backup_qb'] = [f"{(g['away'] if s=='away' else g['home'])['short']}: {g['qbs'][s]['name']} ({g['qbs'][s]['depth']}). {g['qbs'][s]['note']}" for s in ('away', 'home') if g['qbs'][s].get('depth') == 'QB2']
    if gid in INJ:
        g['injuries'] = INJ[gid]; g['notes'].append(INJ_NOTE[gid])
        g.setdefault('model', {})['adjustments_note'] = INJ_NOTE[gid] + ' The cfb-card model number is not adjusted for these absences.'
    json.dump(g, open(f, 'w'), ensure_ascii=False, indent=1)
for f in (OUT / 'picks').glob('*.json'):
    p = json.load(open(f)); gid = p['game_id']
    if gid == '2026-12-05_NorthTexas-UTSA' and p['market'] != 'Total' and 'North Texas' in p['pick']:
        p['summary']['for'] += " Why the line moved: North Texas went from +7.5 to +4.5 against 56% of spread tickets on UTSA, with sharp action on the Mean Green; season starter Tayven Jackson was back at practice this week (VSiN Dec 4)."
        p['summary']['against'] = p['summary']['against'].replace(' North Texas starts James Tyre (QB2).', '') + " North Texas has not named its quarterback: Tayven Jackson (hurt Nov 14) was back at practice, otherwise wide receiver James Tyre makes his second start (1-0, 23-8 over UAB). UTSA beat North Texas 35-16 at the Alamodome on Nov 14."
    if gid == '2026-12-05_NorthTexas-UTSA' and p['market'] == 'Total':
        p['summary']['for'] += " Why the total moved: 53 to 57.5 with 90% of the money on the Over and the chance North Texas gets QB Tayven Jackson back (VSiN Dec 4)."
    if gid == '2026-12-05_Texas-Georgia' and p['market'] == 'Total':
        p['summary']['for'] += " Texas plays without offensive tackle Trevor Goosby, RB Hollywood Smothers and TE Nick Townsend (SEC availability report Dec 2), and both defenses rank top 10 in points allowed."
    json.dump(p, open(f, 'w'), ensure_ascii=False, indent=1)
print('ok')
