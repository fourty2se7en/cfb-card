import json
E_='/home/claude/season/nhl/dec18/experts_out/picks/'
ld=lambda p: json.load(open(p))
def sv(p,d): json.dump(d,open(p,'w'),indent=1)
FIX={'MTL-BUF':('Montreal Canadiens moneyline',-120,'MTL'),'NSH-NYR':('Nashville Predators moneyline',-115,'NSH')}
SUM={'MTL-BUF':{'for':"Named experts from two sources take Montreal: the CBS Sports staff pick (Montreal -121) and Todd Cordell at Covers (Montreal -118), with no named expert on Buffalo, so the FG Expert Consensus rule takes the Canadiens moneyline (Lean tier 15-7 +8.32u). The public agrees, with 75% of tickets and 82% of the money on Montreal, and Action Network shows a PRO System on the Canadiens moneyline and Big Money on their puck line. Montreal is 10-4-2 on the road and Jakub Dobes is confirmed in goal.",
  'against':"Action Network shows Sharp Action on Buffalo's moneyline, and our model makes this a coin flip (Montreal 2.94, Buffalo 2.93 goals; blended 48.0% Buffalo). Jakub Dobes is at .872, and Buffalo has won three straight with Tage Thompson (20 goals) and Jack Quinn (17)."},
 'NSH-NYR':{'for':"Named experts from two sources take Nashville: the CBS Sports staff pick (Nashville -115) and Todd Cordell at Covers (Nashville -115), with none on the Rangers, so the FG Expert Consensus rule takes the Predators moneyline (Lean tier 15-7 +8.32u). Nashville holds 59% of the money on 48% of tickets and the price moved from -111 to -115. Juuse Saros (.907, confirmed) has the edge in goal over Joonas Korpisalo (.893), with Igor Shesterkin out for the season.",
  'against':"Our model makes this even (Nashville 3.01, New York 2.99 goals), the Rangers are 12-5-1 at home, and Nashville lost 8-2 at home to Seattle in its last game."},
 'NSH-NYR_total':{'for':"Named experts from two sources take the Under 6.5: the CBS Sports staff pick and Neil Parker at Covers, with none on the Over, so the FG Expert Consensus rule takes the Under (Lean tier 15-7 +8.32u). Action Network shows Sharp Action on the Under while 77% of tickets are on the Over, and our model projects 6.11 goals (Nashville 3.01, New York 2.99). Juuse Saros (.907) is the better goalie in this game.",
  'against':"Nashville's last five games averaged 8.2 goals (9, 11, 6, 5, 10), the Predators allow 3.09 goals a game, and Joonas Korpisalo is at .893."}}
for k,(pk,pr,sd) in FIX.items():
    p=E_+f'2026-12-18_{k}_side_EXPERT_CONSENSUS.json'; x=ld(p)
    x.update(market='Moneyline',pick=pk,price=pr,line=None,side=sd,fix_note=f"experts.py made this a puck line pick; the named experts took the moneyline (CBS staff pick and Covers), so it is logged on the moneyline (Odds API median 12:28 PM).",summary=SUM[k])
    for r in x.get('reasons',[]): r['market']='Moneyline'
    sv(p,x)
p=E_+'2026-12-18_NSH-NYR_total_EXPERT_CONSENSUS.json'; x=ld(p); x['summary']=SUM['NSH-NYR_total']; sv(p,x)
print('ok')
