"""Dec 8 after seed08: expert patches (Action Network only today) into game docs and preview docs; game doc pick summaries from the preview docs."""
import json, glob, os
os.chdir('/home/claude/season/nfl/dec08')
PULL = '2026-12-08 ~10:25 AM Phoenix'
gp, pp = {}, {}
for D in ('2026-12-10', '2026-12-13', '2026-12-14'):
    for nm, dst in (('game_patch', gp), ('pick_patch', pp)):
        p = f'eo/{D}/{nm}.json'
        if os.path.exists(p): dst.update(json.load(open(p)))
for gid, p in gp.items():
    f = f'out/games/{gid}.json'; g = json.load(open(f))
    g['experts'] = [dict(e, pulled_at=PULL) for e in p['experts']]; g['experts_consensus'] = p['experts_consensus']
    json.dump(g, open(f, 'w'), ensure_ascii=False)
n = 0
for k, p in pp.items():
    f = f'out/preview/{k[11:]}.json'
    if not os.path.exists(f): f = f'out/preview/{k}.json'
    if not os.path.exists(f): print('no preview doc for', k); continue
    d = json.load(open(f)); n += 1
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
    g['lines'].pop('draftkings_now', None)
    json.dump(g, open(f, 'w'), ensure_ascii=False)
print('game patches', len(gp), 'pick patches applied', n)
