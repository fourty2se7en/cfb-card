"""Patch pick docs after writeups (status record from meta, Why opener for the card pick), add them to hub ops, refresh game doc pick summaries."""
import json, glob, os
W='/home/claude/season/nfl/nov27'; os.chdir(W)
M=json.load(open('/tmp/hub/meta/nfl.json'))
R={r['key']:r for r in M['rules']}
ops=json.load(open('out/hub_ops.json'))
ops=[o for o in ops if '/picks/' not in o['path']]
docs={}
for f in sorted(glob.glob('out/picks/*.json')):
    i=os.path.basename(f)[:-5]; d=json.load(open(f))
    t=(R.get(d['rule'],{}).get('tiers') or {}).get(d['tier']) or {}
    re_=t.get('real')
    if re_:
        d.setdefault('rule_record',{})['status']=f"{re_['w']}-{re_['l']}-{re_['p']} {re_['u']:+.2f}u (tier {'on' if t.get('on') else 'off'})"
    if i=='2026-11-27_DEN-PIT_total_MODEL_ONLY_TOTAL':
        d['summary']={'for':("The model only total rule fires: our model projects Denver 24.0, Pittsburgh 18.4, a 42.4 total against 37.5, and the Over hits in 67% of 20,000 simulations against the 49.8% the +101 price needs. "
            "Denver scores 23.6 and allows 21.0 a game, Pittsburgh scores 21.4 and allows 20.1, so 37.5 sits about 6 points under what these offenses have produced. "
            "Our numbers already take 3.0 points off Pittsburgh for Mason Rudolph replacing Aaron Rodgers, and Denver's Jonah Coleman ran for 111 yards and three touchdowns on 24 carries last week with J.K. Dobbins suspended."),
          'against':("Action Network's sharp report shows sharp action and PRO systems on the Under, and 75% of tickets are on the Over, so the public is on this side. "
            "The total has fallen from 41.5 at DraftKings to 37.5, and Acrisure Stadium is forecast at 38F with 14 mph wind, and wind of 10 mph or more has favored unders. "
            "Rudolph has no starts this season (1 of 4 for 2 yards in relief) after Pittsburgh released Rodgers, Denver is without Dobbins and S Taylor Rapp, and Pittsburgh is without OLB Alex Highsmith.")}
    json.dump(d,open(f,'w'),ensure_ascii=False); docs[i]=d
    ops.append({'op':'set','path':f'sports/nfl/picks/{i}','data':d})
for o in ops:
    if '/games/' in o['path']:
        for m in ('side','total'):
            x=o['data']['picks'].get(m) or {}
            if x.get('doc_id') in docs: x['summary']=docs[x['doc_id']].get('summary')
json.dump(ops,open('out/hub_ops.json','w'),ensure_ascii=False,separators=(',',':'))
for o in ops: print(o['op'],o['path'],len(json.dumps(o)))
