"""Dec 4: merge experts.py outputs: game docs (experts, experts_consensus), Experts line on every pick and preview doc,
FG Expert Consensus fits as would-be picks (Friday, sports/fbs/picks) or would-be preview docs (Saturday)."""
import json, glob
from pathlib import Path
W = Path('/home/claude/season/fbs/dec05'); OUT = W / 'out'; AS_OF = '2026-12-05'; TODAY = '2026-12-05'
LS = 'Odds API median of books'
SRC = 'Expert picks read in Claude in Chrome Dec 5 ~1:45 PM Phoenix (Action Network, Claude in Chrome); CBS Sports, Pickswise and VSiN picks for these games read Dec 4 ~10:36 AM (weekly picks), plus VSiN (Adam Burke) Dec 4 article; Covers had no picks for these games'
GP, CONS = {}, {}
GP.update(json.load(open(W / 'experts_out05/game_patch.json')))
CONS.update(json.load(open(W / 'experts_out05/consensus.json')))
for gid, p in GP.items():
    f = OUT / 'games' / f'{gid}.json'; g = json.load(open(f))
    g['experts'] = p['experts']; g['experts_consensus'] = p['experts_consensus']
    json.dump(g, open(f, 'w'), ensure_ascii=False, indent=1)
def side_of(d, g):
    if d['market'] == 'Total': return d['pick'].split()[0].lower()
    t = d['pick'].replace(' ML', '') if d['market'] == 'Moneyline' else d['pick'].rsplit(' ', 1)[0]
    return 'away' if t == g['away']['short'] else ('home' if t == g['home']['short'] else None)
for coll in ('picks', 'preview'):
    for f in sorted((OUT / coll).glob('*.json')):
        d = json.load(open(f)); g = json.load(open(OUT / 'games' / f"{d['game_id']}.json")); cg = CONS.get(d['game_id'])
        ex = GP.get(d['game_id'], {}).get('experts', [])
        d['experts'] = [x for x in ex if (x['market'] == 'Total') == (d['market'] == 'Total')]
        c = (cg or {}).get('Total') if d['market'] == 'Total' else (cg or {}).get('Side')
        d['reasons'] = [x for x in d['reasons'] if x.get('label') != 'Experts']; d['against'] = [x for x in d['against'] if x.get('label') != 'Experts']
        if c:
            ps = side_of(d, g); agree = c['side'] == ps
            nf = c['n_for'] if agree else c.get('n_against', 0); na = c.get('n_against', 0) if agree else c['n_for']
            it = {'label': 'Experts', 'detail': f"{nf} named experts on this pick, {na} on the other side ({', '.join(c['sources'])}).", 'market': d['market'], 'points': None, 'source': 'Expert consensus'}
            s = f" Experts: {nf} named experts on this pick, {na} on the other side."
            if nf > na: d['reasons'].append(it); d['summary']['for'] += s
            else: d['against'].append(it); d['summary']['against'] = (d['summary']['against'].replace('Nothing notable.', '').strip() + s).strip()
        json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
M = json.load(open('/tmp/hub/meta/fbs.json')); M = M.get('data', M); R = [r for r in M['rules'] if r['key'] == 'EXPERT_CONSENSUS'][0]
new = []
def P(x): return f'+{x}' if x > 0 else str(x)
for pf in sorted(glob.glob(str(W / 'experts_out05/picks/*.json'))):
    p = json.load(open(pf)); gid = p['game_id']; g = json.load(open(OUT / 'games' / f'{gid}.json'))
    mk = p['market']; slot = 'total' if mk == 'Total' else 'side'; c = p['experts_consensus']; L = g['lines']
    if mk != 'Total':
        side = c['side']; team = g[side]['short']; ln, pr = L['spread'][side].split(); line = float(ln); pick = f"{team} {ln}"
    else:
        ln, pr = L['total'][c['side'] if c['side'] in ('over', 'under') else 'over'].split(); line = float(ln); pick = f"{c['side'].title()} {ln}"
    price = pr; gday = g['date'] == TODAY
    did = f"{gid}_{slot}_EXPERT_CONSENSUS" if gday else f"{AS_OF}_{gid}_{slot}_EXPERT_CONSENSUS"
    T = R['tiers'].get(p['tier']) or {}
    doc = dict(sport='fbs', away=g['away']['short'], home=g['home']['short'], game=f"{g['away']['short']} @ {g['home']['short']}", game_id=gid, game_date=g['date'], date=g['date'], week=g['week'], time=g['time'], espn_id=g.get('espn_id'),
               market=mk, pick=pick, price=price, line=line, book=LS, line_source=LS,
               rule='EXPERT_CONSENSUS', rule_key='EXPERT_CONSENSUS', rule_label='FG Expert Consensus', tier=p['tier'], tier_basis=p['tier_basis'],
               reasons=p['reasons'], against=p['against'], signals=['Expert consensus'], conflicting=False,
               rule_record=dict(rule='FG Expert Consensus', status='off', tier=f"{p['tier']}: no graded status record yet; needs 10 graded picks with green units (A58)"),
               summary={'for': f"{c['n_for']} named experts from {len(c['sources'])} sources ({', '.join(c['sources'])}) back {pick}: " + '; '.join(c.get('names', [])[:8]) + '.',
                        'against': (f"{c['n_against']} named experts take the other side: " + '; '.join(c.get('against_names', [])[:6]) + '. ' if c.get('n_against') else '') + 'Expert consensus is a crowd signal; the rule started Dec 1 and has no graded record yet.'},
               experts=p['experts'], experts_consensus=c, shadow=True, conflict=f"FG Expert Consensus {p['tier']} tier is off (A58: needs 10 graded picks with green units). Logged as a would-be pick.",
               read_at='Expert picks: Action Network read Dec 5 ~1:45 PM Phoenix (Claude in Chrome); CBS Sports, Pickswise, VSiN from Dec 4 reads', logged_at='2026-12-05 1:55 PM Phoenix')
    if gday: doc.update(result='pending', status='pending')
    else: doc.update(as_of=AS_OF, preview=True)
    json.dump(doc, open(OUT / ('picks' if gday else 'preview') / f'{did}.json', 'w'), ensure_ascii=False, indent=1)
    ph = dict(as_of=AS_OF, market=mk, pick=pick, price=price, line=line, tier=p['tier'], rule='EXPERT_CONSENSUS', shadow=True)
    g['pick_history'] = [x for x in g['pick_history'] if not (x.get('as_of') == AS_OF and x.get('rule') == 'EXPERT_CONSENSUS' and x.get('market') == mk)] + [ph]
    # replace the auto 'No pick' change for the previous Expert Consensus pick in this market when it still fits
    ch = []
    for x in g.get('changes', []):
        if x.get('as_of') == AS_OF and 'FG Expert Consensus' in str(x.get('from')) and x.get('to') == 'No pick' and (x.get('market') == mk or (mk == 'Spread' and x.get('market') in ('Spread', 'Moneyline'))):
            continue
        ch.append(x)
    g['changes'] = ch
    ent = g['picks'][slot]; also = f"{pick} {price} (FG Expert Consensus, {p['tier']}, would-be)"
    ent.setdefault('also', []).append(also)
    json.dump(g, open(OUT / 'games' / f'{gid}.json', 'w'), ensure_ascii=False, indent=1)
    new.append((gid, pick, price, p['tier'], 'picks' if gday else 'preview'))
for x in new: print(x)
