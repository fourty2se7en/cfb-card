import json
from pathlib import Path
W = Path('/home/claude/season/fbs/dec06'); f = W / 'out/games/2026-12-12_Navy-Army.json'
g = json.load(open(f)); nw = json.load(open(W / 'news06/2026-12-12_Navy-Army.json'))
g['news'] = nw['news']
g['move_why'] = dict(
  spread="Action Network's book open (Nov 28) had Navy -0.5; the Odds API median moved to Army -1.5 by the first read Dec 3 and sat at Army -1 on the Dec 5 read (Action Network consensus Army -1.5 Dec 6). Army has 75% of spread tickets and 86% of the money, so the move follows the public and the money, not a reverse move. No injury, quarterback or coaching news was found for either team (ESPN news feed Dec 5, web search Dec 6); both expected starters (Navy Jackson Gutierrez, Army Cale Hellums) led their teams' passing on Nov 28.",
  total="The total opened 39.5 (Action Network book open) and 40.5 on the first Odds API reads (Dec 3 and 4), then dropped to 38 on the Dec 5 read (Action Network consensus 38.5 Dec 6) while 72% of tickets are on the Over and only 58% of the money: the money is heavier on the Under than the tickets. No weather or injury news explains it (kickoff forecast 49°F, wind 9 mph, no rain).")
LH = [dict(as_of='2026-12-03', spread='Army -1.5', total=40.5, ml_away='-108', ml_home='-112', source='Odds API median of books (repo open read 10:13 AM Phoenix Dec 3, 5 books)'),
      dict(as_of='2026-12-04', spread='Army -1.5', total=40.5, ml_away='-106', ml_home='-113', source='Odds API median of books (repo open read 7:13 AM Phoenix Dec 4, 6 books)')]
for x in g['line_history']:
    x['source'] = 'Odds API median of books (repo open read 7:13 AM Phoenix Dec 5, 8 books; latest read of this game)'
    x['note'] = 'Action Network consensus Dec 6 ~8:50 AM Phoenix: Army -1.5 -107, total 38.5, moneyline Navy -105 / Army -112.'
g['line_history'] = LH + g['line_history']
g['notes'].append('Army-Navy Game at MetLife Stadium (neutral site; Army is the designated home team). Both teams run the option: Navy 299 rushing yards a game (3rd of 138), Army 312 (2nd); Navy passes for 113 (135th), Army 64 (138th).')
json.dump(g, open(f, 'w'), ensure_ascii=False, indent=1)
print('ok')
