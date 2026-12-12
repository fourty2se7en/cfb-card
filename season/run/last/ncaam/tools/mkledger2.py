import json,glob,os
B='/home/claude/season/ncaam/dec08'; L=B+'/ledger'; V=B+'/vhub'; VER=[]
def put(col,i,d,ver):
    p=f"{L}/{col.replace('/','__')}"; os.makedirs(p,exist_ok=True)
    json.dump(d,open(f'{p}/{i}.json','w'),ensure_ascii=False); VER.append(dict(collection=col,doc_id=i,version=ver))
c={}
for f in glob.glob(V+'/sports/ncaam/picks/2026-12-02_*.json'):
    d=json.load(open(f)); i=os.path.basename(f)[:-5]
    if d.get('shadow'): d['pending_hub']=True; put('sports/ncaam/picks',i,d,None); c['wb']=c.get('wb',0)+1
    else: d['hub_short']=True; put('sports/ncaam/picks',i,d,1); c['card']=c.get('card',0)+1
for f in glob.glob(V+'/sports/ncaam/games/2026-12-02_*.json'):
    d=json.load(open(f)); d['hub_short']=True; put('sports/ncaam/games',os.path.basename(f)[:-5],d,1); c['games']=c.get('games',0)+1
for f in glob.glob(V+'/sports/ncaam/experts/2026-12-02_*.json'):
    d=json.load(open(f)); d['pending_hub']=True; put('sports/ncaam/experts',os.path.basename(f)[:-5],d,None); c['experts']=c.get('experts',0)+1
for o in json.load(open(B+'/w/out/hubw/games_yday.json')):
    f=f"/tmp/hub/sports/ncaam/games/{o['id']}.json"
    if not os.path.exists(f): continue
    d=json.load(open(f)); d=d.get('data',d) if 'data' in d and 'sport' not in d else d; d.update(o['data']); d['pending_hub']=True
    put('sports/ncaam/games',o['id'],d,None); c['yday_final']=c.get('yday_final',0)+1
for x in json.load(open(B+'/bt/bt_new.json')):
    put('sports/ncaam/backtest',x['id'],x['data'],None); c['bt']=c.get('bt',0)+1
d=json.load(open(V+'/standings/ncaam.json')); d['pending_hub']=True; put('standings','ncaam',d,None); c['standings']=1
put('runs','2026-12-02_ncaam',dict(json.load(open(B+'/runs_doc.json'))),1); c['runs']=1
json.dump(VER,open(L+'/ledger_versions.json','w'),indent=0); print(c,len(VER))
