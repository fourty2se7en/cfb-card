import json, glob, os
from pathlib import Path
W = Path('/home/claude/season/fbs/dec02'); OUT = W / 'out'; AS_OF = '2026-12-02'
SRC = 'Expert picks read in Chrome Dec 2 ~10:30 AM Phoenix: Action Network, CBS Sports, Covers, VSiN, Pickswise (ESPN college football picks page not found)'
GP, CONS = {}, {}
for d in ('2026-12-04', '2026-12-05'):
    GP.update(json.load(open(W / f'experts_out/{d}/game_patch.json')))
    CONS.update(json.load(open(W / f'experts_out/{d}/consensus.json')))
# game docs
for gid, p in GP.items():
    f = OUT / 'games' / f'{gid}.json'; g = json.load(open(f))
    g['experts'] = p['experts']; g['experts_consensus'] = p['experts_consensus']
    json.dump(g, open(f, 'w'), ensure_ascii=False, indent=1)
def side_of(d, g):
    if d['market'] == 'Total': return d['pick'].split()[0].lower()
    t = d['pick'].replace(' ML', '').rsplit(' ', 1)[0] if d['market'] != 'Moneyline' else d['pick'].replace(' ML', '')
    return 'away' if t == g['away']['short'] else ('home' if t == g['home']['short'] else None)
# Experts line on every other preview doc
for f in sorted((OUT / 'preview').glob('*.json')):
    d = json.load(open(f)); g = json.load(open(OUT / 'games' / f"{d['game_id']}.json")); cg = CONS.get(d['game_id'])
    ex = GP.get(d['game_id'], {}).get('experts', [])
    d['experts'] = [x for x in ex if (x['market'] == 'Total') == (d['market'] == 'Total')]
    c = (cg or {}).get('Total') if d['market'] == 'Total' else (cg or {}).get('Side')
    if c:
        ps = side_of(d, g); agree = c['side'] == ps
        nf = c['n_for'] if agree else c.get('n_against', 0); na = c.get('n_against', 0) if agree else c['n_for']
        it = {'label': 'Experts', 'detail': f"{nf} named experts on this pick, {na} on the other side ({', '.join(c['sources'])}).", 'market': d['market'], 'points': None, 'source': 'Expert consensus'}
        d['reasons' if nf > na else 'against'] = d['reasons' if nf > na else 'against'] + [it]
        s = f" Experts: {nf} named experts on this pick, {na} on the other side."
        if nf > na: d['summary']['for'] += s
        else: d['summary']['against'] = (d['summary']['against'].replace('Nothing notable.', '').strip() + s).strip()
    json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
# FG Expert Consensus fits -> would-be preview docs
M = json.load(open('/tmp/hub/meta/fbs.json')); M = M.get('data', M); R = [r for r in M['rules'] if r['key'] == 'EXPERT_CONSENSUS'][0]
new = []
for pf in sorted(glob.glob(str(W / 'experts_out/*/picks/*.json'))):
    p = json.load(open(pf)); gid = p['game_id']; g = json.load(open(OUT / 'games' / f'{gid}.json'))
    mk = p['market']; slot = 'total' if mk == 'Total' else 'side'
    if mk != 'Total':
        team = g[p['experts_consensus']['side']]['short']; pick = f"{team} {p['line']:+g}"
    else: pick = p['pick']
    pr = p['price']; price = f'+{pr}' if pr > 0 else str(pr)
    did = f"{AS_OF}_{gid}_{slot}_EXPERT_CONSENSUS"
    T = R['tiers'][p['tier']]
    c = p['experts_consensus']
    doc = dict(sport='fbs', away=g['away']['short'], home=g['home']['short'], game=f"{g['away']['short']} @ {g['home']['short']}", game_id=gid, game_date=g['date'], date=g['date'], week=g['week'], time=g['time'], espn_id=g.get('espn_id'),
               market=mk, pick=pick, price=price, line=p['line'], book='ESPN DraftKings, one book (credit pause)', line_source='ESPN DraftKings, one book (credit pause)',
               rule='EXPERT_CONSENSUS', rule_key='EXPERT_CONSENSUS', rule_label='FG Expert Consensus', tier=p['tier'], tier_basis=p['tier_basis'],
               reasons=p['reasons'], against=p['against'], signals=['Expert consensus'], conflicting=False,
               rule_record=dict(rule='FG Expert Consensus', status='off', tier=f"{p['tier']}: no status record yet ({T.get('pending_on')})"),
               summary={'for': f"{c['n_for']} named experts from {len(c['sources'])} sources ({', '.join(c['sources'])}) back {pick}: " + '; '.join(c.get('names', [])[:8]) + '.',
                        'against': (f"{c['n_against']} named experts take the other side: " + '; '.join(c.get('against_names', [])[:6]) + '. ' if c.get('n_against') else '') + 'Expert consensus is a crowd signal; the rule started Dec 1 and has no graded record yet.'},
               experts=p['experts'], experts_consensus=c, shadow=True, conflict=p['conflict'], note=p.get('note'),
               read_at='Expert picks read Dec 2 ~10:30 AM Phoenix (Chrome)', as_of=AS_OF, preview=True, logged_at='2026-12-02 10:45 AM Phoenix', refreshed='2026-12-02 10:45 AM Phoenix',
               change=dict(from_as_of='2026-12-01', **{'from': None}, reason='New would-be fit: FG Expert Consensus (added Dec 1) now reads CBS Sports, Covers, VSiN and Pickswise as well as Action Network; ' + f"{c['n_for']} named experts for, {c.get('n_against', 0)} against.", source=SRC),
               pick_history=[dict(as_of=AS_OF, read_at='10:45 AM run', pick=pick, price=price, line=p['line'], tier=p['tier'], rule='EXPERT_CONSENSUS', shadow=True)])
    json.dump(doc, open(OUT / 'preview' / f'{did}.json', 'w'), ensure_ascii=False, indent=1)
    g['pick_history'].append(dict(as_of=AS_OF, market=mk, pick=pick, price=price, line=p['line'], tier=p['tier'], rule='EXPERT_CONSENSUS', shadow=True, read_at='10:45 AM run'))
    g['changes'].append(dict(as_of=AS_OF, read_at='10:45 AM', market=mk, **{'from': None, 'to': f"{pick} {price} ({p['tier']}, would-be)"}, line_from=None, line_to=p['line'], reason=doc['change']['reason'], source=SRC))
    ent = g['picks'][slot]
    also = f"{pick} {price} (FG Expert Consensus, {p['tier']}, would-be)"
    if 'pick' in ent: ent.setdefault('also', []).append(also)
    else: ent['also'] = [also]
    json.dump(g, open(OUT / 'games' / f'{gid}.json', 'w'), ensure_ascii=False, indent=1)
    new.append((gid, pick, price, p['tier']))
for x in new: print(x)
