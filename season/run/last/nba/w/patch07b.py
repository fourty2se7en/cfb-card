import json,glob
F='/home/claude/season/nba/dec07/run/final/'
pid='2026-12-07_BKN-CHI_total'
p=F+f'sports_nba_picks__{pid}.json'; d=json.load(open(p)); x=d.get('data',d)
lead=("The total is falling: it opened 234.5 at Action Network's book and 230.5 at the Odds API median of books and now sits at 228.5, "
      "while 73% of the tickets are on the Over and only 48% of the money, with Sharp Action and Big Money on the Under and no injury news behind the drop. ")
s=x['summary']
if not s['for'].startswith('The total is falling'): s['for']=lead+s['for']
x['tier_record']['on']=True
json.dump(d,open(p,'w'),indent=1)
g=F+'sports_nba_games__2026-12-07_BKN-CHI.json'; gd=json.load(open(g)); G=gd.get('data',gd)
if (G['picks'].get('total') or {}).get('doc_id')==pid: G['picks']['total']['summary']=s
json.dump(gd,open(g,'w'),indent=1)
# hub_picks.json for render
HP={'mode':'card','as_of':'Mon Dec 7, 12:20 PM Phoenix','games':{}}
for k in ['MIA-IND','CHA-TOR','BKN-CHI','GSW-NOP']:
    HP['games'][k]={'side':None,'total':None,'side_wb':0,'total_wb':0}
for f in glob.glob(F+'sports_nba_picks__2026-12-07_*.json'):
    y=json.load(open(f)); y=y.get('data',y); k=f.split('__')[1].split('_')[1]
    slot='total' if y['market']=='Total' else 'side'
    if y.get('shadow'): HP['games'][k][slot+'_wb']+=1
    else: HP['games'][k][slot]=dict(pick=y['pick'],price=y['price'],rule_label=y['rule_label'],tier=y['tier'],tier_record=(y.get('tier_record') or {}).get('real'),why=y['summary']['for'],against=y['summary']['against'])
json.dump(HP,open('/home/claude/season/nba/dec07/hub_picks.json','w'),indent=1)
print(json.dumps(HP)[:600])
