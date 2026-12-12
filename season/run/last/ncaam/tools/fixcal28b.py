import json,glob,os,re
def fx(d,model,pick):
    s=d.get('summary') or {}
    if 'calibrated' in s.get('for',''): return False
    team=pick.split(' ')[0]
    s['for']=(f"The calibrated spread model gives {team} {model.get('hit_pct')}% to cover, above the {model.get('needed_pct')}% the price needs; it is fitted on this season's graded games, where big raw model leans have often gone the other way. "+s.get('for','')).strip()
    d['summary']=s; return True
n=0
for f in glob.glob('fin/*.json'):
    L=json.load(open(f)); ch=False
    for o in L:
        d=o['data']
        if '/picks/' in o['path']:
            if d.get('rule')=='NCAAM_SP_CAL' and fx(d,d.get('model') or {},d['pick']): ch=True;n+=1
        else:
            for p in list((d.get('picks') or {}).values())+list(d.get('picks_extra') or []):
                if isinstance(p,dict) and 'NCAAM_SP_CAL' in str(p.get('doc_id','')) and isinstance(p.get('summary'),dict):
                    pd=f"/home/claude/season/ncaam/dec08/vhub/sports/ncaam/picks/{p['doc_id']}.json"
                    if os.path.exists(pd):
                        x=json.load(open(pd))
                        if fx(p,x.get('model',{}),x['pick']): ch=True;n+=1
    if ch: json.dump(L,open(f,'w'),separators=(',',':'),ensure_ascii=False)
print(n)
