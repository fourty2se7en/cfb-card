"""Dec 16: pick write ups (NFL style) for the Over 56.5 card pick, and the side No pick reason in plain words."""
import json
from pathlib import Path
W = Path('/home/claude/season/fbs/dec16'); OUT = W / 'out'
GID = '2026-12-16_SouthAlabama-FresnoState'; PID = GID + '_total_one_sided_1'
FOR = ("The money is on the Over: 77% of the total dollars on 57% of tickets (Action Network), and the total climbed from 54.5 at the open and this morning's read to 56.5 by 10:10 AM. "
       "Both defenses give up big plays: South Alabama allows 29.3 a game (111th) and ranks 137th in EPA per play and 133rd in explosive plays allowed, while Fresno State allowed 37, 42 and 38 in its last three games and lost three interior defensive linemen and a starting safety to the portal. "
       "South Alabama leads FBS in explosive play rate and runs for 208 a game (14th) against a Fresno State run defense allowing 159 (91st), and Jayden Mandal (2,485 yards, 16 TD, 3 INT) gets a South Alabama pass defense allowing 241 a game (116th). "
       "Fresno State's last three games averaged 70.3 total points; Covers (Chris Hatfield) also took the Over 55.5.")
AG = ("Rain is the case against: 69% at kickoff with 12 mph wind and gusts to 19, which takes 2.5 points off the model total (A110). South Alabama runs on 61% of plays, and a wet field favors a longer clock and fewer possessions. "
      "Fresno State's offense is thin: OC Josh Davis was fired Nov 30, top WR Josiah Freeman is an opt out candidate, its run game ranks 133rd in success rate and it scores 20.0 a game away from home. "
      "South Alabama's last three games averaged 49.7 total points, and the Action Network sharp report shows no sharp or PRO signal on the total.")
NONE = ("Signals lean South Alabama: 75% of the spread money on 53% of tickets and 31% of the moneyline money on 11% of tickets. No rule fits because the line moved toward South Alabama with the tickets, not against them (Fresno State -6.5 to -3.5 with 53% of spread tickets on South Alabama), and no sharp, PRO or last season signal is on either side.")
g = json.load(open(OUT / 'games' / f'{GID}.json'))
g['picks']['total']['summary'] = dict(**{'for': FOR, 'against': AG})
g['picks']['side']['none'] = NONE
g.setdefault('reasons', {}).setdefault('total_under', [])
if not any(x.get('label', '').startswith('Weather') for x in g['reasons']['total_under']):
    g['reasons']['total_under'].append(dict(label='Weather (wind 15+ mph or rain 60%+)', detail='wind 12 mph, gusts 19, rain 69% at kickoff; model total -2.5 (A110)', points=None, market='Total', source='ESPN Open-Meteo forecast (repo)'))
json.dump(g, open(OUT / 'games' / f'{GID}.json', 'w'), ensure_ascii=False, indent=1)
p = json.load(open(OUT / 'picks' / f'{PID}.json'))
p['summary'] = dict(**{'for': FOR, 'against': AG})
if not p.get('against'):
    p['against'] = [dict(label='Weather (wind 15+ mph or rain 60%+)', detail='wind 12 mph, gusts 19, rain 69% at kickoff; model total -2.5 (A110)', points=None, market='Total', source='ESPN Open-Meteo forecast (repo)')]
p['rain_impact'] = True
json.dump(p, open(OUT / 'picks' / f'{PID}.json', 'w'), ensure_ascii=False, indent=1)
print('ok')
