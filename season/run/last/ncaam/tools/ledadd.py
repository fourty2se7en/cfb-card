import json,sys,subprocess
# usage: ledadd.py batchfile tag   (all versions = 1 for new docs; optional VJSON path->version)
ops=json.load(open(sys.argv[1])); tag=sys.argv[2]; V=json.loads(sys.argv[3]) if len(sys.argv)>3 else {}
by={}
for o in ops:
    col,i=o['path'].rsplit('/',1); v=V.get(o['path'],1)
    by.setdefault((col,v),[]).append(dict(_id=i,**o['data']))
for (col,v),docs in by.items():
    f=f'/home/claude/season/ncaam/dec08/led/{tag}_{col.replace("/","_")}_v{v}.json'; json.dump(docs,open(f,'w'))
    r=subprocess.run(['python3','season/ledger.py','add',col,f,'--version',str(v)],cwd='/home/claude/cfb-card',capture_output=True,text=True); print(col,v,len(docs),r.stdout.strip()[-200:],r.stderr.strip()[-300:])
