import json, re
NN = {'TEN':'titans','DAL':'cowboys','TB':'buccaneers','DET':'lions','ARI':'cardinals','KC':'chiefs','MIA':'dolphins','BUF':'bills','BAL':'ravens','CAR':'panthers',
      'NO':'saints','CHI':'bears','PIT':'steelers','PHI':'eagles','NYJ':'jets','LAC':'chargers','JAC':'jaguars','NYG':'giants','LV':'raiders','DEN':'broncos',
      'MIN':'vikings','SF':'49ers','CIN':'bengals','WAS':'commanders'}
oldm = json.load(open('/home/claude/season/nfl/nov21/experts_an_meta.json'))
REC = {}
for m in oldm: REC[m['name']] = m['record']
rows, meta, units = [], [], {}
for l in open('/home/claude/an/experts_nfl_nov22.txt'):
    if l.startswith('#') or '::' not in l: continue
    g, rest = l.strip().split(' :: ', 1)
    a, h = g.split('@'); slug = f'{NN[a]}-{NN[h]}'
    for it in rest.split('; '):
        m = re.match(r'(.+?) \((\w+)\) (\w+ (?:ML )?[-+]?[\d.]+) ([-+]\d+)$', it.strip())
        if not m:
            m2 = re.match(r'(.+?) \((\w+)\) (\w+) ML ([-+]\d+)$', it.strip())
            if not m2: continue  # halves, quarters, alt lines dropped
            name, handle, tm, price = m2.groups(); pick = f'{tm} ML'; m = None
        else: name, handle, pick, price = m.groups()
        pk = pick.replace('JAC ', 'JAX ') + ('' if pick.endswith('ML') else '') + (' ' if pick.endswith('ML') else '') + price
        rec = REC.get(name, '')
        wlp = rec.split()[0] if rec else '0-0-0'
        rows.append(f'{slug}|{name}|{wlp}|{pk}')
        meta.append(dict(slug=slug, name=name, record=rec or None, pick=pk, url=f'https://www.actionnetwork.com/picks/profile/{handle}'))
open('experts_raw.txt', 'w').write('# Action Network expert picks (named experts, full game only), Week 11 read Sun Nov 22 ~10:30 AM Phoenix via Chrome (/home/claude/an/experts_nfl_nov22.txt). game slug|name|last 30d W-L-P (from the Nov 20 read where known)|pick. 1H, 2H, 1Q and alt lines dropped.\n' + '\n'.join(rows) + '\n')
json.dump(meta, open('experts_an_meta.json', 'w'), indent=1)
json.dump(units, open('tools/expert_units.json', 'w'), indent=1)
print(len(rows)); print('\n'.join(rows[:8]))
