import json,glob,re
F='/home/claude/season/nba/dec05/run/final/'
n=0
def fix(s,pick):
    if not s or not s.get('against'): return False
    side='Under' if str(pick).startswith('Under') else ('Over' if str(pick).startswith('Over') else None)
    if not side: return False
    word='below' if side=='Under' else 'above'
    m=re.search(r'\s*Our total of [\d.]+ is '+word+r' the [\d.]+ posted\.',s['against'])
    if not m: return False
    sent=m.group(0).strip(); s['against']=(s['against'][:m.start()]+s['against'][m.end():]).strip() or 'Nothing notable.'
    s['for']=s['for'].rstrip()+' '+sent; return True
for f in glob.glob(F+'sports_nba_picks__*.json'):
    d=json.load(open(f)); x=d.get('data',d)
    if fix(x.get('summary'),x.get('pick')): n+=1; json.dump(d,open(f,'w'),indent=1)
for f in glob.glob(F+'sports_nba_games__*.json'):
    d=json.load(open(f)); g=d.get('data',d)
    for k,v in g['picks'].items():
        if fix(v.get('summary'),v.get('pick')): n+=1
    json.dump(d,open(f,'w'),indent=1)
print('fixed',n)
