import json,glob,os
V='/home/claude/season/ncaam/dec11/vhub/sports/ncaam'
KEEP=('date','game','time','market','pick','price','line','tier','rule','rule_label','result','game_id')
def tm(t):
    import re; m=re.match(r'(\d+):(\d+) ([AP])M',t or '11:59 PM'); return (int(m[1])%12+(12 if m[3]=='P' else 0))*60+int(m[2])
P=[];G=[]
for f in glob.glob(V+'/picks/2026-12-11_*.json'):
    d=json.load(open(f))
    if d.get('shadow') or '_prop_' in f: continue
    s={k:d[k] for k in KEEP if k in d}; s['short']=True
    if d.get('shadow'): s['shadow']=True; s['conflict']=d.get('conflict') if isinstance(d.get('conflict'),str) else (d.get('conflict') or {}).get('why')
    P.append(((1 if d.get('shadow') else 0,tm(d.get('time'))),dict(op='set',path='sports/ncaam/picks/'+os.path.basename(f)[:-5],data=s)))
for f in glob.glob(V+'/games/2026-12-11_*.json'):
    d=json.load(open(f)); L=d.get('lines') or {}
    pk={}
    for mk,p in (d.get('picks') or {}).items():
        if isinstance(p,dict): pk[mk]={k:p[k] for k in ('pick','price','tier','rule_label','doc_id','none') if k in p}
    s=dict(date=d['date'],time=d.get('time'),status=d.get('status'),sport='ncaam',away={k:d['away'].get(k) for k in ('code','name','record')},home={k:d['home'].get(k) for k in ('code','name','record')},
           lines={k:L.get(k) for k in ('book','spread','moneyline','total')},picks=pk,short=True)
    G.append(((0,tm(d.get('time'))),dict(op='set',path='sports/ncaam/games/'+os.path.basename(f)[:-5],data=s)))
P.sort(key=lambda x:(x[0],x[1]['path'])); G.sort(key=lambda x:(x[0],x[1]['path']))
ops=[o for _,o in P]+[o for _,o in G]
os.makedirs('/home/claude/season/ncaam/dec11/hw',exist_ok=True)
for f in glob.glob('/home/claude/season/ncaam/dec11/hw/*'): os.remove(f)
ch=[];cur=[];b=0
for o in ops:
    l=len(json.dumps(o,separators=(',',':'),ensure_ascii=False))
    if cur and (len(cur)>=50 or b+l>14000): ch.append(cur);cur=[];b=0
    cur.append(o);b+=l
ch.append(cur)
for n,c in enumerate(ch): open(f'/home/claude/season/ncaam/dec11/hw/h_{n:02d}.json','w').write(json.dumps(c,separators=(',',':'),ensure_ascii=False)); print(n,len(c),len(json.dumps(c,separators=(',',':'))))
