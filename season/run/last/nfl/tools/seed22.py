"""Nov 22 game day: turn as_of 2026-11-22 preview docs into pick docs, props from season/props_build.py, game doc merges. Writes s22b/<phase>_ops.json"""
import json, glob, os, sys, re
sys.path.insert(0, '/home/claude/cfb-card/season'); os.chdir('/home/claude/cfb-card')
import ledger as L
os.chdir('/home/claude/season/nfl/nov22')
PH = sys.argv[1]; GIDS = sys.argv[2].split(',')
NOW = '2026-11-22 10:40 AM Phoenix' if len(sys.argv) < 4 else sys.argv[3]
def ld(p): x = json.load(open(p)); return x.get('data', x)
gv = {i: d.get('_v') for i, d in L.read_coll('sports/nfl/games').items()}
pv = {i: d.get('_v') for i, d in L.read_coll('sports/nfl/picks').items()}
bv = {i: d.get('_v') for i, d in L.read_coll('sports/nfl/picks_bg').items()}
old = {os.path.basename(f)[11:-5]: ld(f) for f in glob.glob('/tmp/hub_nfl/sports/nfl/preview/2026-11-21_*.json')}
props = json.load(open('/tmp/props22.json'))['nfl']
DROP_P = {'props_source_file', 'rule_key', 'prop_rule', 'projected', 'books', 'model', 'tier_record', 'book', 'read_at', 'team_name', 'logged_at', 'doc_id', 'sport'}
ops = []; summ = []
def cx(L): return [{k: e.get(k) for k in ('name','platform','pick','market','record','card_record','url','list_url') if e.get(k) is not None} for e in (L or [])]
def op(path, data, vmap, i, merge=False):
    v = vmap.get(i)
    o = {'op': 'merge' if merge else 'set', 'path': path, 'data': data}
    if v: o['ifVersion'] = v
    ops.append(o)
for gid in GIDS:
    gd = json.load(open(f'hub_out/games/{gid}.json'))
    cardg = []
    for f in sorted(glob.glob(f'hub_out/preview/2026-11-22_{gid}_*.json')):
        if '_prop_' in f: continue
        d = json.load(open(f)); i = os.path.basename(f)[11:-5]
        for k in ('as_of', 'preview', 'game_date', 'change'): d.pop(k, None)
        d.update(date=gid[:10], result='pending', final='', issued=NOW, team=d['pick'].split()[0])
        d['reasons'] = [{k: v for k, v in r.items() if k != 'source' or r.get('points')} for r in d.get('reasons') or []]
        d['against'] = [{k: v for k, v in r.items() if k != 'source' or r.get('points')} for r in d.get('against') or []]
        if d.get('shadow') and not d.get('conflict'): d['conflict'] = d.pop('tier_status', '') or 'Tier is off'
        else: d.pop('tier_status', None)
        o = old.get(i)
        if o and (o['pick'] != d['pick'] or o['tier'] != d['tier'] or bool(o.get('shadow')) != bool(d.get('shadow'))):
            d['change'] = {'from_as_of': '2026-11-21', 'from': f"{o['pick']} ({o['tier']}, {'would-be' if o.get('shadow') else 'card in waiting'})", 'reason': 'line move since the Nov 21 preview read (Odds API Nov 22 10:12 AM read); splits and sharp report reread Nov 22 ~10:20 AM', 'source': 'The Odds API, Action Network'}
        elif not o:
            d['change'] = {'from_as_of': '2026-11-21', 'from': 'No fit', 'reason': 'new fit on the Nov 22 game day read (lines Odds API 10:12 AM, Action Network splits and sharp report ~10:20 AM)', 'source': 'The Odds API, Action Network'}
        d['experts'] = cx(d.get('experts'))
        op(f'sports/nfl/picks/{i}', d, pv, i)
        if not d.get('shadow'): cardg.append((i, d))
        summ.append(('G', i, d['pick'], d['price'], d['rule'], d['tier'], 'wb' if d.get('shadow') else 'CARD'))
    gp = []
    for p in props:
        if p['game_id'] != gid: continue
        i = p['doc_id']; p = {k: v for k, v in p.items() if k not in DROP_P}
        p['issued'] = NOW; p['sport'] = 'nfl'
        if isinstance(p.get('last5'), dict): p['last5'].pop('order', None)
        if isinstance(p.get('matchup'), dict): p['matchup'] = {k: p['matchup'].get(k) for k in ('opp', 'vs', 'rank', 'of', 'allowed_per_game', 'effect')}
        if p.get('summary'): p['summary'].pop('by', None)
        if p['shadow']: op(f'sports/nfl/picks_bg/{i}', p, bv, i)
        else: op(f'sports/nfl/picks/{i}', p, pv, i)
        summ.append(('P', i, p['pick'], p['price'], p['rule'], p['tier'], 'wb' if p['shadow'] else 'CARD'))
        gp.append({k: p.get(k) for k in ('player', 'team', 'stat', 'line', 'side', 'price', 'proj', 'hit_pct', 'needed_pct', 'edge', 'hit5', 'avg5', 'season_avg', 'doc_id', 'tier')} | {'grade': 'pass' if p['shadow'] else 'PLAY', 'last5': (p.get('last5') or {}).get('values') if isinstance(p.get('last5'), dict) else p.get('last5'), 'last5_label': p['stat']})
    # game doc merge
    pk = gd['picks']
    for m in ('side', 'total'):
        x = pk.get(m) or {}
        cd = [d for i, d in cardg if (d['market'] == 'Total') == (m == 'total')]
        if cd:
            i, d = next((i, d) for i, d in cardg if d is cd[0])
            pk[m] = {'pick': d['pick'], 'price': d['price'], 'tier': d['tier'], 'rule_label': d['rule_label'], 'doc_id': i, 'market': d['market'], 'summary': d.get('summary'), 'would_be': x.get('would_be', [])}
        else:
            wb = x.get('would_be') or []
            pk[m] = {'none': ('No rule tier that is on fits this market today. ' + ('Would-be fits (tiers off): ' + '; '.join(f"{w['pick']} ({w['rule']}, {w['tier']})" for w in wb) + '.' if wb else 'No rule fits on the game day read.')),
                     'analysis': x.get('analysis') or '', 'would_be': wb}
    ch = [c for c in (gd.get('changes') or []) if c.get('as_of') != '2026-11-22']
    for i, d in cardg:
        if d.get('change'): ch.append({'as_of': '2026-11-22', 'market': 'Total' if d['market'] == 'Total' else 'Side', 'from': d['change']['from'], 'to': f"{d['pick']} ({d['tier']}, card, {d['rule_label']})", 'reason': d['change']['reason'], 'source': d['change']['source']})
    o_ = {k: v for k, v in old.items() if k.startswith(gid) and '_prop_' not in k and not v.get('shadow')}
    for k, v in o_.items():
        nd = next((d for i, d in cardg if i == k), None)
        if nd and nd['pick'] != v['pick']:
            ch.append({'as_of': '2026-11-22', 'market': 'Total' if v['market'] == 'Total' else 'Side', 'from': f"{v['pick']} (preview Nov 21)", 'to': f"{nd['pick']} (card)", 'line_from': v['line'], 'line_to': nd['line'], 'reason': 'line move only, no news found (same rule, same side; number moved on the Nov 22 10:12 AM Odds API read)', 'source': 'The Odds API'})
    notes = [n for n in (gd.get('notes') or []) if 'Weather' not in n and 'weather' not in n]
    notes.append('Weather: Open-Meteo kickoff forecast not read this run (blocked, B149); no rain or wind input in the model today.')
    notes.append('Game day picks posted Nov 22 ~10:40 AM Phoenix from the 10:12 AM Odds API read, Action Network splits (~10:20 AM), sharp report (~10:25 AM) and experts (~10:30 AM).')
    m = {k: gd.get(k) for k in ('picks', 'lines', 'splits', 'moves', 'qbs', 'line_history', 'pick_history', 'experts', 'reasons')}
    m['experts'] = cx(m['experts'])
    m.update(changes=ch, notes=notes, status='scheduled', props=[x for x in gp if x['grade'] == 'PLAY'], props_note=f"{sum(1 for x in gp if x['grade'] == 'PLAY')} prop picks from active tiers; {sum(1 for x in gp if x['grade'] != 'PLAY')} would-be prop picks (tiers off) are in picks_bg.", preview_note={'__delete__': True}, weather='Not read this run (Open-Meteo blocked, B149)')
    op(f'sports/nfl/games/{gid}', m, gv, gid, merge=True)
card = [o for o in ops if '/picks/' in o['path'] and not o['data'].get('shadow')]
gdocs = [o for o in ops if '/games/' in o['path']]
wbg = [o for o in ops if '/picks/' in o['path'] and o['data'].get('shadow')]
wbp = [o for o in ops if '/picks_bg/' in o['path']]
def chunks(L, mx=30000):
    out, cur, sz = [], [], 0
    for o in L:
        n = len(json.dumps(o, ensure_ascii=False, separators=(',', ':')))
        if cur and (sz + n > mx or len(cur) >= 50): out.append(cur); cur, sz = [], 0
        cur.append(o); sz += n
    if cur: out.append(cur)
    return out
k = 0
for nm, L in (('card', card), ('wbg', wbg), ('wbp', wbp), ('games', gdocs)):
    for c in chunks(L):
        k += 1; json.dump(c, open(f's22b/{PH}_{k:02d}_{nm}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
        print(f'{PH}_{k:02d}_{nm}', len(c), len(json.dumps(c, ensure_ascii=False, separators=(',', ':'))))
json.dump(ops, open(f's22b/{PH}_ops.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for s in summ:
    if s[-1] == 'CARD': print(*s)
print(PH, len(ops), 'ops', sum(1 for s in summ if s[-1] == 'wb'), 'would-be', len(json.dumps(ops, ensure_ascii=False, separators=(',', ':'))), 'bytes')
