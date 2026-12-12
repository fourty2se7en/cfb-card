import json,glob,re
F='/home/claude/season/nba/dec12/run/final/'
def fix(s,pick,model):
    if not s or not s.get('for'): return False
    m=re.search(r"\s*Our model total is ([\d.]+) against the ([\d.]+) opener, which gives the (Under|Over) (\d+)% at ([+-]\d+), against (\d+)% needed\.",s['for'])
    if not m: return False
    proj,line,side,pct,price,need=m.groups()
    wrong=(side=='Under' and float(proj)>float(line)) or (side=='Over' and float(proj)<float(line))
    rest=(s['for'][:m.start()]+s['for'][m.end():]).strip()
    if wrong:
        new=f"The card's calibrated total model (the model blended with the opener and calibrated on this season's games) gives the {side} {pct}% at {price}, against {need}% needed."
        s['against']=(s.get('against') or '').rstrip()+f" Our raw projected total, {proj}, sits {abs(float(proj)-float(line)):.1f} points {'above' if side=='Under' else 'below'} the {line} opener; only the calibration puts the edge on the {side}."
    else:
        new=m.group(0).strip()
    s['for']=new+' '+rest
    return True
n=0
for f in glob.glob(F+'sports_nba_picks__*NBA_TOT_CAL*.json'):
    d=json.load(open(f)); x=d.get('data',d)
    if fix(x.get('summary'),x.get('pick'),x.get('model')): n+=1; json.dump(d,open(f,'w'),indent=1)
for f in glob.glob(F+'sports_nba_games__*.json'):
    d=json.load(open(f)); g=d.get('data',d)
    for k,v in g.get('picks',{}).items():
        if isinstance(v,dict) and 'NBA_TOT_CAL' in str(v.get('doc_id','')) and fix(v.get('summary'),v.get('pick'),None): n+=1
    json.dump(d,open(f,'w'),indent=1)
print('patched',n)
