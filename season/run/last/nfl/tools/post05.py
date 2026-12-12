"""Dec 4 after seed04: lineup ratings for the added JAX/HOU defenders, expert patches (all sources) and FG Expert Consensus preview docs."""
import json, glob, os
os.chdir('/home/claude/season/nfl/dec05')
PULL = '2026-12-05 ~1:50 to 2:10 PM Phoenix'
AS = '2026-12-05'
# lineup ratings for players added by fix_lineups04 (copy from the Dec 2 game docs when the player was rated there)
for g_ in ('2026-12-06_JAX-CHI', '2026-12-06_HOU-PIT'):
    o = {x['player']: x for x in json.load(open(f'/home/claude/season/nfl/dec04/out/games/{g_}.json'))['lineups']['away']}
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
# FG Expert Consensus preview docs (would-be: every tier off), compared with the Dec 4 as_of consensus docs.
OLDC = {}
for f in glob.glob('/home/claude/season/nfl/dec04/out/preview/*_EXPERT_CONSENSUS.json'):
    x = json.load(open(f)); OLDC[x['game_id']] = x
n = 0; seen = set()
for f in sorted(glob.glob('eo/*/picks/*.json')):
    c = json.load(open(f)); gid = c['game_id']; g = json.load(open(f'out/games/{gid}.json'))
    ec = c['experts_consensus']; mk = 'total' if c.get('market') == 'Total' else 'side'
    d = dict(c, sport='nfl', as_of=AS, game_date=gid[:10], time=g.get('time'), week=13, preview=True,
             line_source='Odds API median of books (read 1:30 PM Phoenix Dec 5)', tier_status="Off: no status record yet (needs 10 graded picks with green units, A58)",
             experts=[dict(e, pulled_at=PULL) for e in c.get('experts') or []])
    for k_ in ('result', 'date', 'rule_record'): d.pop(k_, None)
    o = OLDC.get(gid) if mk == 'side' else None
    if not o or o['pick'].split()[0] != d['pick'].split()[0] or o['tier'] != d['tier']:
        frm = f"{o['pick']} ({o['tier']}, would-be)" if o else 'No fit'
        d['change'] = dict(from_as_of='2026-12-04', **{'from': frm},
                           reason=f"Expert count now {ec['n_for']} named experts from {len(ec['sources'])} sources ({', '.join(ec['sources'])}) for this side against {ec.get('n_against', 0)}. Dec 5 reads in Chrome: Action Network game pages, CBS Sports grid, Covers matchup pages and VSiN (new today: Matt Youmans, Wes Reynolds and Dave Tuley best bets).",
                           source=', '.join(ec['sources']))
        g.setdefault('changes', []).append(dict(as_of=AS, market='Side' if mk == 'side' else 'Total', **{'from': frm, 'to': f"{d['pick']} ({d['tier']}, EXPERT_CONSENSUS, would-be)"}, line_from=o['line'] if o else None, line_to=d['line'],
                                                reason=d['change']['reason'], source=d['change']['source']))
    pid = f"{AS}_{gid}_{mk}_EXPERT_CONSENSUS"
    json.dump(d, open(f'out/preview/{pid}.json', 'w'), ensure_ascii=False); n += 1; seen.add(gid)
    g['pick_history'] = [e for e in g.get('pick_history') or [] if not (e.get('as_of') == AS and e.get('rule') == 'EXPERT_CONSENSUS' and e.get('market') == d['market'])]
    g['pick_history'].append(dict(as_of=AS, market=d['market'], pick=d['pick'], price=d['price'], line=d['line'], tier=d['tier'], rule='EXPERT_CONSENSUS', shadow=True))
    json.dump(g, open(f'out/games/{gid}.json', 'w'), ensure_ascii=False)
for gid, o in OLDC.items():
    if gid in seen: continue
    g = json.load(open(f'out/games/{gid}.json'))
    g.setdefault('changes', []).append(dict(as_of=AS, market='Side', **{'from': f"{o['pick']} ({o['tier']}, EXPERT_CONSENSUS, would-be)", 'to': 'No fit'}, line_from=o['line'], line_to=None,
        reason='Named experts across sources no longer agree by 2 or more on this side after the Dec 5 reads (Action Network, CBS Sports, Covers, VSiN).', source='Action Network, CBS Sports, Covers, VSiN'))
    json.dump(g, open(f'out/games/{gid}.json', 'w'), ensure_ascii=False)
print('consensus preview docs', n, '; dropped vs Dec 4', len(set(OLDC) - seen), '; preview docs', len(glob.glob('out/preview/*.json')))
