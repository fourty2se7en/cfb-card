import json,glob
O='/home/claude/season/nhl/dec18/out/'
ld=lambda p: json.load(open(p))
def sv(p,d): json.dump(d,open(p,'w'),indent=1)
m=ld('w/m_nhl.json'); m=m.get('data',m); MR={r['key']:r for r in m['rules']}
fmt=lambda r: f"{r['w']}-{r['l']}"+(f"-{r['p']}" if r.get('p') else '')+f" {r['u']:+.2f}u" if r else None
for f in glob.glob(O+'sports__nhl__picks__*.json'):
    x=ld(f); ch=False
    for r in (x.get('reasons') or [])+(x.get('against') or []):
        if r.get('source')=='TOT1': r['source']='FG Division Over, One'; ch=True
    if not x.get('shadow') and isinstance(x.get('note'),str) and 'Would-be' in x['note']:
        x['note']=f"Card pick: the {x['tier']} tier of {x.get('rule_label') or MR[x['rule']]['label']} is on."; ch=True
    if not x.get('shadow') and x.get('rule') in MR:
        t=MR[x['rule']].get('tiers',{}).get(x['tier'],{})
        rr=dict(rule=MR[x['rule']]['label'], tier=x['tier'], status_record=fmt(t.get('real')), last_3_weeks=fmt(t.get('real_month')), every_fit=fmt(t.get('fits')), status='on')
        old=x.get('rule_record') or {}
        if old.get('card'): rr['card']=old['card']
        x['rule_record']=rr; ch=True
    if f.endswith('ANA-MIN_total_TOT1_DIV.json'):
        x['also_card_pick']='Same bet as the FG Contrarian Total 2 Solid card pick (one bet, one card pick); counts in the FG Division Over, One Lean tier record.'; ch=True
    if ch: sv(f,x)
for f in glob.glob(O+'sports__nhl__games__*.json'):
    g=ld(f); gp=(g.get('picks') or {}).get('game_props')
    if isinstance(gp,dict) and gp.get('rule_label')=='P1O 1st period over': gp['rule_label']='1P Over 1.5'; sv(f,g)
    if isinstance(gp,list):
        for v in gp:
            if v.get('rule_label')=='P1O 1st period over': v['rule_label']='1P Over 1.5'
        sv(f,g)
g=ld(O+'sports__nhl__games__2026-12-18_ANA-MIN.json'); t=g['picks']['total']; t.setdefault('also_rules',[]); 
if 'TOT1_DIV' not in t['also_rules'] and t.get('rule')!='TOT1_DIV': t['also_rules'].append('TOT1_DIV')
print(t.get('rule'),t.get('also_rules')); sv(O+'sports__nhl__games__2026-12-18_ANA-MIN.json',g)
