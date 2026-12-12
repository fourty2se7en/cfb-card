import json,glob,os
T='/home/claude/season/ncaam/dec08/tools'; V='/home/claude/season/ncaam/dec08/vhub/'
exec(open(T+'/post2.py').read().split('allo={}')[0])  # chunk()
T='/home/claude/season/ncaam/dec08/tools'; V='/home/claude/season/ncaam/dec08/vhub/'
for f in glob.glob(T+'/gshort_*.json'): os.remove(f)
G=[]
for nm in ('card','games','shadow'):
    for f in sorted(glob.glob(f'{T}/fin/{nm}_*.json')):
        for o in json.load(open(f)):
            json.dump(o['data'],open(V+o['path']+'.json','w'),indent=1)
            if nm=='games': G.append(o)
out=[]
for o in G:
    d=dict(o['data']); [d.pop(k,None) for k in ('lineups','units','lineups_source')]
    tr=d.get('trends') or {}; d['trends']={s:{k:v for k,v in (tr.get(s) or {}).items() if k not in ('games','history')} for s in tr}
    if d.get('news'): d['news']=d['news'][:2]
    d['slim']='Short form: lineups, unit ratings and team game logs are in the repo ledger copy and the snapshot'
    out.append(dict(op='set',path=o['path'],data=d))
for n,c in enumerate(chunk(out,26000)): open(f'{T}/gshort_{n:02d}.json','w').write(json.dumps(c,separators=(',',':'),ensure_ascii=False))
print(len(G),len(glob.glob(T+'/gshort_*.json')))
