"""Dec 14: hub copies (card picks trimmed: top 5 experts; would-be slim; game docs slim, full docs stay in the repo ledger and the snapshot)."""
import json, glob, os
os.makedirs('hubw/picks', exist_ok=True); os.makedirs('hubw/games', exist_ok=True)
for f in glob.glob('hubw/*/*.json'): os.remove(f)
EK = ('name', 'platform', 'pick', 'market', 'record')
SLIM = ('date', 'week', 'game', 'away', 'home', 'time', 'market', 'pick', 'price', 'line', 'tier', 'tier_basis', 'rule', 'rule_label', 'shadow', 'conflict',
        'result', 'final', 'issued', 'game_id', 'doc_id', 'team', 'line_source', 'sport', 'model')
for f in sorted(glob.glob('out/picks/2026-12-14_*.json')):
    d = json.load(open(f)); i = os.path.basename(f)[:-5]
    if d.get('shadow'):
        h = {k: d[k] for k in SLIM if k in d}; h['slim'] = True
        h['summary'] = {'for': (d.get('summary') or {}).get('for', '')[:400]}
    else:
        h = dict(d); h['experts'] = [{k: e[k] for k in EK if k in e} for e in (d.get('experts') or [])[:5]]
        for k in ('reasons', 'against'):
            L = [{kk: r.get(kk) for kk in ('label', 'detail', 'points', 'source', 'market') if r.get(kk) is not None} for r in d.get(k) or []]
            h[k] = [r for r in L if r.get('points') is not None or r['label'] in ('Card projection side', 'Card total projection', 'Experts')]
    json.dump(h, open(f'hubw/picks/{i}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
GK = ('sport', 'date', 'time', 'kickoff_label', 'week', 'status', 'away', 'home', 'venue', 'neutral', 'conference_game', 'weather', 'rain_impact', 'lines', 'model',
      'splits', 'moves', 'qbs', 'move_why', 'reasons')  # Dec 14: reasons feed the Signals section
for f in sorted(glob.glob('out/games/2026-12-14_*.json')):
    g = json.load(open(f)); i = os.path.basename(f)[:-5]
    h = {k: g[k] for k in GK if k in g}
    P = {}
    for m, x in (g.get('picks') or {}).items():
        x = dict(x); x['would_be'] = [{k: w[k] for k in ('pick', 'rule', 'tier') if k in w} for w in x.get('would_be') or []]
        if 'analysis' in x: x['analysis'] = x['analysis'][:450]
        if 'none' in x: x['none'] = x['none'][:400]
        P[m] = x
    h['picks'] = P
    for m_ in ('spread', 'total'):
        if h.get('move_why', {}).get(m_): h['move_why'][m_] = h['move_why'][m_][:600]
    h['injuries'] = [{k: r.get(k) for k in ('team', 'player', 'pos', 'status') if r.get(k)} for r in g.get('injuries') or [] if r.get('status') in ('Out', 'Doubtful', 'Injured Reserve')][:16]
    h['notes'] = [n[:300] for n in g.get('notes') or [] if n.startswith(('Weather', 'Backup QB', 'QB watch'))][:4]
    h['hub_slim'] = 'Lineups, units, trends, game log, experts, news, changes and history are in the repo ledger and the Season Cards snapshot.'
    json.dump(h, open(f'hubw/games/{i}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for s in ('picks', 'games'):
    L = glob.glob(f'hubw/{s}/*.json'); print(s, len(L), sum(os.path.getsize(x) for x in L))
