"""Dec 5 after post05: team totals from the Odds API read, DAL@SEA line source, SF QB source (one source), Dec 4 line_history source restored."""
import json, glob, os
os.chdir('/home/claude/season/nfl/dec06r2')
TT = json.load(open('team_totals.json'))
for f in glob.glob('out/games/*.json'):
    g = json.load(open(f)); k = f"{g['away']['code']}@{g['home']['code']}"
    if k in TT['games']:
        t = TT['games'][k]; g['lines']['team_totals'] = {'away': t['away'], 'home': t['home'], 'source': 'Odds API median of books, 8:09 AM Phoenix Dec 6'}
    if k == 'DAL@SEA':
        g['lines']['read_at'] = '7:13 AM Dec 6 (open read)'; g['lines']['book'] = 'Odds API median of books (7:13 AM Phoenix Dec 6 open read; outside the 30 hour window of the 8:09 AM read, no first half lines or team totals yet)'
        for e in g.get('line_history') or []:
            if e.get('as_of') == '2026-12-06': e['source'] = 'Odds API median of books (7:13 AM Phoenix Dec 6 open read)'
    if k == 'SF@NYG':
        g['qbs']['away'] = dict(name='Brock Purdy', depth='QB1', status='Confirmed', note='Joined the team in New Jersey Saturday after missing the flight for personal reasons; no injury designation. Mac Jones (ankle, Questionable) backs up.', source='ESPN injury feed citing Mike Garafolo (NFL Network) and Dianna Russini, Dec 6')
    if k == 'DET@ATL':
        q = g['qbs']['home']; q['status'] = 'Expected'; q['note'] = 'Back, Questionable; expected to play barring a surprise. Andy Dalton starts if he cannot.'; q['source'] = 'ESPN injury feed (Jeremy Fowler, ESPN), Dec 6'
    if k == 'LAC@TB':
        q = g['qbs']['away']; q['status'] = 'Expected'; q['source'] = 'ESPN injury feed (Adam Schefter, ESPN), Dec 5'
    json.dump(g, open(f, 'w'), ensure_ascii=False)
print('post05b done')
