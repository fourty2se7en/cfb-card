"""Nov 27 text fixes on every doc to be written: Dobbins was suspended (not IR); Rudolph backup starter detail on the DEN-PIT game doc."""
import json, glob
W='/home/claude/season/nfl/nov27'
FIX=[('Denver put running back J.K. Dobbins on IR on Nov 24','Denver lost running back J.K. Dobbins to a one game suspension on Nov 24 (reserve/suspended list, ESPN transactions)'),
     ('Denver put J.K. Dobbins on IR on Nov 24','Denver lost J.K. Dobbins to a one game suspension on Nov 24'),
     ('Pittsburgh put quarterback Aaron Rodgers on IR on Nov 25, a move our ratings already carry','Pittsburgh released quarterback Aaron Rodgers on Nov 25, a move our ratings already carry')]
RUD=("Mason Rudolph makes his first start of the season: Pittsburgh released Aaron Rodgers on Nov 25 after he started all ten games (227 yards on 44 attempts in the 19-16 loss to Philadelphia), "
     "and Rudolph, 1 of 4 for 2 yards in relief this season, could stay the starter for the rest of the year (ESPN injury feed, Nov 26). Pittsburgh is 6-4 with Rodgers; our model takes 3.0 points off Pittsburgh for the change, "
     "which is part of why the spread moved from +1.5 to +4.5 and the total from 41.5 to 37.5. It argues for a lower scoring Pittsburgh offense (Under, Denver side), while Denver's run game without J.K. Dobbins leans on Jonah Coleman.")
def fx(x):
    if isinstance(x,str):
        for a,b in FIX: x=x.replace(a,b)
        return x
    if isinstance(x,dict): return {k:fx(v) for k,v in x.items()}
    if isinstance(x,list): return [fx(v) for v in x]
    return x
ops=fx(json.load(open(W+'/out/hub_ops.json')))
for o in ops:
    if o['path'].endswith('games/2026-11-27_DEN-PIT'):
        g=o['data']
        for m in ('side','total'):
            x=g['picks'][m]
            if 'analysis' in x and 'first start of the season' not in x['analysis']: x['analysis']=RUD+' '+x['analysis']
        g['qbs']['home']['note']+=' First start of 2026 (1 of 4 for 2 yards in relief); Rodgers started the first ten games (6-4).'
        g['notes']=[n for n in g.get('notes') or [] if not n.startswith('Backup QB:')]+['Backup QB: '+RUD]
json.dump(ops,open(W+'/out/hub_ops.json','w'),ensure_ascii=False,separators=(',',':'))
for f in glob.glob(W+'/out/picks/*.json'):
    d=fx(json.load(open(f))); json.dump(d,open(f,'w'),ensure_ascii=False)
L=fx(json.load(open(W+'/out/ledger_only.json'))); json.dump(L,open(W+'/out/ledger_only.json','w'),ensure_ascii=False)
print('ok', sum('Dobbins on IR' in json.dumps(o) for o in ops), sum('Dobbins on IR' in json.dumps(x) for x in L))
# props: left to the 10:35 AM props task (run started before 10:09 AM); drop the Nov 26 preview prop lines from the game doc
ops=json.load(open(W+'/out/hub_ops.json'))
for o in ops:
    if o['path'].endswith('games/2026-11-27_DEN-PIT'):
        o['data']['props']=[]; o['data']['props_note']='Player props post with the 10:35 AM Phoenix props task (Odds API props read at 10:05 AM); this game day run started before 10:09 AM.'
        o['data'].pop('pending_hub',None)
json.dump(ops,open(W+'/out/hub_ops.json','w'),ensure_ascii=False,separators=(',',':'))
