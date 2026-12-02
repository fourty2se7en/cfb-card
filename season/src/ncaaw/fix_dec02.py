"""Dec 2 fixes after post_dec02.py: one book wording, same bet model line on card picks, LSU-UNC Under against text, A101 note on game docs."""
import json, pathlib, glob
O = pathlib.Path(__file__).parent.parent/'post02'
def fixw(s): return s.replace('Line moved toward it at both books', 'Line moved toward it at ESPN DraftKings (one book, credit pause)').replace('line moved toward it at both books', 'line moved toward it at ESPN DraftKings (one book, credit pause)')
for f in glob.glob(str(O/'*.json')):
    t = open(f).read(); t2 = fixw(t)
    if t2 != t: open(f, 'w').write(t2)
P = json.load(open(O/'picks.json')); G = json.load(open(O/'games.json'))
byid = {p['id']: p['data'] for p in P}
for p in P:
    d = p['data']
    if d.get('rules'):
        for r in d['rules'][1:]:
            sd = byid[r['doc_id']]; pj = (sd.get('model') or {}).get('projection')
            if pj: d['summary']['for'] += f" Our margin model has {pj.split()[0]} by {abs(float(pj.split()[1])):g}, {abs((sd['model'].get('edge') or 0)):g} points past the line ({r['label']}, {r['tier']} tier, same bet)."
    if p['id'] == '2026-12-02_LSU-UNC_total':
        d['summary']['against'] = ("The total rose 2 points since the open (146.5 to 148.5 at ESPN DraftKings), so the market has moved toward the Over. "
                                   "LSU scores 104.1 points per game (1st of 363) and shoots 53.7% (1st), and two of its last five games went over 148.")
    json.dump({k: v for k, v in d.items() if k != '_id'}, open(O/f"{p['id']}.json", 'w'))
json.dump(P, open(O/'picks.json', 'w'))
for g in G:
    d = g['data']
    for kind in ('side', 'total'):
        e = d['picks'].get(kind) or {}
        if e.get('doc_id') and e['doc_id'] in byid: e['summary'] = byid[e['doc_id']]['summary']; e['rules'] = byid[e['doc_id']].get('rules')
    d['splits'] = [{'market': m, 'missing': True, 'note': "No splits for women's games (A101): Action Network shows N/A for tickets and money"} for m in ('Spread', 'Total', 'Moneyline')]
    json.dump(d, open(O/f"{g['id']}.json", 'w'))
json.dump(G, open(O/'games.json', 'w'))
print('ok', len(P), len(G))
