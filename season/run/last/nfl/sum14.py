"""Dec 14 hand fixes (MNF PIT @ JAX): side No pick text (Rodgers was released, not traded; the side fits are all off tiers) and the card Under's Against."""
import json, glob, os
os.chdir('/home/claude/season/nfl/dec14')
AG = ("Jacksonville scores 27.8 points per game, and 76% of the tickets and 63% of the money are on the Over (Action Network, Dec 14); "
      "the Action Network model projection leans Over. Roster moves add 0.4 points to our total (Jacksonville cornerback Jarrian Jones out for the season).")
NONE = ("No rule tier that is on fits the side. The side signals favor Pittsburgh (sharp action on the Steelers while 56% of tickets and 57% of the money are on Jacksonville), "
        "but those fits land in the Solid tier of FG Spread Lead 3+, FG Underdog Spread Lead 2+ and FG Expert Consensus, and each of those tiers is off, "
        "as is the FG Model Only Moneyline Strong tier. Would-be fits (tiers off): PIT +6 (FG Spread Lead 3+, Solid); PIT +6 (FG Underdog Spread Lead 2+, Solid); "
        "PIT +6 (FG Expert Consensus, Solid); PIT ML +228 (FG Model Only Moneyline, Strong).")
p = 'out/picks/2026-12-14_PIT-JAX_total_total_one_sided.json'; d = json.load(open(p)); d['summary']['against'] = AG; json.dump(d, open(p, 'w'), ensure_ascii=False)
gp = 'out/games/2026-12-14_PIT-JAX.json'; g = json.load(open(gp))
g['picks']['total']['summary'] = d['summary']; g['picks']['side']['none'] = NONE
for wb in g['picks']['side'].get('would_be') or []: pass
json.dump(g, open(gp, 'w'), ensure_ascii=False)
for f in glob.glob('out/picks/*.json') + [gp]:
    s = open(f).read()
    if 'trade to None' in s: s = s.replace('led by the Aaron Rodgers trade to None', "led by Pittsburgh's release of Aaron Rodgers"); open(f, 'w').write(s); print('fixed trade text', f)
print('ok')
