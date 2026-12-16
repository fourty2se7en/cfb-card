import json,sys,os,pathlib
# usage: led.py <ops json> <results json>  -> saves docs under ledger/<collection>/<id>.json and appends versions
L=pathlib.Path('/home/claude/season/nba/nov27/ledger'); L.mkdir(exist_ok=True)
VF=L/'ledger_versions.json'; V=json.load(open(VF)) if VF.exists() else []
ops=json.load(open(sys.argv[1])); res=json.load(open(sys.argv[2])) if len(sys.argv)>2 and sys.argv[2]!='-' else [None]*len(ops)
for o,r in zip(ops,res):
    coll,_,did=o['path'].rpartition('/'); d=L/coll.replace('/','__'); d.mkdir(exist_ok=True)
    data=dict(o['data'])
    fp=d/f'{did}.json'
    if o['op'] in ('update','merge') and fp.exists():
        old=json.load(open(fp)); old.update(data); data=old
    json.dump(data,open(fp,'w'),indent=1)
    V=[v for v in V if not (v['collection']==coll and v['doc_id']==did)]
    V.append(dict(collection=coll,doc_id=did,version=(r or {}).get('version') if r else None, op=o['op'], merge=o['op'] in ('update','merge')))
json.dump(V,open(VF,'w'),indent=1); print(len(V))
