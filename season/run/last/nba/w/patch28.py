import json,os
os.chdir('/home/claude/season/nba/nov28/run')
AG="Chicago is about a 55% favorite once our model is blended with Sportradar (57.1% Chicago), and Indiana plays the second night of a back-to-back with travel after a 111-87 home loss to Philadelphia on Friday. Indiana is 3-7 in its last 10 and still without Tyrese Haliburton; Chicago is 5-5 with two days of rest at home."
f='final/sports_nba_picks__2026-11-28_IND-CHI_side_MODEL_ONLY_SPREAD.json'; d=json.load(open(f)); x=d.get('data',d); x['summary']['against']=AG
for a in x['against']:
    if a['label']=='Card projection': a['detail']='Blended win chance 54.8% for Chicago (model plus Sportradar); model margin Indiana by 0.5.'
json.dump(d,open(f,'w'),indent=1)
f='final/sports_nba_games__2026-11-28_IND-CHI.json'; d=json.load(open(f)); g=d.get('data',d); s=g['picks']['side']
s['summary']=dict(x['summary']); s['rule_label']=x['rule_label']
json.dump(d,open(f,'w'),indent=1); print('patched')
