import json,glob,os,re
exec(open('ops.py').read().split("ops.sort")[0])
KEEP_S=('date','game','away','home','time','market','pick','price','line','tier','tier_basis','rule','rule_key','rule_label','shadow','conflict','result','line_source','conference','run','game_id','side','contradiction','flags','tracking','model')
out=[]
for t,pr,o in ops:
    d=o['data']; i=o['path']
    if '/games/' in i:
        d=dict(d); d.pop('lineups',None); d.pop('units',None)
        tr=d.get('trends') or {}
        d['trends']={s:{k:v for k,v in (tr.get(s) or {}).items() if k not in ('games','history')} for s in tr}
        d['slim']='lineups, units and team game logs left for the lineup step'
    elif d.get('shadow'):
        d={k:v for k,v in d.items() if k in KEEP_S}
        if 'model' in d: d['model']={k:v for k,v in d['model'].items() if k in ('hit_pct','needed_pct','edge','projection')}
    o2=dict(op='set',path=i,data=d); out.append((t,pr,o2))
out.sort(key=lambda o:(o[0],o[1],o[2]['path']))
# group: per tip time slot: card picks + games first, shadows after all card/game
first=[o for o in out if o[1]!=2]; sh=[o for o in out if o[1]==2]
def chunk(lst,lim=30000):
    ch=[];cur=[];b=0
    for t,_,o in lst:
        l=len(json.dumps(o,separators=(',',':'),ensure_ascii=False))
        if cur and (len(cur)>=50 or b+l>lim): ch.append(cur);cur=[];b=0
        cur.append(o);b+=l
    if cur: ch.append(cur)
    return ch
CH=chunk(first)+chunk(sh)
for f in glob.glob('c/*'): os.remove(f)
for n,c in enumerate(CH): open(f'c/c_{n:02d}.json','w').write(json.dumps(c,separators=(',',':'),ensure_ascii=False))
for n,c in enumerate(CH): print(n,len(c),c[0]['path'].split('/')[-1][:24],c[-1]['path'].split('/')[-1][:24],len(json.dumps(c,separators=(',',':'),ensure_ascii=False)))
