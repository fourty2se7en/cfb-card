import json,glob,re,os
def fix(d):
    if d.get('rule')!='NCAAM_SP_CAL': return False
    s=d.get('summary') or {}; f=s.get('for','')
    m=re.match(r"Our model backs ([^:]+): model (\S+) ([+-][\d.]+) vs \S+ ([+-][\d.]+) \(gap ([\d.]+)\)\.\s*",f)
    if not m: return False
    team=d['pick'].split(' ')[0]; md=d.get('model') or {}
    fav=m[2]; mar=abs(float(m[3])); line=m[4]
    new=f"The calibrated spread model gives {team} {md.get('hit_pct')}% to cover, above the {md.get('needed_pct')}% the price needs; it is fitted on this season's graded games, where big raw model leans have often gone the other way. "+f[m.end():]
    ag=f"Our raw efficiency model projects {fav} by {mar:g}, against a {fav} {line} line, which leans the other way. "+s.get('against','')
    d['summary']={'for':new.strip(),'against':ag.strip()}
    for r in d.get('reasons',[]):
        if r.get('label')=='Model vs spread': r['detail']=f"calibrated cover chance {md.get('hit_pct')}% vs {md.get('needed_pct')}% needed (raw model {fav} {m[3]} vs {fav} {line})"
    return True
n=0
for f in glob.glob('fin/*.json'):
    L=json.load(open(f)); ch=False
    for o in L:
        d=o['data']
        if '/picks/' in o['path']:
            if fix(d): ch=True; n+=1
        else:
            for k,p in list((d.get('picks') or {}).items())+[(None,x) for x in d.get('picks_extra') or []]:
                if isinstance(p,dict) and p.get('rule')=='NCAAM_SP_CAL' or (isinstance(p,dict) and 'NCAAM_SP_CAL' in str(p.get('doc_id',''))):
                    s=(p.get('summary') or {}).get('for','')
                    if s.startswith('Our model backs'):
                        dd=dict(rule='NCAAM_SP_CAL',summary=p['summary'],pick=p.get('pick',''),model={'hit_pct':p.get('hit_pct'),'needed_pct':p.get('needed_pct')})
                        # take numbers from pick doc via vhub
                        pd=f"/home/claude/season/ncaam/dec08/vhub/sports/ncaam/picks/{p['doc_id']}.json"
                        if os.path.exists(pd):
                            x=json.load(open(pd)); dd['model']=x.get('model',{}); dd['pick']=x['pick']
                        if fix(dd): p['summary']=dd['summary']; ch=True; n+=1
    if ch: json.dump(L,open(f,'w'),separators=(',',':'),ensure_ascii=False)
print('fixed',n)
