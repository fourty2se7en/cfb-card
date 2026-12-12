import json,glob,os,re
T='/home/claude/season/ncaam/dec11/tools'; W='/home/claude/season/ncaam/dec11/w'
S=json.load(open(T+'/splits.json'))
ET={}
for l in open(W+'/data/espn_today_m.txt').read().splitlines()[1:]:
    f=l.split('|'); ET[f"{f[2]}-{f[3]}"]=f; ET[re.sub(r'[^A-Za-z0-9]','',f[2])+'-'+re.sub(r'[^A-Za-z0-9]','',f[3])]=f
def tmin(t):
    m=re.match(r'(\d+)(?::(\d+))?([ap])',t); h=int(m[1])%12+(12 if m[3]=='p' else 0); return h*60+int(m[2] or 0)
PD={}
for f in glob.glob(T+'/pd/*.json'):
    x=json.load(open(f)); d=x['data']; s=d.get('summary') or {}
    s['for']=s.get('for','').replace(' The raw model margin is within a point of the line, so the edge is thin.','')
    if 'calibrated spread model' in s['for'] and 'within a point' not in s.get('against',''): s['against']=(s.get('against','')+' The raw model margin is within a point of the line, so the edge is thin.').strip()
    PD[x['id']]=d
ops=[]
for f in sorted(glob.glob(T+'/gd/*.json')):
    gid=os.path.basename(f)[:-5]; g=json.load(open(f)); k=gid.split('_')[1]
    for mk in ('side','total'):
        p=(g.get('picks') or {}).get(mk) or {}
        if p.get('doc_id') in PD: p['summary']=PD[p['doc_id']]['summary']
    for x in g.get('picks_extra') or []:
        if isinstance(x,dict) and x.get('doc_id') in PD: x['summary']=PD[x['doc_id']]['summary']
    v=S.get(k)
    if v:
        sp=[s for s in (g.get('splits') or []) if s.get('market')=='Spread']
        if sp and v['spread']['home_tickets'] is not None:
            sp[0]['away_or_over']=dict(tickets=v['spread']['away_tickets'],money=v['spread']['away_money'],tags=[]); sp[0]['home_or_under']=dict(tickets=v['spread']['home_tickets'],money=v['spread']['home_money'],tags=[])
        if v['ml']['home_tickets'] is not None and not any(s.get('market')=='Moneyline' for s in g['splits']):
            g['splits'].append(dict(market='Moneyline',source='Action Network',away_or_over=dict(tickets=100-v['ml']['home_tickets'],money=100-v['ml']['home_money'],tags=[]),home_or_under=dict(tickets=v['ml']['home_tickets'],money=v['ml']['home_money'],tags=[])))
        if v['total']['over_tickets'] is not None and not any(s.get('market')=='Total' for s in g['splits']):
            g['splits'].append(dict(market='Total',opener=f"{v['open']['total']:g}",source='Action Network',away_or_over=dict(tickets=v['total']['over_tickets'],money=v['total']['over_money'],tags=[]),home_or_under=dict(tickets=100-v['total']['over_tickets'],money=100-v['total']['over_money'],tags=[])))
    g['run']='2026-12-11'
    t=tmin(ET[k][1]) if k in ET else 9999
    ops.append((t,0,dict(op='set',path=f'sports/ncaam/games/{gid}',data=g)))
for i,d in PD.items():
    k=i.split('_')[1]; t=tmin(ET[k][1]) if k in ET else 9999
    d['run']='2026-12-11'
    ops.append((t,1 if not d.get('shadow') else 2,dict(op='set',path=f'sports/ncaam/picks/{i}',data={a:b for a,b in d.items() if a!='last5'})))
ops.sort(key=lambda o:(o[0],o[1],o[2]['path']))
ch=[];cur=[];b=0;lt=[]
for t,_,o in ops:
    l=len(json.dumps(o,separators=(',',':'),ensure_ascii=False))
    if cur and (len(cur)>=50 or b+l>28000): ch.append(cur);cur=[];b=0
    cur.append(o);b+=l
ch.append(cur)
os.makedirs(T+'/c',exist_ok=True)
for f in glob.glob(T+'/c/*'): os.remove(f)
for n,c in enumerate(ch): open(f'{T}/c/c_{n:02d}.json','w').write(json.dumps(c,separators=(',',':'),ensure_ascii=False))
print('ops',len(ops),'chunks',len(ch))
for n,c in enumerate(ch): print(n,len(c),c[0]['path'].split('/')[-1][:28],c[-1]['path'].split('/')[-1][:28],sum(len(json.dumps(o)) for o in c))
