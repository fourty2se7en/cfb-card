"""Dec 19: apply experts.py outputs to out/ (game_patch, pick_patch, FG Expert Consensus would-be pick with the team name space fix and write-up)."""
import json, glob
from pathlib import Path
W = Path('/home/claude/season/fbs/dec19'); O = W / 'out'; X = W / 'experts_out'
M = json.load(open('/tmp/hub/meta/fbs.json')); M = M.get('data', M); T = {r['key']: r for r in M['rules']}['EXPERT_CONSENSUS']['tiers']
gp = json.load(open(X / 'game_patch.json')); pp = json.load(open(X / 'pick_patch.json'))
for gid, p in gp.items():
    f = O / 'games' / f'{gid}.json'; g = json.load(open(f)); g.update(p); json.dump(g, open(f, 'w'), ensure_ascii=False, indent=1)
for pid, p in pp.items():
    f = O / 'picks' / f'{pid}.json'; d = json.load(open(f))
    if p.get('reasons_add') and not any(r.get('label') == 'Experts' for r in d.get('reasons', [])): d.setdefault('reasons', []).append(p['reasons_add'])
    if p.get('against_add') and not any(r.get('label') == 'Experts' for r in d.get('against', [])): d.setdefault('against', []).append(p['against_add'])
    if p.get('experts'): d['experts'] = p['experts']
    d['summary']['against'] += ' Named experts split 4 to 3 for the Over (Action Network and Covers; Rob Paul of Covers on Over 61.5).'
    json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
for f in glob.glob(str(X / 'picks' / '*.json')):
    d = json.load(open(f))
    for k in ('away', 'side'): d[k] = d[k].replace('TexasTech', 'Texas Tech')
    d['game'] = 'Texas Tech @ Miami'; d['pick'] = d['pick'].replace('TexasTech', 'Texas Tech'); d['price'] = '-110'
    d.update(sport='fbs', week=16, time='5:30 PM', espn_id='401874298', game_date='2026-12-19', book='Odds API median of books', line_source='Odds API median of books', status='pending',
             read_at='Lines: Odds API median of books (now_1656, 9:56 AM Phoenix); experts: Action Network and Covers ~10:17 AM Phoenix')
    r = (T.get('Strong') or {}).get('real') or {}
    d['rule_record'] = dict(rule='FG Expert Consensus', status='off', tier=f"Strong: status record {r.get('w',0)}-{r.get('l',0)} {r.get('u',0):+.2f}u")
    d['conflict'] = f"FG Expert Consensus Strong tier is off: status record {r.get('w',0)}-{r.get('l',0)} {r.get('u',0):+.2f}u is red. Logged as a would-be pick."
    d['summary'] = {'for': ("Ten named experts from two sources take Texas Tech: Rob Paul (Covers, +7.5), Doug Ziefel, Sandy Plashkes, Mike Calabrese, Brian Bitler, Colby Marchio, John Feltman, Jeremiah Rose and Brandon Kravitz (Action Network, +7 to +9.5), with Calabrese also on the Texas Tech moneyline. "
                            "60% of spread tickets and 60% of the money are on Texas Tech. The Red Raiders (11-2) run for 197 a game (23rd) and score 37.8 (12th), and the number grew from 6.5 to 7.5 since the open, after the Dec 15 Castellanos ruling took Miami to -9.5 at DraftKings before it came back."),
                    'against': ("Sharp action is on Miami, and the line moved from -7 to -7.5 against the tickets. Our ratings make Miami an 8.1 point favorite. Miami's run defense allows 74 a game (2nd), Mensah and the Miami passing game (323 a game, 4th) face a Texas Tech pass defense 137th in yards allowed, "
                                "and Texas Tech's quarterback is unconfirmed: Castellanos is ineligible at last report and the CFP says Texas Tech forfeits if he plays while ineligible; Will Hammond starts otherwise.")}
    json.dump(d, open(O / 'picks' / Path(f).name, 'w'), ensure_ascii=False, indent=1)
    g = json.load(open(O / 'games' / '2026-12-19_TexasTech-Miami.json'))
    g['picks']['side']['also'] = [f"Texas Tech +7.5 -110 (FG Expert Consensus, Strong, would-be)"]
    g.setdefault('pick_history', []).append(dict(as_of='2026-12-19', market='Spread', pick='Texas Tech +7.5', price='-110', line=7.5, tier='Strong', rule='EXPERT_CONSENSUS', shadow=True))
    json.dump(g, open(O / 'games' / '2026-12-19_TexasTech-Miami.json', 'w'), ensure_ascii=False, indent=1)
print('applied', len(gp), len(pp))
