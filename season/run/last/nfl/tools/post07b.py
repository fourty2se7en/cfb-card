"""Dec 7 after post07: team totals from the Odds API 18:47 UTC read; QB entries from the final Week 13 reports."""
import json, glob, os
os.chdir('/home/claude/season/nfl/dec07')
TT = json.load(open('team_totals.json'))
for f in glob.glob('out/games/*.json'):
    g = json.load(open(f)); k = f"{g['away']['code']}@{g['home']['code']}"
    if k in TT['games']:
        t = TT['games'][k]; g['lines']['team_totals'] = {'away': t['away'], 'home': t['home'], 'source': 'Odds API median of books, 11:47 AM Phoenix Dec 7'}
    if k == 'DAL@SEA':
        g['qbs'] = {'away': dict(name='Dak Prescott', depth='QB1', status='Confirmed', note='No injury designation on the final Week 13 report; season starter.', source='Cowboys official site (Tommy Yarrish) via ESPN injury feed, Dec 6'),
                    'home': dict(name='Sam Darnold', depth='QB1', status='Confirmed', note='No injury designation on the final Week 13 report; Mike Macdonald kept him as the starter Nov 30. Drew Lock on IR (elbow), Jalen Milroe QB2, Nick Mullens signed Dec 2.', source='Seahawks official site (John Boyle) via ESPN injury feed Dec 6; FOX 13 Nov 30')}
    json.dump(g, open(f, 'w'), ensure_ascii=False)
print('post07b done')
