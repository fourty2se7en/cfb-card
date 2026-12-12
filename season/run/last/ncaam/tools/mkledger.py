import json,glob,os
B='/home/claude/season/ncaam/dec08'; L=B+'/ledger'; T=B+'/tools'
V=[]
def put(col,i,d,ver):
    p=f"{L}/{col.replace('/','__')}"; os.makedirs(p,exist_ok=True)
    json.dump(d,open(f'{p}/{i}.json','w'),ensure_ascii=False); V.append(dict(collection=col,doc_id=i,version=ver))
HUB=set()
for f in ['fin/card_00.json','fin/card_01.json']:
    for o in json.load(open(T+'/'+f)): HUB.add(o['path'])
n=dict()
for nm in ('card','shadow','games'):
    for f in sorted(glob.glob(f'{T}/fin/{nm}_*.json')):
        for o in json.load(open(f)):
            col,i=o['path'].rsplit('/',1); d=dict(o['data'])
            if o['path'] in HUB: ver=1
            else: d['pending_hub']=True; ver=None
            put(col,i,d,ver); n[(nm,ver)]=n.get((nm,ver),0)+1
# yesterday finals merged into full docs
for x in json.load(open(B+'/w/out/hubw/games_yday.json')):
    f=f"/tmp/hub/sports/ncaam/games/{x['id']}.json"
    if not os.path.exists(f): print('missing',x['id']); continue
    d=json.load(open(f)); d.update(x['data']); d['pending_hub']=True; put('sports/ncaam/games',x['id'],d,None); n[('final',None)]=n.get(('final',None),0)+1
for x in json.load(open(B+'/bt/bt_new.json')):
    d=dict(x['data']); d['pending_hub']=True; put('sports/ncaam/backtest',x['id'],d,None); n[('bt',None)]=n.get(('bt',None),0)+1
for x in json.load(open(B+'/w/out/hubw/experts.json')):
    d=dict(x['data']); d['pending_hub']=True; put('sports/ncaam/experts',x['id'],d,None); n[('exp',None)]=n.get(('exp',None),0)+1
json.dump(V,open(L+'/ledger_versions.json','w'),indent=0)
print(n, len(V))
