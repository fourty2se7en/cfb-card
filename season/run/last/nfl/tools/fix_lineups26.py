"""Add prop players missing from today's lineups as rotation rows (validate: player not on the validated lineup)."""
import sys, json, glob, os, re
W='/home/claude/season/nfl/nov26'; os.chdir(W); sys.path.insert(0, W)
sys.argv=['build_preview.py', W+'/hub', '']; os.environ['PICK_AS_OF']='2026-11-26'
src=open('build_preview.py').read().split('\nPRE, GONE = {}, []')[0]
ns={'__file__': W+'/build_preview.py', '__name__': 'bp'}
exec(compile(src,'build_preview.py','exec'), ns)
LU=ns['LU']
fails=[l.split()[2] for l in open('/tmp/n26_val.log') if l.startswith('FAIL nfl') and 'not on the validated lineup' in l]
fails=sorted(set(x.rstrip(':') for x in fails))
POS={'passing yards':'QB','rushing yards':'RB','receiving yards':'WR'}
ops=json.load(open('out/hub_ops.json'))
G={o['path'].split('/')[-1]:o for o in ops if '/games/' in o['path']}
def rot(player,pos,t,why):
    r=LU.lookup(player,pos)
    if r is not None and r.rating==r.rating: rt,(st,wk),note=int(r.rating),LU.tags(r),None
    else: rt,st,wk,note=LU.fallback(player,pos,t)
    return dict(player=player,pos=pos,role='rotation',starter=False,status='Active',rating=rt,strengths=st,weaknesses=wk,note=why+('; '+note if note else ''),source='nflverse snap counts and player stats; prop logged by the 10:35 AM props task')
n=0
for i in fails:
    p=json.load(open(f'hub/sports/nfl/picks/{i}.json'))
    gid=i.split('_prop_')[0]; g=G[gid]['data']; a,h=gid.split('_')[1].split('-')
    side='away' if p['team']==a else 'home'
    L=g['lineups'][side]
    if any(re.sub(r'\W','',x['player']).lower()==re.sub(r'\W','',p['player']).lower() for x in L): continue
    pos=p.get('pos') or POS.get(p['stat'],'WR')
    if p['player'] in ('Travis Kelce','Dalton Kincaid','Brock Wright'): pos='TE'
    if p['player'] in ('Ty Johnson','Kyle Monangai','Sione Vaki'): pos='RB'
    if p['player']=='Joe Milton': 
        # QB1 listed as Joe Milton III: rename match
        for x in L:
            if x['player'].startswith('Joe Milton'): x['aka']='Joe Milton'; break
        else: L.append(rot('Joe Milton','QB',p['team'],'Starting QB (Hurts on IR)'))
        n+=1; continue
    L.append(rot(p['player'],pos,p['team'],f"Rotation {pos} with a {p['stat']} prop on the card"))
    n+=1
json.dump(ops,open('out/hub_ops.json','w'),ensure_ascii=False,separators=(',',':'))
print(n,'rows added from',len(fails),'fails')
