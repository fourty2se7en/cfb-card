"""Dec 4 after seed04: lineup ratings for the added JAX/HOU defenders, expert patches (all sources) and FG Expert Consensus preview docs."""
import json, glob, os
os.chdir('/home/claude/season/nfl/dec04')
PULL = '2026-12-04 ~11:50 AM to 12:10 PM Phoenix'
AS = '2026-12-04'
# lineup ratings for players added by fix_lineups04 (copy from the Dec 2 game docs when the player was rated there)
for g_ in ('2026-12-06_JAX-CHI', '2026-12-06_HOU-PIT'):
    o = {x['player']: x for x in json.load(open(f'/home/claude/season/nfl/dec02/out/games/{g_}.json'))['lineups']['away']}
    d = json.load(open(f'out/games/{g_}.json'))
    for x in d['lineups']['away']:
        if x.get('rating') is None and x['player'] in o and o[x['player']].get('rating') is not None:
            x['rating'] = o[x['player']]['rating']; x['strengths'] = o[x['player']].get('strengths', x['strengths'])
    json.dump(d, open(f'out/games/{g_}.json', 'w'), ensure_ascii=False)
gp, pp = {}, {}
for D in ('2026-12-06', '2026-12-07'):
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
for f in glob.glob('out/games/*.json'):
    g = json.load(open(f))
    for m in ('side', 'total'):
        x = g['picks'].get(m) or {}
        if x.get('doc_id') and os.path.exists(f"out/preview/{x['doc_id']}.json"):
            x['summary'] = json.load(open(f"out/preview/{x['doc_id']}.json"))['summary']
    json.dump(g, open(f, 'w'), ensure_ascii=False)
# FG Expert Consensus preview docs (would-be: every tier off). Dec 2 had none for these games (one source only then).
n = 0
for f in sorted(glob.glob('eo/*/picks/*.json')):
    c = json.load(open(f)); gid = c['game_id']; g = json.load(open(f'out/games/{gid}.json'))
    ec = c['experts_consensus']
    d = dict(c, sport='nfl', as_of=AS, game_date=gid[:10], time=g.get('time'), week=13, rule_record=None, preview=True,
             line_source='ESPN DraftKings line (one book), 7:43 AM Dec 4', tier_status=f"Off: no status record yet (needs 10 graded picks with green units, A58)",
             experts=[dict(e, pulled_at=PULL) for e in c.get('experts') or []],
             change=dict(from_as_of='2026-12-02', **{'from': 'No fit'},
                         reason=f"New would-be fit: {ec['n_for']} named experts from {len(ec['sources'])} sources ({', '.join(ec['sources'])}) back this side against {ec.get('n_against', 0)}; on Dec 2 only Action Network had picks on this game, and the rule needs two or more sources. CBS Sports, Covers and VSiN picks were read in Chrome Dec 4.",
                         source=', '.join(ec['sources'])))
    d.pop('result', None); d.pop('date', None); d.pop('rule_record', None)
    pid = f"{AS}_{gid}_side_EXPERT_CONSENSUS"
    json.dump(d, open(f'out/preview/{pid}.json', 'w'), ensure_ascii=False); n += 1
    g.setdefault('pick_history', []).append(dict(as_of=AS, market='Spread', pick=d['pick'], price=d['price'], line=d['line'], tier=d['tier'], rule='EXPERT_CONSENSUS', shadow=True))
    g.setdefault('changes', []).append(dict(as_of=AS, market='Side', **{'from': 'No fit', 'to': f"{d['pick']} ({d['tier']}, EXPERT_CONSENSUS, would-be)"}, line_from=None, line_to=d['line'],
                                            reason=d['change']['reason'], source=d['change']['source']))
    json.dump(g, open(f'out/games/{gid}.json', 'w'), ensure_ascii=False)
print('consensus preview docs', n, '; preview docs', len(glob.glob('out/preview/*.json')))
