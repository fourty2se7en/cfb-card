import json, gzip
from pathlib import Path
W = Path('/home/claude/season/fbs/dec08'); G_ID = '2026-12-12_Navy-Army'
f = W / f'out/games/{G_ID}.json'; pf = W / f'out/preview/2026-12-08_{G_ID}_total.json'
g = json.load(open(f)); p = json.load(open(pf)); nw = json.load(open(W / f'news08/{G_ID}.json'))
wx = json.load(gzip.open('/home/claude/cfb-card/season/data/espn/fbs/2026-12-12/weather.json.gz'))['401862844']
eff = max(wx['wind_mph'], 0.6 * wx['gust_mph'])
g['news'] = nw['news']
g['move_why'] = dict(
  spread="The line has flipped from Army to Navy. The Odds API median read Army -1 on Dec 5 (its pulls only read games inside 30 hours, so no newer read); Action Network consensus went Army -1.5 (Dec 6) to Army +0.5 (Dec 7) to Navy -1.5 (Dec 8), and ESPN DraftKings now shows Navy -2.5 (Navy -122) after Army -1.5 on Dec 7. Army holds 75% of spread tickets and 83% of the money, yet the line keeps moving to Navy, and the Action Network sharp report lights sharp action and PRO systems on Navy: a reverse line move driven by sharp money. No injury, quarterback or coaching news was found for either team (repo ESPN news and injuries Dec 7 and 8, web search Dec 8), so it is market driven.",
  total="The total opened 39.5 and sits at 37.5 (Action Network consensus and ESPN DraftKings, Dec 8; Odds API median 38 on Dec 5) while 76%% of tickets are on the Over. The Over's money share fell from 68%% (Dec 7) to 59%%, and the Action Network sharp report lights sharp action, big money and PRO systems on the Under, so the drop follows sharp money against the public. The kickoff forecast has gusts to %d mph (effective wind %.0f mph). No injury news was found." % (round(wx['gust_mph']), eff))
g['weather'] = f"{wx['temp_f']:.0f}°F, wind {wx['wind_mph']:.0f} mph gusting to {wx['gust_mph']:.0f} (effective wind {eff:.0f} mph), rain {wx['rain_pct']}% (ESPN Open-Meteo kickoff forecast, repo pull 7:43 AM Phoenix Dec 8)"
g['weather_adj'] = dict(points=-1.5, rule='A110: wind 10+ -1.5, 15+ -3, 20+ -5 (effective wind = max of sustained and 60% of gusts); rain 40%+ -1',
                        detail=f"Effective wind {eff:.1f} mph (60% of {wx['gust_mph']:.1f} mph gusts) is in the 10 to 15 band: -1.5 on the model total (50.8 to 49.3). Rain 0%: no rain points.")
g['model']['our_total'] = '49.3'; g['model']['weather_adj'] = '-1.5 (wind)'
g['model']['note'] = 'cfb-card model, shown for reference and scored 0; total includes -1.5 for wind (A110)'
for x in g['line_history']:
    if x.get('as_of') == '2026-12-08':
        x['note'] = 'Dec 8 cross checks: ESPN DraftKings (repo 7:43 AM Phoenix) Navy -2.5 -105 / Army +2.5 -115, total 37.5 (o-102 / u-118), moneyline Navy -122 / Army +102; Odds API median (open_1413, Dec 5) Army -1, total 38, Navy -105 / Army -114.'
summ_for = ("Sharp money is on the Under: the Action Network sharp report lights sharp action, big money and PRO systems on the Under while 76% of tickets sit on the Over, and the total has dropped from 39.5 to 37.5. "
            "This is two service academy option offenses: Navy runs for 299 a game (3rd of 138) and Army 312 (2nd), so the clock runs and possessions are few; Army throws for only 64 yards a game (138th). "
            "Army allows 23.2 points a game (57th), and both teams' last three games averaged 52.7 total points, a scoring run the Under fades. "
            f"The kickoff forecast at MetLife Stadium is {wx['temp_f']:.0f}°F with gusts to {wx['gust_mph']:.0f} mph.")
summ_ag = ("Our model projects 49.3 points even after the wind adjustment, about 12 above the 37.5 line. "
           "Navy's defense allows 30.4 points a game (116th of 138) and its last five games averaged 67.8 total points. Collin Wilson (Action Network, 93-63-1 last month) took the Over 36.5, and the line has already dropped 2 points, so the best number is gone.")
for d in (p, g['picks']['total']):
    d['summary'] = dict(**{'for': summ_for, 'against': summ_ag})
g['picks']['total']['analysis'] = (f"Total 37.5 (opened 39.5; Odds API 38 on Dec 5). Our model projects 49.3 after taking 1.5 points off for wind (gusts to {wx['gust_mph']:.0f} mph). "
                                   "Navy scores 29.9 and allows 30.4 a game; Army scores 30.1 and allows 23.2. Sharp action, big money and PRO systems are on the Under against 76% Over tickets.")
p['reasons'].append(dict(label='Wind', detail=f"gusts to {wx['gust_mph']:.0f} mph, effective {eff:.0f} mph: -1.5 on the model total (A110)", points=None, market='Total', source='Open-Meteo (repo)'))
# side and moneyline: change entries already written by build08 (New fit); give them the move reason with sources
for c in g['changes']:
    if c.get('as_of') == '2026-12-08' and c['market'] in ('Spread', 'Moneyline'):
        c['reason'] = ("New fit: the line flipped to Navy (Odds API Army -1 Dec 5; Action Network consensus Army +0.5 Dec 7 to Navy -1.5 Dec 8; DraftKings Navy -2.5) against 75% of spread tickets on Army, "
                       "and the Action Network sharp report now lights sharp action and PRO systems on Navy (spread) and big money on Navy (moneyline). Reverse line move plus sharp action gives Navy a 6 point signal lead. No injury or QB news found (line move only).")
for side in ('side', 'ml'):
    q = W / f'out/preview/2026-12-08_{G_ID}_{side}.json'
    d = json.load(open(q))
    m = 'Spread' if side == 'side' else 'Moneyline'
    c = next(c for c in g['changes'] if c.get('as_of') == '2026-12-08' and c['market'] == m)
    d['change'] = dict(from_as_of='2026-12-07', **{'from': 'No pick'}, reason=c['reason'], source=c['source'])
    json.dump(d, open(q, 'w'), ensure_ascii=False, indent=1)
g['notes'].append('Army-Navy Game at MetLife Stadium (neutral site; Army is the designated home team). Both teams run the option: Navy 299 rushing yards a game (3rd of 138), Army 312 (2nd); Navy passes for 113 (135th), Army 64 (138th).')
g['notes'].append('Other FBS games in the next 7 days: Kennesaw State vs Tulsa and North Texas vs Buffalo (Dec 15, bowls); previews start once their lines post in the repo.')
json.dump(g, open(f, 'w'), ensure_ascii=False, indent=1); json.dump(p, open(pf, 'w'), ensure_ascii=False, indent=1)
print('ok', eff)
