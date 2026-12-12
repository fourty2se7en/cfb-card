import json, gzip
from pathlib import Path
W = Path('/home/claude/season/fbs/dec07'); G_ID = '2026-12-12_Navy-Army'
f = W / f'out/games/{G_ID}.json'; pf = W / f'out/preview/2026-12-07_{G_ID}_total.json'
g = json.load(open(f)); p = json.load(open(pf)); nw = json.load(open(W / f'news07/{G_ID}.json'))
wx = json.load(gzip.open('/home/claude/cfb-card/season/data/espn/fbs/2026-12-12/weather.json.gz'))['401862844']
eff = max(wx['wind_mph'], 0.6 * wx['gust_mph'])
g['news'] = nw['news']
g['move_why'] = dict(
  spread="The Odds API median has not been re-read since Dec 5 (Army -1); its pulls only read games inside 30 hours. Across the market the line has slid toward Navy: Action Network consensus went from Army -1.5 (Dec 6) to Army +0.5 (Dec 7, book open Navy -0.5) while Army holds 76% of spread tickets and 84% of the money, and the Action Network sharp report lights sharp action on Navy. That is a reverse line move driven by sharp money on Navy, not news: no injury, quarterback or coaching news was found for either team (ESPN news feed Dec 7, web search Dec 7). ESPN DraftKings still shows Army -1.5.",
  total="The total opened 39.5 and has dropped to 38 (Odds API median, Dec 5) and 37.5 (Action Network consensus and ESPN DraftKings, Dec 7) while 76%% of tickets and 68%% of the money are on the Over. The Action Network sharp report lights sharp action and PRO systems on the Under, so the drop follows sharp money against the public. The kickoff forecast adds gusts to %d mph (effective wind %.0f mph), which also points to fewer points; no injury news was found." % (round(wx['gust_mph']), eff))
wtxt = f"{wx['temp_f']:.0f}°F, wind {wx['wind_mph']:.0f} mph gusting to {wx['gust_mph']:.0f} (effective wind {eff:.0f} mph), rain {wx['rain_pct']}% (ESPN Open-Meteo kickoff forecast, repo pull 11:43 AM Phoenix Dec 7)"
g['weather'] = wtxt
g['weather_adj'] = dict(points=-1.5, rule='A110: wind 10+ -1.5, 15+ -3, 20+ -5 (effective wind = max of sustained and 60% of gusts); rain 40%+ -1',
                        detail=f"Effective wind {eff:.1f} mph (60% of {wx['gust_mph']:.1f} mph gusts) is in the 10 to 15 band: -1.5 on the model total (50.8 to 49.3). Rain 0%: no rain points.")
g['model']['our_total'] = '49.3'; g['model']['weather_adj'] = '-1.5 (wind)'
g['model']['note'] = 'cfb-card model, shown for reference and scored 0; total includes -1.5 for wind (A110)'
for x in g['line_history']:
    if x.get('as_of') == '2026-12-07':
        x['source'] = 'Odds API median of books (repo open read 7:13 AM Phoenix Dec 5, 8 books; latest read of this game, no newer read: pulls cover games inside 30 hours)'
        x['note'] = 'Dec 7 cross checks: Action Network consensus ~11:50 AM Phoenix Army +0.5 -112, total 37.5, moneyline Navy -109 / Army -110; ESPN DraftKings (repo 11:43 AM) Army -1.5, total 37.5.'
summ_for = ("Sharp money is on the Under: the Action Network sharp report lights sharp action and PRO systems on the Under while 76% of tickets sit on the Over, and the total has dropped from 39.5 to 37.5 at most books. "
            "This is two service academy option offenses: Navy runs for 299 a game (3rd of 138) and Army 312 (2nd), so the clock runs and possessions are few; Army throws for only 64 yards a game (138th). "
            "Army allows 23.2 points a game (57th), and both teams' last three games averaged 52.7 total points, a scoring run the Under fades. "
            f"The kickoff forecast at MetLife Stadium is {wx['temp_f']:.0f}°F with gusts to {wx['gust_mph']:.0f} mph, which cuts 1.5 points from our total.")
summ_ag = ("Our model projects 49.3 points even after the wind adjustment, 11 above the 38 line, and gives the Under only a 21% chance. "
           "Navy's defense allows 30.4 points a game (116th of 138) and its last five games averaged 67.8 total points. The line has already dropped 2 points, so the best number is gone.")
for d in (p, g['picks']['total']):
    d['summary'] = dict(**{'for': summ_for, 'against': summ_ag})
g['picks']['total']['analysis'] = (f"Total 38 (opened 39.5; 37.5 at Action Network consensus and DraftKings Dec 7). Our model projects 49.3 after taking 1.5 points off for wind (gusts to {wx['gust_mph']:.0f} mph). "
                                   "Navy scores 29.9 and allows 30.4 a game; Army scores 30.1 and allows 23.2. Sharp action and PRO systems are on the Under against 76% Over tickets.")
p['reasons'].append(dict(label='Wind', detail=f"gusts to {wx['gust_mph']:.0f} mph, effective {eff:.0f} mph: -1.5 on the model total (A110)", points=None, market='Total', source='Open-Meteo (repo)'))
ch = dict(as_of='2026-12-07', market='Total', **{'from': 'Under 38 -114 (FG One-Signal Total, Solid, would-be)', 'to': 'Under 38 -114 (FG Two-Signal Total, Strong, would-be)'},
          line_from=38.0, line_to=38.0,
          reason='Same side, rule and tier moved up: the Action Network sharp report now lists the game and lights sharp action and PRO systems on the Under (two total signals, none on the Over), so the stricter FG Two-Signal Total fits instead of FG One-Signal Total. Money vs tickets dropped (68% of money on 76% Over tickets). Line unchanged at 38 (no newer Odds API read).',
          source='Action Network sharp report and public betting (~11:50 AM Dec 7, Claude in Chrome); Odds API median of books (repo read open_1413, 7:13 AM Phoenix Dec 5)')
g['changes'] = [x for x in g.get('changes', []) if x.get('as_of') != '2026-12-07'] + [ch]
p['change'] = dict(from_as_of='2026-12-06', **{'from': ch['from']}, reason=ch['reason'], source=ch['source'])
g['notes'].append('Army-Navy Game at MetLife Stadium (neutral site; Army is the designated home team). Both teams run the option: Navy 299 rushing yards a game (3rd of 138), Army 312 (2nd); Navy passes for 113 (135th), Army 64 (138th).')
g['notes'].append('Other FBS games in the next 7 days: none (bowl season starts Dec 15: Kennesaw State vs Tulsa, North Texas vs Buffalo Dec 15; previews start once they are inside 7 days).')
json.dump(g, open(f, 'w'), ensure_ascii=False, indent=1); json.dump(p, open(pf, 'w'), ensure_ascii=False, indent=1)
print('ok', eff)
