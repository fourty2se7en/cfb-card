import json,os
os.chdir('/home/claude/season/nba/nov27/run')
AG={'NOP-LAC':"Action Network's sharp report shows sharp money on New Orleans against the spread, and 68% of spread tickets are on the Clippers. Los Angeles has lost 5 straight and is without Bradley Beal; the Southwest has been +2.7 per game against other divisions this season and the Pacific -2.9.",
    'PHI-IND':"Our model still has Philadelphia winning the game (by 2.0, about a 60% win chance), Joel Embiid is only questionable, and Indiana is without Tyrese Haliburton. Philadelphia is 7-3 in its last 10 with a +2.2 point differential; Indiana is 4-6 at -3.3."}
for key,ag in AG.items():
    f=f'final/sports_nba_picks__2026-11-27_{key}_side_MODEL_ONLY_SPREAD.json'; d=json.load(open(f)); x=d.get('data',d); x['summary']['against']=ag; json.dump(d,open(f,'w'),indent=1)
    f=f'final/sports_nba_games__2026-11-27_{key}.json'; d=json.load(open(f)); g=d.get('data',d)
    if g['picks']['side'].get('summary'): g['picks']['side']['summary']['against']=ag; g['picks']['side']['summary']['for']=x['summary']['for']
    json.dump(d,open(f,'w'),indent=1)
print('patched')
import glob
for key,team in (('NOP-LAC','New Orleans'),('PHI-IND',None)):
    f=f'final/sports_nba_picks__2026-11-27_{key}_side_MODEL_ONLY_SPREAD.json'; d=json.load(open(f)); x=d.get('data',d)
    for a in x['against']:
        if team and a['label']=='Action Network Sharp Action': a['detail']=f'Sharp money on {team} in the spread market (Action Network sharp report).'
    ex=[]
    for e in glob.glob(f'final/sports_nba_experts__2026-11-27_{key}_*.json'):
        y=json.load(open(e)); y=y.get('data',y)
        if y.get('market')=='Spread': ex.append({k:y.get(k) for k in ('name','platform','pick','market','side','line','price','units','record','url','list_url') if y.get(k) is not None})
    x['experts']=ex; json.dump(d,open(f,'w'),indent=1); print(key,len(ex),'experts')
