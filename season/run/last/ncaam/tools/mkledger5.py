import json,glob,os,shutil
B='/home/claude/season/ncaam/dec11'; L=B+'/ledger'; V=B+'/vhub'; VER=[]
shutil.rmtree(L,ignore_errors=True)
HUB=set()
for f in glob.glob(B+'/hw/*.json'):
    for o in json.load(open(f)): HUB.add(o['path'])
def put(col,i,d,ver):
    p=f"{L}/{col.replace('/','__')}"; os.makedirs(p,exist_ok=True)
    json.dump(d,open(f'{p}/{i}.json','w'),ensure_ascii=False); VER.append(dict(collection=col,doc_id=i,version=ver))
c={}
for f in sorted(glob.glob(V+'/sports/ncaam/picks/2026-12-11_*.json')):
    d=json.load(open(f)); i=os.path.basename(f)[:-5]
    if '_prop_' in i: continue
    if f'sports/ncaam/picks/{i}' in HUB: d['hub_short']=True; d.pop('pending_hub',None); put('sports/ncaam/picks',i,d,1); c['card']=c.get('card',0)+1
    else: d['pending_hub']=True; put('sports/ncaam/picks',i,d,None); c['wb']=c.get('wb',0)+1
for f in sorted(glob.glob(V+'/sports/ncaam/games/2026-12-11_*.json')):
    i=os.path.basename(f)[:-5]; d=json.load(open(f)); d['hub_short']=True; put('sports/ncaam/games',i,d,1); c['games']=c.get('games',0)+1
for f in sorted(glob.glob(V+'/sports/ncaam/experts/2026-12-11_*.json')):
    d=json.load(open(f)); d['pending_hub']=True; put('sports/ncaam/experts',os.path.basename(f)[:-5],d,None); c['experts']=c.get('experts',0)+1
# Dec 7 expert grades, matched to the hub doc by game, name and market
G={(x['data']['game'],x['data']['name'],x['data']['market']):x['data'] for x in json.load(open(B+'/w/out/hubw/experts.json'))}
for f in sorted(glob.glob('/tmp/hub/sports/ncaam/experts/2026-12-10_*.json')):
    d=json.load(open(f)); g=G.get((d.get('game'),d.get('name'),d.get('market')))
    if not g or d.get('result') not in (None,'pending'): continue
    d.update(result=g['result'],final=g['final'],units=g['units']); d['pending_hub']=True
    put('sports/ncaam/experts',os.path.basename(f)[:-5],d,None); c['exp_graded']=c.get('exp_graded',0)+1
for o in json.load(open(B+'/w/out/hubw/games_yday.json')):
    f=f"/tmp/hub/sports/ncaam/games/{o['id']}.json"
    if not os.path.exists(f): continue
    d=json.load(open(f)); d.update(o['data']); d['pending_hub']=True
    put('sports/ncaam/games',o['id'],d,None); c['yday_final']=c.get('yday_final',0)+1
for x in json.load(open(B+'/bt/bt_new.json')):
    put('sports/ncaam/backtest',x['id'],x['data'],None); c['bt']=c.get('bt',0)+1
if os.path.exists(V+'/standings/ncaam.json'):
    d=json.load(open(V+'/standings/ncaam.json')); d['pending_hub']=True; put('standings','ncaam',d,None); c['standings']=1
if os.path.exists(B+'/runs_doc.json'):
    put('runs','2026-12-11_ncaam',json.load(open(B+'/runs_doc.json')),json.load(open(B+'/runs_ver.json')) if os.path.exists(B+'/runs_ver.json') else None); c['runs']=1
json.dump(VER,open(L+'/ledger_versions.json','w'),indent=0); print(c,len(VER))
