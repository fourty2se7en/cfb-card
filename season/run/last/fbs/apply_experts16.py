"""Dec 16: apply experts.py outputs (game_patch, pick_patch, FG Expert Consensus would-be pick) to out/."""
import json, glob, shutil
from pathlib import Path
W = Path('/home/claude/season/fbs/dec16'); O = W / 'out'; X = W / 'experts_out'
gp = json.load(open(X / 'game_patch.json')); pp = json.load(open(X / 'pick_patch.json'))
for gid, p in gp.items():
    f = O / 'games' / f'{gid}.json'; g = json.load(open(f)); g.update(p); json.dump(g, open(f, 'w'), ensure_ascii=False, indent=1)
for pid, p in pp.items():
    f = O / 'picks' / f'{pid}.json'; d = json.load(open(f))
    if p.get('reasons_add') and not any(r.get('label') == 'Experts' for r in d.get('reasons', [])): d.setdefault('reasons', []).append(p['reasons_add'])
    if p.get('experts'): d['experts'] = p['experts']
    json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
for f in glob.glob(str(X / 'picks' / '*.json')):
    d = json.load(open(f)); d['pick'] = d['pick'].replace('SouthAlabama', 'South Alabama')
    d['summary'] = {'for': ("Three named experts from three sources back South Alabama against the spread: Adam Burke (VSiN, +3.5), Chris Hatfield (Covers, +4.5) and Duck (Action Network, +5.5), with two more Action Network experts on the South Alabama moneyline. "
                            "75% of the spread money is on South Alabama on 53% of tickets, and Fresno State has fallen from -6.5 to -3.5 since the open. "
                            "South Alabama has won three straight, went 3-1 with Bishop Davenport back at QB and runs for 208 a game (14th) against a Fresno State run defense allowing 159 (91st); Fresno State scores 20.0 a game away from home, fired OC Josh Davis Nov 30 and has failed to cover its last four as a favorite."),
                    'against': ("Our model makes Fresno State a 2.6 point favorite, so +3.5 is close to fair, and most of the expert bets came at +4.5 to +5.5, before the line moved. "
                                "Jayden Mandal (16 TD, 3 INT) faces a South Alabama pass defense allowing 241 a game (116th) and a defense 137th in EPA per play, and two South Alabama starting offensive linemen are in the portal.")}
    json.dump(d, open(O / 'picks' / Path(f).name, 'w'), ensure_ascii=False, indent=1)
print('applied', len(gp), len(pp))
