"""Nov 23 MNF r2: update CIN@WAS pick docs in place (as_of 2026-11-23 preview docs), change entries vs Sunday's docs, game doc merge. Props untouched (props tasks)."""
import json, glob, os, sys, re
sys.path.insert(0, '/home/claude/cfb-card/season'); os.chdir('/home/claude/cfb-card')
import ledger as L
W = '/home/claude/season/nfl/nov23'; os.chdir(W)
GID = '2026-11-23_CIN-WAS'; NOW = '2026-11-23 4:35 PM Phoenix'
SRC = 'ESPN DraftKings line (credit pause, one book)'
gc = L.read_coll('sports/nfl/games'); pc = L.read_coll('sports/nfl/picks')
ops = []; summ = []
def fixs(s): return s.replace(', so this is a would-be pick only, so this is a would-be pick only', ', so this is a would-be pick only') if isinstance(s, str) else s
EXP = [('Stuckey','WAS +6.5 -115','Spread'),('Kody Malstrom','Under 54.5 -115','Total'),('Anthony Dabbundo','WAS +6 -100','Spread'),('Doug Ziefel','Over 51.5 -110','Total'),('Doug Ziefel','CIN -4.5 -110','Spread'),('Ryan Minion','WAS +6 -110','Spread'),('Brandon Kravitz','WAS +6 -101','Spread'),('Anders','WAS +6.5 -115','Spread'),('Frank Ammirante','WAS +6 -105','Spread'),('Adam Kaufman','CIN -5.5 -120','Spread'),('John Feltman','WAS +7.5 -130','Spread'),('Kendra Middleton','WAS +5.5 -105','Spread')]
experts = [dict(name=n, platform='Action Network', pick=p, market=m, pulled_at='2026-11-23 ~4:05 PM Phoenix') for n, p, m in EXP]
cardg = []
for f in sorted(glob.glob(f'hub_out/preview/2026-11-23_{GID}_*.json')):
    if '_prop_' in f: continue
    d = json.load(open(f)); i = os.path.basename(f)[11:-5]
    for k in ('as_of', 'preview', 'game_date', 'change'): d.pop(k, None)
    d.update(date=GID[:10], result='pending', final='', issued=NOW, team=d['pick'].split()[0], line_source=SRC, run='r2')
    d['conflict'] = fixs(d.get('conflict'))
    d['reasons'] = [{k: v for k, v in r.items() if k != 'source' or r.get('points')} for r in d.get('reasons') or []]
    d['against'] = [{k: v for k, v in r.items() if k != 'source' or r.get('points')} for r in d.get('against') or []]
    if d.get('shadow') and not d.get('conflict'): d['conflict'] = d.pop('tier_status', '') or 'Tier is off'
    else: d.pop('tier_status', None)
    d['experts'] = [e for e in experts if e['market'] == d['market']]
    o = pc.get(i)
    if o:
        if o.get('pick') != d['pick'] or o.get('price') != d['price'] or o.get('tier') != d['tier'] or bool(o.get('shadow')) != bool(d.get('shadow')):
            d['change'] = {'from_as_of': '2026-11-22', 'from': f"{o.get('pick')} {o.get('price')} ({o.get('tier')}, {'would-be' if o.get('shadow') else 'card'})",
                           'reason': ('Line move only, no news found: ' if o.get('pick') != d['pick'] else 'Price move only, same pick and tier: ') +
                                     f"Sunday read {o.get('pick')} {o.get('price')} (Odds API median), Monday 4:07 PM ESPN DraftKings {d['pick']} {d['price']}. Jayden Daniels confirmed (no designation on the final report). Splits and sharp report reread ~4:05 PM.",
                           'source': 'ESPN DraftKings, Action Network'}
        else: d.pop('change', None)
    else:
        d['change'] = {'from_as_of': '2026-11-22', 'from': 'No fit', 'reason': 'New fit on the Monday 4:07 PM read', 'source': 'ESPN DraftKings, Action Network'}
    ov = (o or {}).get('_v')
    op = {'op': 'set', 'path': f'sports/nfl/picks/{i}', 'data': d}
    if ov: op['ifVersion'] = ov
    ops.append(op)
    if not d.get('shadow'): cardg.append((i, d))
    summ.append((i, d['pick'], d['price'], d['rule'], d['tier'], 'wb' if d.get('shadow') else 'CARD', (d.get('change') or {}).get('from')))
# stale Sunday docs that no longer fit
for i, o in pc.items():
    if i.startswith(GID) and '_prop_' not in i and not any(x['path'].endswith('/' + i) for x in ops):
        summ.append((i, 'NO LONGER FITS', o.get('pick'), o.get('rule'), o.get('tier'), 'stale', None))
gd = json.load(open(f'hub_out/games/{GID}.json'))
pk = gd['picks']
for m in ('side', 'total'):
    x = pk.get(m) or {}
    for w in x.get('would_be') or []: w['why'] = fixs(w.get('why'))
    cd = [(i, d) for i, d in cardg if (d['market'] == 'Total') == (m == 'total')]
    if cd:
        i, d = cd[0]
        pk[m] = {'pick': d['pick'], 'price': d['price'], 'tier': d['tier'], 'rule_label': d['rule_label'], 'doc_id': i, 'market': d['market'], 'summary': d.get('summary'), 'would_be': x.get('would_be', [])}
    else:
        wb = x.get('would_be') or []
        pk[m] = {'none': 'No rule tier that is on fits this market on the Monday 4:07 PM read. ' + ('Would-be fits (tiers off): ' + '; '.join(f"{w['pick']} ({w['rule']}, {w['tier']})" for w in wb) + '.' if wb else ''),
                 'analysis': (x.get('analysis') or '') + (' Jayden Daniels is confirmed to start (no designation on the final report).' if m == 'side' else ''), 'would_be': wb}
old = gc[GID]
ch = list(old.get('changes') or [])
ch.append({'as_of': '2026-11-23', 'market': 'Side', 'from': 'WAS +6 -110 (would-be, Strong, 5 rules)', 'to': 'WAS +6 +100 (would-be, Strong, 5 rules incl. WAS ML +237)', 'line_from': 6.0, 'line_to': 6.0,
           'reason': 'Price move only, no pick change. Signal lead toward WAS 6 to 5 (big money left the WAS spread; model projections now on WAS). Daniels confirmed. No tier that is on fits.', 'source': 'ESPN DraftKings 4:07 PM, Action Network ~4:05 PM'})
ch.append({'as_of': '2026-11-23', 'market': 'Total', 'from': 'Under 55 -110 (would-be, Lean)', 'to': 'Under 54.5 -106 (would-be, Lean)', 'line_from': 55, 'line_to': 54.5,
           'reason': 'Line move only, no news found. Model 54.4, under 50.8% vs 51.5% break even, so Model only Total (Lean tier on) does not fit.', 'source': 'ESPN DraftKings 4:07 PM'})
gd['lines']['book'] = SRC; gd['lines']['read_at'] = '4:07 PM'
for h in gd.get('line_history') or []:
    if h.get('as_of') == '2026-11-23': h['source'] = SRC
notes = [n for n in (old.get('notes') or []) if not n.startswith('Game day picks posted') and not n.startswith('MNF update')]
notes.append('MNF update Nov 23 ~4:35 PM Phoenix (second run, no regrade): ESPN DraftKings lines 4:07 PM (credit pause, one book; no first half lines or team totals), Action Network splits, sharp report and experts ~4:05 PM, Daniels confirmed. No card pick: every fit is from a tier that is off.')
m = {k: gd.get(k) for k in ('picks', 'lines', 'splits', 'moves', 'qbs', 'line_history', 'pick_history', 'reasons')}
m.update(changes=ch, notes=notes, status='scheduled', experts=experts)
ops.append({'op': 'merge', 'path': f'sports/nfl/games/{GID}', 'data': m, 'ifVersion': old['_v']})
json.dump(ops, open('s23/ops.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for s in summ: print(*s)
print(len(ops), 'ops', len(json.dumps(ops)), 'bytes')
