import json, re, sys
sys.path.insert(0, '/home/claude/season/nfl/nov21')
NN = {'TEN':'titans','DAL':'cowboys','TB':'buccaneers','DET':'lions','ARI':'cardinals','KC':'chiefs','MIA':'dolphins','BUF':'bills','BAL':'ravens','CAR':'panthers',
      'NO':'saints','CHI':'bears','PIT':'steelers','PHI':'eagles','NYJ':'jets','LAC':'chargers','JAC':'jaguars','NYG':'giants','LV':'raiders','DEN':'broncos',
      'MIN':'vikings','SF':'49ers','CIN':'bengals','WAS':'commanders'}
rows, meta, units = [], [], {}
for l in open('/home/claude/an/experts_nov20.txt').read().split('#NFL', 1)[1].splitlines():
    if not l.strip(): continue
    if l.startswith('#'): break
    g, name, handle, rec, pick, price, u = l.split('|')
    if '(' in pick: continue   # halves dropped
    a, h = g.split('@'); slug = f'{NN[a]}-{NN[h]}'
    pr = price if price.startswith(('-', '+')) else '+' + price
    pk = pick.replace('JAC ', 'JAX ') + pr
    wlp = rec.split()[0]
    rows.append(f'{slug}|{name}|{wlp}|{pk}')
    meta.append(dict(slug=slug, name=name, record=f"{wlp} last 30 days ({rec.split()[1]})", pick=pk, url=f'https://www.actionnetwork.com/picks/profile/{handle}'))
    units[f'{name}|{pk}'] = u
open('experts_raw.txt', 'w').write('# Action Network expert picks (named experts), Week 11 read Fri Nov 20 ~12:10 PM Phoenix via Chrome (cfb-card season/data/an/2026-11-20/experts_nov20.txt). game slug|name|last 30d W-L-P|pick. 1H pick dropped.\n' + '\n'.join(rows) + '\n')
json.dump(meta, open('experts_an_meta.json', 'w'), indent=1)
json.dump(units, open('tools/expert_units.json', 'w'), indent=1)
print(len(rows))
