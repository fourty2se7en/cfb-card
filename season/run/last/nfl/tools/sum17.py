"""Dec 17 hand write-ups (TNF SF @ LAC): card spread and card total Why and Against as game analysis."""
import json, glob, os
os.chdir('/home/claude/season/nfl/dec17')
SP = dict(
 **{'for': "Sharp action and big money are on the Chargers while 84% of spread tickets and 72% of the money sit on San Francisco (Action Network, Dec 17), and the line has come back 2 points from the Chargers +12.5 Week 15 opener to +10.5 (SI, Dec 15). The Chargers just scored 41 in a 41-18 win over the Raiders, their first game since firing offensive coordinator Mike McDaniel, with Justin Herbert throwing three touchdowns and running for 57 yards. NFL.com ranks San Francisco 1st and the Chargers 25th, a gap the market has priced hard, and 6 of 9 named experts (Action Network, CBS Sports) take the Chargers. San Francisco is without starting corner Deommodore Lenoir (knee) and has wide receivers Mike Evans (Achilles) and Deebo Samuel (shoulder) Questionable on a short week."},
 against="Our model projects San Francisco 30.8, the Chargers 18.6, a 12.2 point margin against the 10.5 spread, so the Chargers cover in only 45% of 20,000 simulations. San Francisco is 12-1, has covered 10 of 13 and scores 30.5 per game with the league's top offense, while the Chargers are 2-11, have covered twice and allow 26.1 per game. The Chargers are also without linebacker Daiyan Henley and running back Kimani Vidal, and San Francisco's run defense can push the game onto Herbert's arm after a season of turnovers.")
TO = dict(
 **{'for': "Sharp action is on the Under at 50.5 (Action Network, Dec 17), and our model projects a 49.4 total (San Francisco 30.8, the Chargers 18.6), 1.1 points under the market, with the Over hitting in 45% of 20,000 simulations. The Chargers average 17.8 points, the total has climbed 3 points from the 47.5 lookahead on public money, and short week Thursday games limit game plans. Covers' Joe Osborne also leans Under (49.5)."},
 against="79% of the money and big money are on the Over (Action Network, Dec 17), and the game is indoors at SoFi Stadium, where the dome Over signal points the other way. San Francisco averages 30.5 points and the Chargers allow 26.1, and the Chargers scored 41 against the Raiders last week in their first game under the new play caller.")
for i, S in (('2026-12-17_SF-LAC_side_spread', SP), ('2026-12-17_SF-LAC_total_MODEL_ONLY_TOTAL', TO)):
    p = f'out/picks/{i}.json'; d = json.load(open(p)); d['summary'] = S; json.dump(d, open(p, 'w'), ensure_ascii=False)
gp = 'out/games/2026-12-17_SF-LAC.json'; g = json.load(open(gp))
g['picks']['side']['summary'] = SP; g['picks']['total']['summary'] = TO
json.dump(g, open(gp, 'w'), ensure_ascii=False)
for f in glob.glob('out/picks/*.json') + [gp]:
    s = open(f).read()
    if "Chargers's" in s or 'The Chargers covers' in s or 'The Chargers losing' in s:
        s = s.replace("Chargers's", "Chargers'").replace('The Chargers covers', 'The Chargers cover').replace('The Chargers losing', 'the Chargers losing'); open(f, 'w').write(s)
print('ok')
