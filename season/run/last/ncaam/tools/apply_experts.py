import json,glob,os,shutil
B='/home/claude/season/ncaam/dec11'; V=B+'/vhub/sports/ncaam'; E=B+'/experts_out'
pp=json.load(open(E+'/pick_patch.json')); gp=json.load(open(E+'/game_patch.json'))
n=0
for i,x in pp.items():
    f=f'{V}/picks/{i}.json'
    if not os.path.exists(f): continue
    d=json.load(open(f)); d['experts']=x['experts']
    for k,fld,sk in (('reasons_add','reasons','for'),('against_add','against','against')):
        if k in x:
            d.setdefault(fld,[]); d[fld]=[r for r in d[fld] if r.get('label')!='Experts']+[x[k]]
            s=d.get('summary') or {}
            if isinstance(s,dict):
                t=s.get(sk,'') or ''
                add='Experts: '+x[k]['detail']
                if 'Experts:' not in t: s[sk]=(t+' '+add).strip()
                d['summary']=s
    json.dump(d,open(f,'w'),ensure_ascii=False); n+=1
m=0
for gid,x in gp.items():
    f=f'{V}/games/{gid}.json'
    if not os.path.exists(f): continue
    d=json.load(open(f)); d.update(x); json.dump(d,open(f,'w'),ensure_ascii=False); m+=1
for f in glob.glob(E+'/picks/*.json'): shutil.copy(f,V+'/picks/')
for f in glob.glob(E+'/experts/*.json'): shutil.copy(f,V+'/experts/')
print('picks patched',n,'games patched',m,'consensus',len(glob.glob(E+'/picks/*.json')),'experts docs',len(glob.glob(E+'/experts/*.json')))
