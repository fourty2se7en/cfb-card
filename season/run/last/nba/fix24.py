import json,glob,re,os
M=json.load(open('/home/claude/season/nba/nov24/w/meta_post24.json'));M=M.get('data',M);R={r['key']:r for r in M['rules']}
def rec(x): return None if not x else f"{x['w']}-{x['l']}"+(f"-{x['p']}" if x.get('p') else '')+f" {x['u']:+.2f}u"
def why_off(rk,t):
    tr=(R[rk].get('tiers') or {}).get(t) or {}; r=tr.get('real'); n=(r['w']+r['l']+r.get('p',0)) if r else 0
    lab=R[rk].get('label') or rk
    if not r: return f"the {t} tier of {lab} is off: it has no graded status picks yet (20 needed to turn on)"
    if n<20: return f"the {t} tier of {lab} is off: its status record is {rec(r)} on {n} picks, under the 20 pick minimum"
    return f"the {t} tier of {lab} is off: its status record is {rec(r)}, red"
def ld(f): d=json.load(open(f)); return d, d.get('data',d)
def sv(f,d): json.dump(d,open(f,'w'),indent=1)
# props are left to the 10:35 AM props task
for f in glob.glob('final/sports_nba_picks__*_prop_*.json'): os.remove(f)
INJ={}
for ln in open('/home/claude/season/nba/nov24/injuries_raw.txt').read().splitlines()[1:]:
    t,r=ln.split(': ',1)
    INJ[t]=[m.group(1) for it in r.split('; ') for m in [re.match(r'(.+?) Out \(',it)] if m]
P={}
for f in sorted(glob.glob('final/sports_nba_picks__*.json')):
    d,x=ld(f); rk=x['rule']; t=x['tier']; tr=(R[rk].get('tiers') or {}).get(t) or {}
    x['rule_label']=R[rk].get('label') or x.get('rule_label')
    w=why_off(rk,t); x['conflict']=w[0].upper()+w[1:]+', so this fit is logged as a would-be pick.'
    if x.get('opposes'): x['conflict']+=' '+x['opposes']+'.'
    if isinstance(x.get('tier_record'),dict): x['tier_record']['real']=rec(tr.get('real')); x['tier_record']['last_3_weeks']=rec(tr.get('real_month'))
    s=x.get('summary') or {}
    if rk in ('MODEL_ONLY_TOTAL','NBA_TOT_MOVE') and s.get('for'):
        s['for']=s['for'].replace("; blended with the opener and calibrated on this season's games it gives",", which gives")
    x['line_source']='ESPN DraftKings (credit pause, one book)'
    did=f.split('__')[1][:-5]
    P.setdefault(did.split('_')[1],[]).append((did,x))
    sv(f,d)
SLOT={'Moneyline':'side','Spread':'side','Total':'total'}
for f in sorted(glob.glob('final/sports_nba_games__2026-11-24_*.json')):
    d,g=ld(f); k=f.split('__')[1][:-5].split('_')[1]
    g['props']=[]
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
    L=g['lines']; L['book']='ESPN DraftKings (credit pause, one book)'; L['line_source']='ESPN DraftKings (credit pause, one book)'; L['read_at']='10:23 AM (latest), 7:13 AM (open)'
    L['openers']=L.get('openers','').replace('The Odds API open','DraftKings open')
    g['moves']=[m.replace(' at texas222','').replace('The Odds API','ESPN DraftKings') for m in g.get('moves',[])]
    g['source_read']='Read Nov 24: ESPN DraftKings (credit pause, one book) (open 7:13 AM, latest 10:23 AM), Action Network splits, sharp report and experts about 10:30 AM (main chat), ESPN injury report, standings and box scores (GitHub pull)'
    for a in g['model'].get('adjustments',[]): a['out']=INJ.get(a['team'],[])
    src=None
    for side in ('away','home'):
        for p in g.get('lineups',{}).get(side,[]):
            src=p.pop('source',src)
    g['lineups_source']=src
    sv(f,d)
print('ok', sum(len(v) for v in P.values()))
