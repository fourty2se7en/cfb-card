"""Nov 28: hand fixes to two SEA-SF card in waiting write ups, then copy preview summaries into the game docs."""
import json, glob, os
W='/home/claude/season/nfl/nov28'; os.chdir(W)
FIX={
 '2026-11-28_2026-11-29_SEA-SF_side_MODEL_ONLY_SPREAD':{
  'for':"The model only spread rule fires on San Francisco +1.5: our model projects Seattle 20.9, San Francisco 23.2, San Francisco by 2.3, and San Francisco covers in about 60% of 20,000 simulations. That number already takes 3.0 points off San Francisco for Mac Jones starting with Brock Purdy (ankle) ruled out. San Francisco is 9-1 (4-1 in the last five), scoring 31.6 and allowing 20.6 a game.",
  'against':"The line moved from San Francisco -3 on Nov 27 to Seattle -1.5 once Purdy was ruled out, and the sharp report shows sharp action, big money and top experts on Seattle, with 67% of tickets and 60% of the money on Seattle. Mac Jones has no 2026 starts, tackle Colton McKivitz is on IR, and Seattle allows 17.5 points a game."},
 '2026-11-28_2026-11-29_SEA-SF_total_MODEL_ONLY_TOTAL':{
  'for':"The model only total rule fires on the Over 42.5: our model projects Seattle 20.9, San Francisco 23.2, a 44.1 total, and the Over hits in 56% of 20,000 simulations. San Francisco scores 31.6 a game. The total fell from 46.5 at the open to 42.5 with Purdy out, and our number already prices Mac Jones at quarterback.",
  'against':"Sharp action, big money and PRO systems are on the Under in the Action Network sharp report while 80% of tickets are on the Over. Seattle allows 17.5 points a game and San Francisco starts a backup. Kickoff wind of 10 mph (Open-Meteo Nov 27 read) sits at the level where wind has favored unders."}}
for i,s in FIX.items():
    p=f'out/preview/{i}.json'; d=json.load(open(p)); d['summary']=s; json.dump(d,open(p,'w'),ensure_ascii=False)
n=0
for f in glob.glob('out/games/*.json'):
    g=json.load(open(f))
    for m in ('side','total'):
        x=g['picks'].get(m) or {}
        if x.get('doc_id') and os.path.exists(f"out/preview/{x['doc_id']}.json"):
            x['summary']=json.load(open(f"out/preview/{x['doc_id']}.json")).get('summary'); n+=1
    json.dump(g,open(f,'w'),ensure_ascii=False)
print('game summaries', n)
