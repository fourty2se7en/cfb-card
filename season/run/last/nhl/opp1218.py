import json
O='/home/claude/season/nhl/dec18/out/'
ld=lambda p: json.load(open(p))
def sv(p,d): json.dump(d,open(p,'w'),indent=1)
def P(d): return O+f'sports__nhl__picks__{d}.json'
D='2026-12-18_'
# MTL-BUF: EXPERT_CONSENSUS Lean on Montreal ML vs PL1_SA Lean on Buffalo +1.5 (opposite teams). Same tier: EC Lean +8.32u beats PL1_SA Lean +0.86u.
ec=ld(P(D+'MTL-BUF_side_EXPERT_CONSENSUS')); pl=ld(P(D+'MTL-BUF_pl_PL1_SA'))
pl['shadow']=True
pl['conflict']={'reason':"Opposing picks in one game: the card keeps Montreal Canadiens moneyline (FG Expert Consensus Lean) over this pick (same Lean tier, and FG Expert Consensus Lean has more season units (+8.32u vs +0.86u)), so this is a would-be pick.",'with':D+'MTL-BUF_side_EXPERT_CONSENSUS','kept':ec['pick']}
sv(P(D+'MTL-BUF_pl_PL1_SA'),pl)
def slot(x,d): return dict(pick=x['pick'],price=x['price'],line=x.get('line'),tier=x['tier'],rule=x['rule'],rule_label='FG Expert Consensus',doc_id=d,summary=x.get('summary'),market=x['market'],line_source='Odds API median of books',as_of='2026-12-18')
g=ld(O+'sports__nhl__games__2026-12-18_MTL-BUF.json')
g['picks']['side']=slot(ec,D+'MTL-BUF_side_EXPERT_CONSENSUS')
g['picks']['puck_line']={'none':pl['conflict']['reason'].replace('this pick','Buffalo Sabres +1.5 -246 (FG Sharp Puck Line Only Lean)').replace(', so this is a would-be pick',', so the puck line is a would-be pick'),'analysis':pl['summary']['for'],'shadow_doc_id':D+'MTL-BUF_pl_PL1_SA'}
for c in g.get('changes',[]):
    if c['market']=='puck_line' and c['as_of']=='2026-12-18': c['to']='No pick'; c['reason']='Expert consensus on Montreal (CBS Sports staff, Covers) outranks the Buffalo +1.5 Sharp Puck Line Lean pick (opposing picks rule).'
g['changes']=[c for c in g['changes'] if not (c['market']=='puck_line' and c['to']=='No pick' and c['from']=='No pick')]
g['changes'].append(dict(as_of='2026-12-18',market='side',**{'from':'No pick','to':'Montreal Canadiens moneyline -120 (FG Expert Consensus Lean)'},line_from=None,line_to=None,reason='Named experts from CBS Sports and Covers agree on Montreal.',source='CBS Sports expert picks, Covers picks, read 12:38 PM'))
sv(O+'sports__nhl__games__2026-12-18_MTL-BUF.json',g)
g=ld(O+'sports__nhl__games__2026-12-18_NSH-NYR.json')
for s,d in (('side',D+'NSH-NYR_side_EXPERT_CONSENSUS'),('total',D+'NSH-NYR_total_EXPERT_CONSENSUS')):
    x=ld(P(d)); g['picks'][s]=slot(x,d)
    g['changes'].append(dict(as_of='2026-12-18',market=s,**{'from':'No pick','to':f"{x['pick']} {x['price']:+d} (FG Expert Consensus Lean)"},line_from=None,line_to=None,reason='Named experts from CBS Sports and Covers agree.',source='CBS Sports expert picks, Covers picks, read 12:38 PM'))
sv(O+'sports__nhl__games__2026-12-18_NSH-NYR.json',g)
print('ok')
