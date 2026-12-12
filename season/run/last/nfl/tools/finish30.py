"""Patch pick docs after writeups (status record from meta, Why opener for the card pick), add them to hub ops, refresh game doc pick summaries."""
import json, glob, os
W='/home/claude/season/nfl/nov30'; os.chdir(W)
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
    FILL="Neither team made a trade or put a starter on IR in the trade deadline window (Oct 27 to Nov 11). "
    TBF="Tampa Bay won the October 25 meeting 43-13 at Carolina, and Carolina is without LBs Bobby Okereke (foot) and Patrick Jones II (ankle), both ruled out, which thins the defense in front of Tampa Bay's run game. "
    TBA=" Tampa Bay is 1-4 at home and has lost two straight, and its secondary is short: S Antoine Winfield Jr. (ankle) and CB Josh Hayes (knee) are out and CB Benjamin Morrison went on IR Saturday (ESPN injury feed), facing Bryce Young after his 254 yard, two touchdown game in the 35-33 win over Baltimore."
    for k in ('for','against'):
        d['summary'][k]=d['summary'][k].replace(FILL,'').replace('69°F with 9 mph wind','69°F with 4 mph wind (gusts to 15)')
    if i.endswith(('_ml_fav_ml','_side_spread')):
        d['summary']['for']=d['summary']['for'].replace("Tampa Bay is 3-7", TBF+"Tampa Bay is 3-7")
        d['summary']['against']+=TBA
    if i.endswith('_side_NFL_DIV_DOG'):
        d['summary']['for']+=" Carolina is 3-2 on the road and Tampa Bay 1-4 at home; Tampa Bay is without S Antoine Winfield Jr. and CB Josh Hayes and put CB Benjamin Morrison on IR, against Bryce Young coming off 254 yards and two touchdowns in the 35-33 win over Baltimore."
        d['summary']['against']=d['summary']['against'].replace(FILL,'').replace("Tampa Bay is 3-7", TBF+"Tampa Bay is 3-7")
    if i.endswith('_total_MODEL_ONLY_TOTAL'):
        d['summary']['against']=("78% of tickets and 81% of the money are on the Over, so the bigger public bets are there too. The October 25 meeting went 43-13 (56 points), Carolina allows 26.9 points a game, "
            "and both defenses are missing starters: Tampa Bay S Antoine Winfield Jr. and CB Josh Hayes are out with CB Benjamin Morrison on IR, and Carolina LBs Bobby Okereke and Patrick Jones II are out.")
    json.dump(d,open(f,'w'),ensure_ascii=False); docs[i]=d
    ops.append({'op':'set','path':f'sports/nfl/picks/{i}','data':d})
for o in ops:
    if '/games/' in o['path']:
        for m in ('side','total'):
            x=o['data']['picks'].get(m) or {}
            if x.get('doc_id') in docs: x['summary']=docs[x['doc_id']].get('summary')
json.dump(ops,open('out/hub_ops.json','w'),ensure_ascii=False,separators=(',',':'))
for o in ops: print(o['op'],o['path'],len(json.dumps(o)))
