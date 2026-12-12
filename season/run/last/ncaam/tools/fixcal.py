import json,glob,re,sys
n=0
def fix(d):
    global n
    if d.get('rule')!='NCAAM_SP_CAL' or d.get('market')!='Spread': return
    r=[x for x in d.get('reasons',[]) if x.get('label')=='Model vs spread']
    if not r: return
    m=re.match(r'model (\S+) ([+-]?[\d.]+|PK) vs \S+ ([+-]?[\d.]+|PK)',r[0]['detail'])
    if not m: return
    T=m[1]; a=0.0 if m[2]=='PK' else float(m[2]); b=0.0 if m[3]=='PK' else float(m[3]); P=d['pick'].split()[0]
    agree=(P==T and a<b) or (P!=T and a>b)
    if agree: return
    mo=d.get('model') or {}; s=d.get('summary') or {}
    rest=re.split(r'(?<=\.) ',s.get('for',''))
    rest=[x for x in rest if not x.startswith('Our model') and 'calibrated model gives' not in x and 'the model gives' not in x]
    ln=d['pick'].split(' ',1)[1]
    r[0]['detail']=f"calibrated model: {P} {mo.get('hit_pct')}% to cover {ln} (raw model {T} {m[2]}, gap {abs(a-b):.1f})"
    d['summary']={'for':(f"The calibrated spread model gives {P} {mo.get('hit_pct')}% to cover {ln}, {mo.get('edge')} points above the {mo.get('needed_pct')}% the price needs. "+' '.join(rest)).strip(),
                  'against':(f"Our raw model has {T} at {m[2]} against the {m[3]} line, so the raw number favors the other side. "+s.get('against','')).strip()}
    n+=1
for f in sorted(glob.glob(sys.argv[1])):
    c=json.load(open(f))
    for o in c:
        if '/picks/' in o['path']: fix(o['data'])
    json.dump(c,open(f,'w'),separators=(',',':'),ensure_ascii=False)
print('fixed',n)
