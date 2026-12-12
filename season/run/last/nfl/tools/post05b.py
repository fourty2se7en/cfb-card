"""Dec 5 after post05: team totals from the Odds API read, DAL@SEA line source, SF QB source (one source), Dec 4 line_history source restored."""
import json, glob, os
os.chdir('/home/claude/season/nfl/dec05')
TT = json.load(open('team_totals.json'))
for f in glob.glob('out/games/*.json'):
    g = json.load(open(f)); k = f"{g['away']['code']}@{g['home']['code']}"
    if k in TT['games']:
        t = TT['games'][k]; g['lines']['team_totals'] = {'away': t['away'], 'home': t['home'], 'source': 'Odds API median of books, 1:30 PM Phoenix Dec 5'}
    if k == 'DAL@SEA':
        g['lines']['read_at'] = '7:13 AM Dec 5'; g['lines']['book'] = 'Odds API median of books (7:13 AM Dec 5 read; the game is outside the 30 hour window of the 1:30 PM read, no first half lines or team totals yet)'
        for e in g.get('line_history') or []:
            if e.get('as_of') == '2026-12-05': e['source'] = 'Odds API median of books (7:13 AM Phoenix Dec 5 read)'
    if k == 'SF@NYG':
        g['qbs']['away']['source'] = 'ESPN injury feed citing Matt Barrows, The Athletic (Dec 4 evening): one source, decision about 90 minutes before kickoff'
    if k == 'DET@ATL':
        q = g['qbs']['home']; q['status'] = 'Questionable'; q['source'] = 'ESPN injury feed (Marc Raimondi, ESPN) and Falcons official site (Tori McElhaney), Dec 4'
    json.dump(g, open(f, 'w'), ensure_ascii=False)
print('post05b done')
