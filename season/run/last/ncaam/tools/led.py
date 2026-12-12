import json,sys,subprocess,glob
# usage: led.py VERSION_JSON path1 path2 ...  (versions as json dict path->version)  writes ledger adds grouped by collection
V=json.loads(sys.argv[1]); ALL={}
for f in sorted(glob.glob('/home/claude/season/ncaam/dec08/tools/w/*.json')):
    for o in json.load(open(f)): ALL[o['path']]=o['data']
by={}
for p,v in V.items():
    col,i=p.rsplit('/',1); by.setdefault((col,v),[]).append(dict(_id=i,**ALL[p]))
for (col,v),docs in by.items():
    f=f'/home/claude/season/ncaam/dec08/led/{col.replace("/","_")}_{len(glob.glob("/home/claude/season/ncaam/dec08/led/*"))}.json'; json.dump(docs,open(f,'w'))
    r=subprocess.run(['python3','season/ledger.py','add',col,f,'--version',str(v)],cwd='/home/claude/cfb-card',capture_output=True,text=True); print(r.stdout.strip()[-200:],r.stderr.strip()[-300:])
