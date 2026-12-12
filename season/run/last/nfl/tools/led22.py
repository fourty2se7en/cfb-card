import json,sys,os,subprocess,tempfile
ops=json.load(open(sys.argv[1])); vs=sys.argv[2].split(',')
if len(vs)==1: vs=vs*len(ops)
for op,v in zip(ops,vs):
    coll,_,i=op['path'].rpartition('/')
    d=tempfile.mkdtemp(); p=os.path.join(d,i+'.json'); json.dump(op['data'],open(p,'w'),ensure_ascii=False)
    args=['python3','season/ledger.py','add',coll,p,'--version',v]+(['--merge'] if op['op']=='merge' else [])
    r=subprocess.run(args,cwd='/home/claude/cfb-card',capture_output=True,text=True)
    if r.returncode: print('ERR',i,r.stderr[-300:])
print('ledger added',len(ops))
