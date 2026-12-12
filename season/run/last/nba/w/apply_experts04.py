import json,glob,os,shutil
F='run/final/'; E='experts_out2/'
gp=json.load(open(E+'game_patch.json')); pp=json.load(open(E+'pick_patch.json'))
def ld(p): d=json.load(open(p)); return d,d.get('data',d)
for gid,v in gp.items():
    p=F+f'sports_nba_games__{gid}.json'
    if not os.path.exists(p): print('no game',gid); continue
    d,g=ld(p); g['experts']=v['experts']; g['experts_consensus']=v.get('experts_consensus'); json.dump(d,open(p,'w'),indent=1)
n=0
for pid,v in pp.items():
    p=F+f'sports_nba_picks__{pid}.json'
    if not os.path.exists(p): print('no pick',pid); continue
    d,x=ld(p); x['experts']=v['experts']
    for k,fld,sk in (('reasons_add','reasons','for'),('against_add','against','against')):
        if k in v:
            x.setdefault(fld,[]); x[fld]=[r for r in x[fld] if r.get('label')!='Experts']+[v[k]]
            s=x.setdefault('summary',{}); t=s.get(sk) or ''
            line='Experts: '+v[k]['detail']
            if 'Experts:' not in t: s[sk]=(t.rstrip()+' '+line).strip()
    json.dump(d,open(p,'w'),indent=1); n+=1
    # sync game doc summary for card picks
    gid='_'.join(pid.split('_')[:2]); gpth=F+f'sports_nba_games__{gid}.json'
    gd,g=ld(gpth)
    for sl in ('side','total'):
        if (g['picks'].get(sl) or {}).get('doc_id')==pid: g['picks'][sl]['summary']=x['summary']
    json.dump(gd,open(gpth,'w'),indent=1)
for f in glob.glob(E+'picks/*.json'):
    shutil.copy(f,F+'sports_nba_picks__'+os.path.basename(f))
k=0
for f in glob.glob(E+'experts/*.json'):
    b=os.path.basename(f)
    if '_ActionNetwork_' in b: continue
    shutil.copy(f,F+'sports_nba_experts__'+b); k+=1
print('picks patched',n,'consensus picks',len(glob.glob(E+'picks/*.json')),'expert docs added',k)
