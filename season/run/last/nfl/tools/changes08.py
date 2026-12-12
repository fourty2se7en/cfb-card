"""Dec 8: first Week 14 preview. Each game doc gets one change entry per market group: from 'No preview' (lookahead opener) to today's
card pick in waiting, with the line move from the DraftKings lookahead opener and the reason from move_why."""
import json, glob
W = '/home/claude/season/nfl/dec08'
DK = {r.split()[1]: r.split() for r in open(f'{W}/dk_today.txt').read().splitlines()[1].split(';')}
def fs(x): x = float(x); return 'PK' if x == 0 else (f'+{x:g}' if x > 0 else f'{x:g}')
for f in sorted(glob.glob(f'{W}/out/games/*.json')):
    g = json.load(open(f)); gid = f.split('/')[-1][:-5]; a, h = gid.split('_')[1].split('-'); d = DK[f'{a}@{h}']
    ch = [c for c in g.get('changes') or [] if c.get('as_of') != '2026-12-08']
    nc = {'Side': [], 'Total': []}
    for f2 in glob.glob(f'{W}/out/preview/2026-12-08_{gid}_*.json'):
        p = json.load(open(f2))
        if not p['shadow']: nc['Total' if p['market'] == 'Total' else 'Side'].append(f"{p['pick']} ({p['tier']}, {p['rule']})")
    for G_ in ('Side', 'Total'):
        lf = f"{h} {fs(d[2])}" if G_ == 'Side' else d[4]; lt = f"{h} {fs(d[3])}" if G_ == 'Side' else d[5]
        ch.append(dict(as_of='2026-12-08', market=G_, **{'from': 'No preview yet (first Week 14 preview)', 'to': ', '.join(nc[G_]) or 'No pick'},
                       line_from=f'{lf} (DraftKings lookahead opener)', line_to=f'{lt} (Odds API median of books)',
                       reason=g['move_why']['spread' if G_ == 'Side' else 'total'],
                       source='Odds API open read Dec 7, DraftKings opener via ESPN, Action Network (Chrome Dec 8), ESPN injury and news feeds, Covers opening lines (Dec 8)'))
    g['changes'] = ch
    json.dump(g, open(f, 'w'), ensure_ascii=False)
print('changes added')
