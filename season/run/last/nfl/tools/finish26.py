"""Patch pick docs after writeups (status record from meta, Why opener for the card pick), add them to hub ops, refresh game doc pick summaries."""
import json, glob, os
W='/home/claude/season/nfl/nov26'; os.chdir(W)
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
    if i=='2026-11-26_PHI-DAL_side_MODEL_ONLY_SPREAD':
        d['summary']['for']=("The model only spread rule fires: our number is Dallas -6.9, 1.6 points short of the -8.5 line (54% cover in 20,000 simulations against 52.4% needed). Philadelphia also carries the division underdog and NFL.com rankings overreaction signals. "+d['summary']['for'])
        d['summary']['against']=(d['summary']['against']+" Sharp action and the top experts tag sit on Dallas, and the line moved 7 points toward Dallas from the -1.5 lookahead opener once Hurts went on IR.")
    json.dump(d,open(f,'w'),ensure_ascii=False); docs[i]=d
    ops.append({'op':'set','path':f'sports/nfl/picks/{i}','data':d})
for o in ops:
    if '/games/' in o['path']:
        for m in ('side','total'):
            x=o['data']['picks'].get(m) or {}
            if x.get('doc_id') in docs: x['summary']=docs[x['doc_id']].get('summary')
json.dump(ops,open('out/hub_ops.json','w'),ensure_ascii=False,separators=(',',':'))
for o in ops: print(o['op'],o['path'],len(json.dumps(o)))
