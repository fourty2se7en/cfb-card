import json,glob,os
for f in glob.glob('out/games/*.json'):
    g=json.load(open(f))
    for s,v in g['picks'].items():
        did=v.get('doc_id')
        if not did: continue
        for c in ('picks','preview'):
            p=f'out/{c}/{did}.json'
            if os.path.exists(p): v['summary']=json.load(open(p))['summary']
    json.dump(g,open(f,'w'),ensure_ascii=False,indent=1)
print('synced')
