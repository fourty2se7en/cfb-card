import sys, json, glob, os
os.chdir('/home/claude/season/nfl/dec06r2'); sys.path.insert(0, '/home/claude/season/nfl/dec06r2')
sys.argv = ['build_preview.py', '/home/claude/season/nfl/dec06r2/hub', '']; os.environ['PICK_AS_OF'] = '2026-12-06'
src = open('build_preview.py').read().split('\nPRE, GONE = {}, []')[0]
ns = {'__file__': '/home/claude/season/nfl/dec06r2/build_preview.py', '__name__': 'bp'}
exec(compile(src, 'build_preview.py', 'exec'), ns)
G = {f"{g['date']}_{g['away']}-{g['home']}": g for g in ns['S']['games']}
n = 0
for f in sorted(glob.glob('hub_out/preview/2026-12-06_*.json')):
    d = json.load(open(f))
    if (d.get('summary') and d.get('reasons')) or d['market'] == 'Prop': continue
    g = G[d['game_id']]; a, h = g['away'], g['home']
    for t in (a, h):
        if t not in ns['UNITS']:
            INJ = ns['INJ']; QBX = ns['QBX']
            qo = INJ.get(t, {}).get('starter') if INJ.get(t, {}).get('qb1_out') else (QBX[t]['name'] if t in QBX else (INJ[t]['qb1'] if t in INJ else None))
            ns['LINEUPS'][t], ns['UNITS'][t] = ns['LU'].build(t, qo, ns['INJR'].get(t), [m for m in ns['TRX'] if m['team'] == t])
    if d['market'] == 'Total':
        sd = 'Over' if d['pick'].startswith('Over') else 'Under'; o = 'Under' if sd == 'Over' else 'Over'
        d['reasons'] = ns['tot_items'](g, sd); d['against'] = ns['tot_items'](g, o); d['summary'] = ns['total_summary'](g, sd)
    else:
        t = d['pick'].split()[0]; o = h if t == a else a; ml = d['market'] == 'Moneyline'
        d['reasons'] = ns['side_items'](g, t, ml); d['against'] = ns['side_items'](g, o, ml)
        d['summary'] = ns['side_summary'](g, t, d['market'], d['line'], d['price'])
    gd = json.load(open(f"hub_out/games/{d['game_id']}.json"))
    d['experts'] = [e for e in gd.get('experts') or [] if e.get('market') == d['market']]
    on, why, _ = ns['tier_state'](d['rule'], d['tier']); d['tier_status'] = why
    json.dump(d, open(f, 'w'), default=str, ensure_ascii=False); n += 1
print('filled', n)
