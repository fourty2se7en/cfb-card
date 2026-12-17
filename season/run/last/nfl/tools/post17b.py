"""Dec 12: FG Expert Consensus preview docs (would-be, every tier off) with change entries vs the Dec 9 as_of."""
import json, glob, os
os.chdir('/home/claude/season/nfl/dec17')
AS = '2026-12-17'; PULL = '2026-12-17 ~10:35 AM Phoenix'
# FG Expert Consensus preview docs (would-be: every tier off), compared with the Dec 4 as_of consensus docs.
OLDC = {}
for f in glob.glob('/home/claude/season/nfl/dec17/hub/sports/nfl/preview/NONE_*_EXPERT_CONSENSUS.json'):
    x = json.load(open(f)); OLDC[(x['game_id'], 'total' if x.get('market') == 'Total' else 'side')] = x
MR = {r['key']: r for r in json.load(open('/tmp/hub/meta/nfl.json'))['rules']}['EXPERT_CONSENSUS']['tiers']
def TS(t):
    x = MR.get(t) or {}; r = x.get('real') or {}
    return f"{'On' if x.get('on') else 'Off'}: status record {r.get('w',0)}-{r.get('l',0)}-{r.get('p',0)} {r.get('u',0):+.2f}u (needs 10 graded picks with green units, A58)"
n = 0; seen = set()
for f in sorted(glob.glob('eo/*/picks/*.json')):
    c = json.load(open(f)); gid = c['game_id']; g = json.load(open(f'out/games/{gid}.json'))
    ec = c['experts_consensus']; mk = 'total' if c.get('market') == 'Total' else 'side'
    d = dict(c, sport='nfl', as_of=AS, game_date=gid[:10], time=g.get('time'), week=15, preview=True,
             line_source='The Odds API median of books (Dec 17 read, 10:07 AM Phoenix)', tier_status=TS(c["tier"]),
             experts=[dict(e, pulled_at=PULL) for e in c.get('experts') or []])
    for k_ in ('result', 'date', 'rule_record'): d.pop(k_, None)
    o = OLDC.get((gid, mk))
    if o and (o['pick'].split()[0] != d['pick'].split()[0] or o['tier'] != d['tier']):
        frm = f"{o['pick']} ({o['tier']}, would-be)" if o else 'No fit'
        d['change'] = dict(from_as_of=None, **{'from': frm},
                           reason=f"Expert count now {ec['n_for']} named experts from {len(ec['sources'])} sources ({', '.join(ec['sources'])}) for this side against {ec.get('n_against', 0)}. Dec 17: Action Network game page, CBS Sports and Covers Week 15 picks read in Chrome on game day.",
                           source=', '.join(ec['sources']))
        g.setdefault('changes', []).append(dict(as_of=AS, market='Side' if mk == 'side' else 'Total', **{'from': frm, 'to': f"{d['pick']} ({d['tier']}, EXPERT_CONSENSUS, would-be)"}, line_from=o['line'] if o else None, line_to=d['line'],
                                                reason=d['change']['reason'], source=d['change']['source']))
    pid = f"{AS}_{gid}_{mk}_EXPERT_CONSENSUS"
    json.dump(d, open(f'out/preview/{pid}.json', 'w'), ensure_ascii=False); n += 1; seen.add((gid, mk))
    g['pick_history'] = [e for e in g.get('pick_history') or [] if not (e.get('as_of') == AS and e.get('rule') == 'EXPERT_CONSENSUS' and e.get('market') == d['market'])]
    g['pick_history'].append(dict(as_of=AS, market=d['market'], pick=d['pick'], price=d['price'], line=d['line'], tier=d['tier'], rule='EXPERT_CONSENSUS', shadow=True))
    json.dump(g, open(f'out/games/{gid}.json', 'w'), ensure_ascii=False)
for (gid, mk_), o in OLDC.items():
    if (gid, mk_) in seen: continue
    g = json.load(open(f'out/games/{gid}.json'))
    g.setdefault('changes', []).append(dict(as_of=AS, market='Side' if mk_ == 'side' else 'Total', **{'from': f"{o['pick']} ({o['tier']}, EXPERT_CONSENSUS, would-be)", 'to': 'No fit'}, line_from=o['line'], line_to=None,
        reason='Named experts across sources no longer agree by 2 or more on this side after the Dec 14 Action Network reread (CBS Sports, Covers and VSiN carried from Dec 12).', source='Action Network, CBS Sports, Covers, VSiN'))
    json.dump(g, open(f'out/games/{gid}.json', 'w'), ensure_ascii=False)
print('consensus preview docs', n, '; dropped vs Dec 13', len(set(OLDC) - seen), '; preview docs', len(glob.glob('out/preview/*.json')))
