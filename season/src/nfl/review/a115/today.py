"""Today's (Dec 13) games and Monday PIT@JAX: current vs candidate numbers and Model only fits at the card's line."""
import json, glob, re
exec(open('/home/claude/season/nfl/a115/evaluate.py').read().split("SETS =")[0])
PK = {}
for f in glob.glob('/tmp/hub/sports/nfl/picks/2026-12-1[34]*MODEL_ONLY_*.json'):
    d = json.load(open(f)); PK[(d['game_id'], d['market'])] = d
def num(s): return float(re.search(r'[-+]?\d+(\.\d+)?', str(s)).group(0))
def price(s): m = re.findall(r'[-+]\d{3}', str(s)); return float(m[-1]) if m else -110.0
def fs(ms, h, a): return f"{h} {-ms:+.1f}" if ms >= 0 else f"{a} {ms:+.1f}".replace('+', '+') if False else (f"{h} {-ms:+.1f}" if ms >= 0 else f"{a} {ms:+.1f}")
out = []
for r in R:
    if r['date'] < '2026-12-13': continue
    a, h = r['away'], r['home']; gid = f"{r['date']}_{a}-{h}"
    d = json.load(open(f'/tmp/hub/sports/nfl/games/{gid}.json')); L = d['lines']
    sh, tl = num(L['spread']['home']), num(L['total']['over'])
    ph, pa, po_, pu = price(L['spread']['home']), price(L['spread']['away']), price(L['total']['over']), price(L['total']['under'])
    ps, pt = PK.get((gid, 'Spread')), PK.get((gid, 'Total'))
    if ps:   # card's own line and price for the spread pick
        t = ps['pick'].split()[0]; ln = num(ps['pick'].split()[1]); sh = ln if t == h else -ln
        if t == h: ph = ps['price']
        else: pa = ps['price']
    if pt: tl = num(pt['pick'].split()[1]); po_ = pt['price'] if pt['pick'].startswith('Over') else po_; pu = pt['price'] if pt['pick'].startswith('Under') else pu
    row = dict(game=f"{a}@{h}", date=r['date'], flags=[(x['team'], x['starter'], x['n'], x['po']) for x in r['flags']], line_sp_h=sh, line_tot=tl,
               card_sp=(ps['pick'] + (' (would-be)' if ps.get('shadow') else ' (card)')) if ps else '', card_tot=(pt['pick'] + (' (would-be)' if pt.get('shadow') else ' (card)')) if pt else '')
    for vn in ('current (full 3.0)', 'fade after 3 starts', 'fade after 4 starts'):
        ms, mt = numbers(r, VARIANTS[vn])
        cw, cp = p_cover_home(ms, sh, tl, r.get('wind')); pc = cw/(1 - cp); pa_c = 1 - pc - cp
        ow, op = p_over(mt, tl); ow = ow/(1 - op); pu_ = 1 - ow
        sp = [f"{h} {sh:+g}" for p, pr in ((pc, ph),) if p - be(pr) >= 0.01] + [f"{a} {-sh:+g}" for p, pr in ((pa_c, pa),) if p - be(pr) >= 0.01]
        to = [f"Over {tl:g}" for p, pr in ((ow, po_),) if p - be(pr) >= 0.01] + [f"Under {tl:g}" for p, pr in ((pu_, pu),) if p - be(pr) >= 0.01]
        row[vn] = dict(our_spread=(f"{h} {-ms:+.1f}" if ms >= 0 else f"{a} {ms:+.1f}"), our_total=round(mt, 1),
                       mo_spread=sp[0] if sp else 'none', p_sp=round(max(pc, 1 - pc)*100, 1), mo_total=to[0] if to else 'none', p_tot=round(max(ow, pu_)*100, 1))
    out.append(row)
json.dump(out, open('/home/claude/season/nfl/a115/today.json', 'w'), indent=1)
for x in out:
    c, f3, f4 = x['current (full 3.0)'], x['fade after 3 starts'], x['fade after 4 starts']
    print(x['game'], x['flags'], '| line', x['line_sp_h'], x['line_tot'], '| card:', x['card_sp'], '/', x['card_tot'])
    for nm, v in (('cur', c), ('L3', f3), ('L4', f4)): print('   ', nm, v)
