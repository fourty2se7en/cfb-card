import json,glob,os
T='/home/claude/season/ncaam/dec08/tools/fin'; V='/home/claude/season/ncaam/dec08/vhub/'
R=[('DraftKings open, The Odds API median of books','ESPN DraftKings open and now (one book, credit pause)'),('The Odds API median of books','ESPN DraftKings (one book)'),('Odds API median of books','ESPN DraftKings (one book)'),('Odds API median','ESPN DraftKings (one book)'),('at both books','at DraftKings (one book)'),('both books','DraftKings (one book)'),('Odds API now','DraftKings now')]
def chunk(lst,lim=24000):
    ch=[];cur=[];b=0
    for o in lst:
        l=len(json.dumps(o,separators=(',',':'),ensure_ascii=False))
        if cur and (len(cur)>=50 or b+l>lim): ch.append(cur);cur=[];b=0
        cur.append(o);b+=l
    if cur: ch.append(cur)
    return ch
allo={}
for nm in ('card','games','shadow'):
    L=[]
    for f in sorted(glob.glob(f'{T}/{nm}_*.json')):
        s=open(f).read()
        for a,b in R: s=s.replace(a,b)
        L+=json.loads(s); os.remove(f)
    if nm=='games':
        for o in L:
            gid=o['path'].split('/')[-1]; lf=f'/home/claude/season/ncaam/dec08/lu/ncaam/{gid}.json'
            if os.path.exists(lf):
                x=json.load(open(lf)); o['data']['lineups']=x['lineups']; o['data']['lineups_source']=x.get('lineups_source'); o['data'].pop('lineups_note',None)
    for n,c in enumerate(chunk(L)): open(f'{T}/{nm}_{n:02d}.json','w').write(json.dumps(c,separators=(',',':'),ensure_ascii=False))
    for o in L: json.dump(o['data'],open(V+o['path']+'.json','w'),indent=1)
    allo[nm]=L; print(nm,len(L))
# short games
out=[]
for o in allo['games']:
    d=dict(o['data']); [d.pop(k,None) for k in ('lineups','units','lineups_source')]
    tr=d.get('trends') or {}; d['trends']={s:{k:v for k,v in (tr.get(s) or {}).items() if k not in ('games','history')} for s in tr}
    if d.get('news'): d['news']=d['news'][:2]
    d['slim']='Short form: lineups, unit ratings and team game logs are in the repo ledger copy and the snapshot'
    out.append(dict(op='set',path=o['path'],data=d))
for n,c in enumerate(chunk(out,26000)): open(f'{T}/gshort_{n:02d}.json','w').write(json.dumps(c,separators=(',',':'),ensure_ascii=False))
for o in allo['card']: print(' ',o['path'].split('/')[-1],o['data']['pick'],o['data']['price'],o['data']['tier'])
