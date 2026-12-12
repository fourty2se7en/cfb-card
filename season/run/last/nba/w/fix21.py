import json,glob,re
M=json.load(open('/tmp/hub_nba/meta/nba.json'));R={r['key']:r for r in M['rules']}
def rec(x): return None if not x else f"{x['w']}-{x['l']}"+(f"-{x['p']}" if x.get('p') else '')+f" {x['u']:+.2f}u"
def why_off(rk,t):
    tr=(R[rk].get('tiers') or {}).get(t) or {}; r=tr.get('real'); n=(r['w']+r['l']+r.get('p',0)) if r else 0
    lab=R[rk].get('label') or rk
    if not r: return f"the {t} tier of {lab} is off: it has no graded status picks yet (20 needed to turn on)"
    if n<20: return f"the {t} tier of {lab} is off: its status record is {rec(r)} on {n} picks, under the 20 pick minimum"
    return f"the {t} tier of {lab} is off: its status record is {rec(r)}, red"
def ld(f): d=json.load(open(f)); return d, d.get('data',d)
def sv(f,d): json.dump(d,open(f,'w'),indent=1)
P={}
for f in sorted(glob.glob('final/sports_nba_picks__*.json')):
    d,x=ld(f); rk=x['rule']; t=x['tier']; tr=(R[rk].get('tiers') or {}).get(t) or {}
    x['rule_label']=R[rk].get('label') or x.get('rule_label')
    x['conflict']=why_off(rk,t)[0].upper()+why_off(rk,t)[1:]+', so this fit is logged as a would-be pick.'
    if isinstance(x.get('tier_record'),dict): x['tier_record']['real']=rec(tr.get('real')); x['tier_record']['last_3_weeks']=rec(tr.get('real_month'))
    s=x['summary']
    if rk in ('MODEL_ONLY_TOTAL','NBA_TOT_MOVE'):
        s['for']=s['for'].replace("; blended with the opener and calibrated on this season's games it gives",", which gives")
    did=f.split('__')[1][:-5]
    if did.endswith('MIL-PHI_total_UNDER_DROP_ANY'):
        s['for']="Action Network's sharp report shows sharp money on the Under, and the total fell from 229.5 at the Action Network open to 228.5 now (The Odds API 229 to 228.5). Our model total is 222.8 against the 229 posted: Bucks 106, 76ers 117. Projected pace is 98.5 possessions (league about 100.3), and Milwaukee scores only 107.9 per 100 possessions this season, the worst offense on the slate. Philadelphia is without Jaylen Brown (22.6 points a game) and Tyrese Maxey (26.5) is day-to-day."
        s['against']="55% of the tickets and 66% of the money are on the Over. Milwaukee allows 119.8 per 100 possessions, and both teams' last five games averaged well above this number: Milwaukee [235, 206, 219, 267, 238], Philadelphia [224, 235, 255, 258, 237]."
    if did.endswith('MIL-PHI_total_NBA_TOT_MOVE'):
        s['for']+=" The total moved down since the open (The Odds API 229 to 228.5, Action Network 229.5 to 228.5), toward the model side."
    if did.endswith('MIL-PHI_side_SPREAD_MOVE_05'):
        s['for']=s['for'].replace("The bigger bets are on Milwaukee Bucks: 42% of spread bets, 59% of the money on the other side.","The bigger bets are on Milwaukee: it has 42% of the spread tickets but 59% of the spread money.")
        s['for']=s['for'].replace("The line moved toward this side against the ticket count at both opening sources.","The spread moved toward Milwaukee against the ticket count at both opening sources: +12.5 to +11.5 at Action Network and +11.5 to +11 at The Odds API.")
        s['against']="Philadelphia is 13-3 with a +2.6 net rating this season and has won four straight, while Milwaukee is 1-15 with a -11.9 net rating and has lost 12 in a row. Our model has the 76ers by 10.9, short of the 11.5 but close, and the price at -625 makes Philadelphia the clear stronger side."
    if did.endswith('NOP-SAS_total_MODEL_ONLY_TOTAL'):
        s['for']="Our model total is 230.8 against the 228.5 opener, which gives the Over 55% at -110 against 52% needed: Pelicans 107, Spurs 124. New Orleans allows 119.5 per 100 possessions, one of the league's weakest defenses, and San Antonio scores 116.9. The total has already climbed from 225.5 at the Action Network open to 228.5. New Orleans' last five games averaged 233 points."
        s['against']="New Orleans plays the second night of a road back-to-back after a 126-120 loss at Oklahoma City. San Antonio allows only 107.4 per 100 possessions, and its last five games averaged 219. 73% of the tickets are on the Over, and Dejounte Murray and Dylan Harper are both out."
    s['for']=s['for'].replace(' Orleans is without',' New Orleans is without').replace('. Orleans is without','. New Orleans is without')
    P.setdefault(did.split('_')[1],[]).append((did,x))
    sv(f,d)
SLOT={'Moneyline':'side','Spread':'side','Total':'total'}
for f in sorted(glob.glob('final/sports_nba_games__*.json')):
    d,g=ld(f); k=f.split('__')[1][:-5].split('_')[1]
    for slot in ('side','total'):
        v=g['picks'].get(slot) or {}
        if v.get('pick') and not v.get('shadow'): continue
        L=[(did,x) for did,x in P.get(k,[]) if SLOT.get(x['market'])==slot]
        if L:
            parts=[f"{x['pick']} ({x['price']:+d}) fits {x['rule_label']}, {x['tier']} tier" for did,x in L]
            v['none']="No card pick. "+'; '.join(parts)+". Every one of those tiers is off (under the 20 pick minimum or red), so each fit is logged as a would-be pick."
            v['shadow_doc_ids']=[did for did,x in L]
        else:
            v['none']=("No side rule fits: the spread did not move at both opening sources against the tickets, the favorite and underdog moneyline rules need a price inside -200 to +200 with the signals on that team, and the model edge was under the 1% the model rules need."
                       if slot=='side' else "No total rule fits: the total did not fall at both opening sources and the model total sits too close to the posted number for a model rule.")
            v.pop('shadow_doc_ids',None)
        g['picks'][slot]=v
    sv(f,d)
print('ok')
