import json,sys,os,subprocess
ops=json.load(open(sys.argv[1])); ver=sys.argv[2]
by={}
for o in ops:
    c,d=o['path'].rsplit('/',1); by.setdefault(c,[]).append((d,o['data']))
for c,L in by.items():
    dd=f'/tmp/ledadd/{c.replace("/","_")}'; os.makedirs(dd,exist_ok=True)
    for f in os.listdir(dd): os.remove(os.path.join(dd,f))
    fs=[]
    for d,x in L:
        p=f'{dd}/{d}.json'; json.dump(x,open(p,'w')); fs.append(p)
    print(subprocess.run(['python3','season/ledger.py','add',c,*fs,'--version',ver],cwd='/home/claude/cfb-card',capture_output=True,text=True).stdout.strip())
