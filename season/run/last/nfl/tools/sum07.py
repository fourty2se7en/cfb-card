"""Dec 7: hand write-ups for the DAL@SEA picks (game analysis from the run's data: final injury reports, Open-Meteo wind, splits, sharp report, model)."""
import json, glob, os
os.chdir('/home/claude/season/nfl/dec07')
INJ = "Dallas plays without TE Jake Ferguson (knee, ankle), WR KaVontae Turpin (toe) and WR Jonathan Mingo (ankle), all ruled Out"
S = {
'total_MODEL_ONLY_TOTAL': {
 'for': "Our model projects Dallas 20.7, Seattle 26, a 46.7 total against 51.5, and the Under hits in 67% of 20,000 simulations. Wind 13.5 mph gusting to 33 is forecast at open air Lumen Field (Open-Meteo, Dec 7), about 20 mph effective, the validated wind Under signal; our model takes 3 points off the total for it. Seattle's defense allows 17.7 points a game, and " + INJ + ". Seattle is also down RT Abraham Lucas and G Anthony Bradford in front of Sam Darnold, who took nine sacks against San Francisco in Week 12.",
 'against': "Dallas scores 31.2 and allows 29.2 a game and just played a 39-38 game with Philadelphia. The total climbed from the 48.5 lookahead to 51.5 with no news behind it, and the Action Network sharp report shows sharp action and big money on the Over, with 82% of the money on 71% of tickets. Experts: 1 named expert on the Under (Covers), 2 on the Over (Action Network)."},
'side_spread': {
 'for': "The line moved toward Seattle against the public: DraftKings and the Action Network lookahead opened Seattle -4.5 and the Odds API median is -6 now with only 36% of spread tickets on Seattle (48% of the money). The sharp report shows sharp action and big money on Seattle. " + INJ + ", and Seattle's defense allows 17.7 points a game. Experts: 7 named experts on this side, 5 on the other (Action Network, CBS Sports, Covers).",
 'against': "Our model projects Seattle by 5.3 (Dallas 20.7, Seattle 26), short of 6; Seattle covers in 47% of 20,000 simulations. The spread came back from -7 Sunday to -6 Monday as big money hit the Dallas moneyline. Dallas has 11 days of rest against Seattle's 8, and Seattle is without RT Abraham Lucas, G Anthony Bradford and DT Jarran Reed."},
'side_NFL_REST_SP': {
 'for': "Dallas comes off its Thanksgiving game with 11 days of rest against Seattle's 8. Our model projects Seattle by only 5.3 (Dallas 20.7, Seattle 26), so Dallas covers +6 in 53% of 20,000 simulations. Dallas scores 31.2 a game, and Seattle plays without RT Abraham Lucas, G Anthony Bradford and DT Jarran Reed; Sam Darnold took nine sacks against San Francisco in Week 12. The Action Network sharp report shows top experts on Dallas.",
 'against': "The spread moved from Seattle -4.5 to -6 with 64% of tickets on Dallas, and sharp action and big money show on Seattle. " + INJ + ", and Dallas allows 29.2 points a game against a Seattle defense allowing 17.7. Experts: 5 named experts on Dallas, 7 on Seattle."},
'ml_MODEL_ONLY_MONEYLINE': {
 'for': "Big money shows on the Dallas moneyline in the Action Network sharp report, with 39% of the money on 17% of tickets. Our model gives Dallas a 35% win chance against the 31% the +220 price needs. Dallas has 11 days of rest against Seattle's 8, scores 31.2 a game, and faces a Seattle line missing RT Abraham Lucas and G Anthony Bradford.",
 'against': "Our model still makes Seattle a 5.3 point favorite (Dallas 20.7, Seattle 26), and Elo has Seattle by 9.9. " + INJ + ", and Dallas allows 29.2 a game while Seattle allows 17.7. Sharp action and big money on the spread sit with Seattle."},
}
for f in glob.glob('out/preview/2026-12-07_2026-12-07_DAL-SEA_*.json'):
    k = os.path.basename(f)[len('2026-12-07_2026-12-07_DAL-SEA_'):-5]
    if k in S:
        d = json.load(open(f)); d['summary'] = dict(d.get('summary') or {}, **S[k]); json.dump(d, open(f, 'w'), ensure_ascii=False); print('summary', k)
