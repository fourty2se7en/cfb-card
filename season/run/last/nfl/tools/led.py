# usage: led.py a b v1,v2,... -> ledger add each op with its returned version
import json,sys,os,subprocess,tempfile
ops=json.load(open('/home/claude/season/nfl/nov21/tools/ops.json'))
a,b=int(sys.argv[1]),int(sys.argv[2]); vs=sys.argv[3].split(',')
for op,v in zip(ops[a:b],vs):
    coll,_,i=op['path'].rpartition('/')
    d=tempfile.mkdtemp(); p=os.path.join(d,i+'.json'); json.dump(op['data'],open(p,'w'),ensure_ascii=False)
    args=['python3','season/ledger.py','add',coll,p,'--version',v]+(['--merge'] if op['op']=='merge' else [])
    r=subprocess.run(args,cwd='/home/claude/cfb-card',capture_output=True,text=True); print(i,v,r.returncode,r.stdout.strip()[-120:],r.stderr.strip()[-300:])
