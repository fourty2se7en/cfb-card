"""Dec 13 game day (Week 14): Sunday preview docs (as_of 2026-12-13) become card pick docs (out/picks) and would-be docs; game docs get card picks or No pick;
PIT@JAX (Mon) stays a preview. Change entries vs the Dec 12 preview already sit on each doc (seed13/post13)."""
import json, glob, os, re
RL = {k: r.get('label') or r['key'] for r in __import__('json').load(open('/tmp/hub/meta/nfl.json'))['rules'] for k in (r.get('keys') or [r['key']])}  # Dec 13 (Trina): labels, never raw rule keys
W = '/home/claude/season/nfl/dec13'; os.chdir(W)
NOW = '2026-12-13 ~8:15 AM Phoenix'
M = json.load(open('/tmp/hub/meta/nfl.json')); R = {r['key']: r for r in M['rules']}
os.makedirs('out/picks', exist_ok=True)
summ, docs = [], {}
for f in sorted(glob.glob('out/preview/2026-12-13_2026-12-13_*.json')):
    if '_prop_' in f: continue
    d = json.load(open(f)); i = os.path.basename(f)[11:-5]
    for k in ('as_of', 'preview', 'game_date'): d.pop(k, None)
    ts = d.pop('tier_status', '')
    d.update(date='2026-12-13', result='pending', final='', issued=NOW, team=d['pick'].split()[0], doc_id=i)
    if d.get('shadow') and not d.get('conflict'): d['conflict'] = ts or 'Tier is off'
    t = (R.get(d['rule'], {}).get('tiers') or {}).get(d['tier']) or {}
    re_ = t.get('real')
    if re_: d.setdefault('rule_record', {})['status'] = f"{re_['w']}-{re_['l']}-{re_['p']} {re_['u']:+.2f}u (tier {'on' if t.get('on') else 'off'})"
    if d.get('rule') == 'EXPERT_CONSENSUS' and not t.get('on'): d['shadow'] = True; d.setdefault('conflict', 'FG Expert Consensus tier is off')
    json.dump(d, open(f'out/picks/{i}.json', 'w'), ensure_ascii=False); docs[i] = d
    summ.append((i, d['pick'], d['price'], d['rule'], d['tier'], 'wb' if d.get('shadow') else 'CARD', (d.get('change') or {}).get('from', '')))
# game docs
for f in sorted(glob.glob('out/games/2026-12-13_*.json')):
    gid = os.path.basename(f)[:-5]; g = json.load(open(f))
    for m in ('side', 'total'):
        x = g['picks'].get(m) or {}
        wb_old = x.get('would_be') or []
        cd = [(i, d) for i, d in docs.items() if d['game_id'] == gid and (d['market'] == 'Total') == (m == 'total') and not d.get('shadow')]
        wb = [dict(pick=d['pick'], rule=d['rule'], tier=d['tier'], why=d.get('conflict', '')) for i, d in docs.items()
              if d['game_id'] == gid and (d['market'] == 'Total') == (m == 'total') and d.get('shadow')]
        if cd:
            cd.sort(key=lambda p: ['Lean', 'Solid', 'Strong'].index(p[1]['tier']), reverse=True)
            i, d = cd[0]
            g['picks'][m] = dict(pick=d['pick'], price=d['price'], tier=d['tier'], rule_label=d['rule_label'], doc_id=i, market=d['market'], line_source='Odds API median of books',
                                 summary=d.get('summary'), would_be=wb)
            if len(cd) > 1: g['picks'][m]['also'] = [dict(pick=d2['pick'], price=d2['price'], tier=d2['tier'], rule_label=d2['rule_label'], doc_id=i2) for i2, d2 in cd[1:]]
        else:
            an = re.sub(r'Picks post on game day \([^)]*\)\. ?', '', x.get('analysis') or '').strip()
            nn = re.sub(r'Picks post on game day \([^)]*\)\. ?', '', x.get('none') or '').replace('As of today no', 'No').strip()
            if wb: nn = (nn + ' Would-be fits (tiers off): ' + '; '.join(f"{w['pick']} ({w.get('rule_label') or RL.get(w['rule'], w['rule'])}, {w['tier']})" for w in wb) + '.').strip()
            g['picks'][m] = dict(none=nn or 'No rule tier that is on fits this market on the game day read.', analysis=an, would_be=wb)
    # pick_history entries for today become card or would-be issued picks
    g['status'] = 'scheduled'; g.pop('preview_note', None)
    json.dump(g, open(f, 'w'), ensure_ascii=False)
for s in summ: print(*s, sep=' | ')
print(len(docs), 'pick docs;', sum(1 for d in docs.values() if not d.get('shadow')), 'card')
