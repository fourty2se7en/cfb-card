"""Dec 2 after seed02: resync game summaries, lineup ratings (from Dec 1), expert patches and FG Expert Consensus preview docs."""
import json, glob, os
os.chdir('/home/claude/season/nfl/dec02')
PULL = '2026-12-02 ~10:35 AM Phoenix'
for f in glob.glob('out/games/*.json'):
    g = json.load(open(f))
    for m in ('side', 'total'):
        x = g['picks'].get(m) or {}
        if x.get('doc_id') and os.path.exists(f"out/preview/{x['doc_id']}.json"):
            x['summary'] = json.load(open(f"out/preview/{x['doc_id']}.json"))['summary']
    json.dump(g, open(f, 'w'), ensure_ascii=False)
for g_ in ('2026-12-06_JAX-CHI', '2026-12-06_HOU-PIT'):
    o = {x['player']: x for x in json.load(open(f'/home/claude/season/nfl/dec01p/out/games/{g_}.json'))['lineups']['away']}
    d = json.load(open(f'out/games/{g_}.json'))
    for x in d['lineups']['away']:
        if x.get('rating') is None and x['player'] in o: x['rating'] = o[x['player']]['rating']; x['strengths'] = o[x['player']].get('strengths', x['strengths'])
    json.dump(d, open(f'out/games/{g_}.json', 'w'), ensure_ascii=False)
gp, pp = {}, {}
for D in ('2026-12-03', '2026-12-06', '2026-12-07'):
    gp.update(json.load(open(f'eo/{D}/game_patch.json'))); pp.update(json.load(open(f'eo/{D}/pick_patch.json')))
for gid, p in gp.items():
    f = f'out/games/{gid}.json'; g = json.load(open(f))
    g['experts'] = [dict(e, pulled_at=PULL) for e in p['experts']]; g['experts_consensus'] = p['experts_consensus']
    json.dump(g, open(f, 'w'), ensure_ascii=False)
for k, p in pp.items():
    f = f'out/preview/{k[11:]}.json'; d = json.load(open(f))
    if 'reasons_add' in p: d['reasons'] = (d.get('reasons') or []) + [p['reasons_add']]; d['summary']['for'] = (d['summary'].get('for', '') + ' Experts: ' + p['reasons_add']['detail']).strip()
    if 'against_add' in p: d['against'] = (d.get('against') or []) + [p['against_add']]; d['summary']['against'] = (d['summary'].get('against', '') + ' Experts: ' + p['against_add']['detail']).strip()
    d['experts'] = [dict(e, pulled_at=PULL) for e in p['experts']]
    json.dump(d, open(f, 'w'), ensure_ascii=False)
# game doc pick summaries again (experts line)
for f in glob.glob('out/games/*.json'):
    g = json.load(open(f))
    for m in ('side', 'total'):
        x = g['picks'].get(m) or {}
        if x.get('doc_id') and os.path.exists(f"out/preview/{x['doc_id']}.json"):
            x['summary'] = json.load(open(f"out/preview/{x['doc_id']}.json"))['summary']
    json.dump(g, open(f, 'w'), ensure_ascii=False)
# FG Expert Consensus preview docs (would-be: every tier off), KC @ LA only (the only game with two or more sources)
g = json.load(open('out/games/2026-12-03_KC-LA.json')); c = g['experts_consensus']
base = dict(sport='nfl', as_of='2026-12-02', game_id='2026-12-03_KC-LA', game_date='2026-12-03', time=g['time'], week=13, game='KC @ LA', away='KC', home='LA',
            rule='EXPERT_CONSENSUS', rule_label='FG Expert Consensus', line_source='ESPN DraftKings line (credit pause, one book)', preview=True, shadow=True,
            tier_basis='expert net agreement: Strong 5+, Solid 3 to 4, Lean 2 (two or more sources)',
            rule_record=dict(rule='FG Expert Consensus', every_game=None, card='0-0', tier_real='no graded picks yet'))
s = c['Side']; F = (c.get('Spread') or {}).get('names', []) + (c.get('Moneyline') or {}).get('names', [])
docs = {}
docs['2026-12-02_2026-12-03_KC-LA_side_EXPERT_CONSENSUS'] = dict(base, market='Spread', pick='LA +2.5', price=-113, line=2.5, tier='Solid' if s['net'] < 5 else 'Strong',
    conflict='FG Expert Consensus tier is off (new rule Dec 1, no graded picks yet)', tier_status='Off: no status record yet (needs 10 graded picks with green units, A58)',
    reasons=[dict(label='Expert consensus', detail=f"{s['n_for']} for, {s['n_against']} against: " + '; '.join(F), market='Spread', points=s['net'], source=', '.join(s['sources']))], against=[],
    experts=[dict(e, pulled_at=PULL) for e in g['experts'] if e['market'] != 'Total'], experts_consensus=s,
    summary={'for': "Four named experts from three sources back the Rams: Matt Moore and Brandon Kravitz (Action Network) on the Rams plus the points, Joe Osborne (Covers) on Rams +2.5 and Zachary Cohen (VSiN) on the Rams moneyline. None take Kansas City.",
             'against': "Expert consensus is a crowd signal and the rule has no graded record yet. Kansas City is the favorite at DraftKings after the line swung 6 points from the Rams -3.5 lookahead, with 62% of tickets and 68% of the money on Kansas City."},
    change=dict(from_as_of='2026-12-01', **{'from': 'No fit'}, reason='New fit: Covers (Joe Osborne) and VSiN (Zachary Cohen) posted Rams picks Dec 1 to 2, a second and third source beside Action Network', source='Covers, VSiN, Action Network'))
t = c['Total']
docs['2026-12-02_2026-12-03_KC-LA_total_EXPERT_CONSENSUS'] = dict(base, market='Total', pick='Under 42.5', price=-102, line=42.5, tier='Lean',
    conflict='FG Expert Consensus Lean tier is off (new rule Dec 1, no graded picks yet)', tier_status='Off: no status record yet (needs 10 graded picks with green units, A58)',
    reasons=[dict(label='Expert consensus', detail=f"{t['n_for']} for, {t['n_against']} against: " + '; '.join(t['names']), market='Total', points=t['net'], source=', '.join(t['sources']))], against=[],
    experts=[dict(e, pulled_at=PULL) for e in g['experts'] if e['market'] == 'Total'], experts_consensus=t,
    summary={'for': "Anthony Dabbundo (Action Network, Under 44.5) and Joe Osborne (Covers, Under 43.5) both take the Under, and the sharp report shows sharp action, big money and top experts on the Under; the total has fallen from 47.5 to 42.5.",
             'against': "Both experts bet higher numbers than today's 42.5, and our model projects 48.0 points. The rule has no graded record yet."},
    change=dict(from_as_of='2026-12-01', **{'from': 'No fit'}, reason='New fit: Covers (Joe Osborne) added an Under pick Dec 2, a second source beside Action Network', source='Covers, Action Network'))
for k, d in docs.items(): json.dump(d, open(f'out/preview/{k}.json', 'w'), ensure_ascii=False)
g['changes'].append(dict(as_of='2026-12-02', market='Side', **{'from': 'No fit', 'to': 'LA +2.5 (Solid, EXPERT_CONSENSUS, would-be)'}, line_from=None, line_to='the Rams +2.5',
                         reason='New would-be fit: four named experts from Action Network, Covers and VSiN back the Rams', source='Covers, VSiN, Action Network'))
g['changes'].append(dict(as_of='2026-12-02', market='Total', **{'from': 'No fit', 'to': 'Under 42.5 (Lean, EXPERT_CONSENSUS, would-be)'}, line_from=None, line_to=42.5,
                         reason='New would-be fit: Action Network (Dabbundo) and Covers (Osborne) both take the Under', source='Covers, Action Network'))
ph = g.get('pick_history') or []
for d in docs.values(): ph.append(dict(as_of='2026-12-02', market=d['market'], pick=d['pick'], price=d['price'], line=d['line'], tier=d['tier'], rule='EXPERT_CONSENSUS', shadow=True))
g['pick_history'] = ph
json.dump(g, open('out/games/2026-12-03_KC-LA.json', 'w'), ensure_ascii=False)
print('preview docs', len(glob.glob('out/preview/*.json')))
