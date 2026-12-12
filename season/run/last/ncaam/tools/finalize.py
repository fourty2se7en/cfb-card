import json,glob,os
B='/home/claude/season/ncaam/dec11'; V=B+'/vhub/sports/ncaam'
R=[]
def fix(d):
    s=json.dumps(d,ensure_ascii=False)
    for a,b in R: s=s.replace(a,b)
    return json.loads(s)
PS={}
for f in glob.glob(V+'/picks/2026-12-11_*.json'):
    d=fix(json.load(open(f))); json.dump(d,open(f,'w'),ensure_ascii=False); PS[os.path.basename(f)[:-5]]=d
n=0
for f in glob.glob(V+'/games/2026-12-11_*.json'):
    gid=os.path.basename(f)[:-5]; d=fix(json.load(open(f)))
    lf=f'{B}/lu/ncaam/{gid}.json'
    if os.path.exists(lf):
        x=json.load(open(lf)); d['lineups']=x['lineups']; d['lineups_source']=x.get('lineups_source')
        if x.get('units'): d['units']=x['units']
        d.pop('lineups_note',None); n+=1
    for mk,p in (d.get('picks') or {}).items():
        if isinstance(p,dict) and p.get('doc_id') in PS: p['summary']=PS[p['doc_id']].get('summary')
    for p in d.get('picks_extra') or []:
        if isinstance(p,dict) and p.get('doc_id') in PS: p['summary']=PS[p['doc_id']].get('summary')
    json.dump(d,open(f,'w'),ensure_ascii=False)
print('games with lineups',n,'picks',len(PS))
