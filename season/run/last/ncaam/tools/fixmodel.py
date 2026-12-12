import json,glob,re,sys
def fix(d):
    s=d.get('summary') or {}; f=s.get('for') or ''
    if not f.startswith('Our model projects'): return False
    m=d.get('model') or {}; mk=d.get('market'); bad=False
    if mk in ('Spread','Moneyline') and 'edge_note' in m and (m.get('edge') or 0)<0: bad=True
    if mk=='Total' and isinstance(m.get('projection'),(int,float)) and d.get('line') is not None:
        p=m['projection']; L=d['line']; bad=(d['pick'].startswith('Over') and p<L) or (d['pick'].startswith('Under') and p>L)
    if not bad: return False
    parts=re.split(r'(?<=\.) ',f); first=parts[0]; rest=parts[1:]
    # lead with the betting reasons (line move / sharp / money) first
    bet=[x for x in rest if re.search(r'opened .* now|sharp report|tickets|money',x)]
    oth=[x for x in rest if x not in bet]
    s['for']=' '.join(bet+oth).strip() or 'The rule fired on the line move and market signals listed above.'
    s['against']=(first+' '+(s.get('against') or '')).strip()
    s['against']=s['against'].replace('Against the current number our model is','Our model is').strip()
    d['summary']=s; return True
n=0
for f in sys.argv[1:]:
    c=json.load(open(f))
    for o in c:
        if '/picks/' in o['path'] and fix(o['data']): n+=1
    json.dump(c,open(f,'w'),separators=(',',':'),ensure_ascii=False)
print('moved',n)
