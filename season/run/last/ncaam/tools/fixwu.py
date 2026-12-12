import json,glob,re
# move model sentences that favor the other side from Why to Against, open Why with the rule's betting reason
n=0
for f in sorted(glob.glob('w/*.json')):
    c=json.load(open(f)); ch=False
    for o in c:
        d=o['data']
        if '/picks/' not in o['path'] or d.get('market')!='Total' or not isinstance(d.get('model'),dict): continue
        pr=d['model'].get('projection'); ln=d.get('line'); pk=d.get('pick','')
        if not isinstance(pr,(int,float)) or ln is None: continue
        bad=(pk.startswith('Over') and pr<ln) or (pk.startswith('Under') and pr>ln)
        s=d.get('summary') or {}
        if not bad or not s.get('for','').startswith('Our model projects'): continue
        sents=re.split(r'(?<=\.) ',s['for']); first=sents[0]
        rest=[x for x in sents[1:] if not x.startswith('In the market') and 'games have averaged' not in x]
        mv=[x['detail'] for x in d.get('reasons',[]) if x['label'].startswith('Total moved with') or x['label'].startswith('Total dropped') ]
        lead=(f"The rule fired on the line move: the total {mv[0].replace('The Odds API median of books ','')}, the betting signal this rule is built on." if mv else "The rule fired on the line move toward this side.")
        s['for']=' '.join([lead]+rest)
        s['against']=first+' '+s.get('against','')
        d['summary']=s; ch=True; n+=1; print(o['path'].split('/')[-1])
    if ch: json.dump(c,open(f,'w'),separators=(',',':'),ensure_ascii=False)
print('fixed',n)
