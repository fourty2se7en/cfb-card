import json,glob,os,shutil
O='/home/claude/season/nhl/dec12/out/'; E='/home/claude/season/nhl/dec12/experts_out/'
ld=lambda p: json.load(open(p)); 
def sv(p,d): json.dump(d,open(p,'w'),indent=1)
PP=ld(E+'pick_patch.json'); GP=ld(E+'game_patch.json')
for d,pt in PP.items():
    p=O+f'sports__nhl__picks__{d}.json'; x=ld(p)
    for k,v in pt.items():
        if k.endswith('_add'):
            fld=k[:-4]; L=[r for r in (x.get(fld) or []) if r.get('label')!='Experts']; L.append(v); x[fld]=L
        else: x[k]=v
    sv(p,x)
G={}
for gid,pt in GP.items():
    p=O+f'sports__nhl__games__{gid}.json'; g=ld(p); g.update(pt); sv(p,g); G[gid]=g
# moneyline and puck line picks (pick_patch reaches totals only, B item)
for f in glob.glob(O+'sports__nhl__picks__*.json'):
    did=os.path.basename(f)[len('sports__nhl__picks__'):-5]
    if did in PP or not ('_ml_' in did or '_pl_' in did): continue
    x=ld(f); gid=did[:did.index('_',11)]; g=G.get(gid)
    if not g: continue
    a,h=x['away'],x['home']; team=a if (x['pick'].startswith(g['away']['name']) if isinstance(g.get('away'),dict) else False) else None
    names={a:[],h:[]}
    for e in g['experts']:
        if e['market'] in ('Moneyline','Spread'):
            s=e.get('side'); t=a if s=='away' else h if s=='home' else None
            if t: names[t].append(f"{e['name']} ({e['platform']})")
    pt=a if x['pick'].startswith(g['away'].get('name','@@')) else h
    fo,ag=names[pt],names[h if pt==a else a]
    item={'label':'Experts','detail':f"{len(fo)} named experts on this side, {len(ag)} on the other side ({', '.join(fo+ag)}).",'market':'Game context','points':None,'source':'Expert consensus'}
    fld='reasons' if len(fo)>len(ag) else 'against'
    for k in ('reasons','against'): x[k]=[r for r in (x.get(k) or []) if r.get('label')!='Experts']
    x[fld].append(item); x['experts']=[e for e in g['experts'] if e['market'] in ('Moneyline','Spread')]
    sv(f,x); print(did,pt,fld,item['detail'])
for f in glob.glob(E+'picks/*.json'):
    x=ld(f); x['line_source']='Odds API median of books'; sv(O+'sports__nhl__picks__'+os.path.basename(f),x)
for f in glob.glob(E+'experts/*.json'):
    shutil.copy(f,O+'sports__nhl__experts__'+os.path.basename(f))
print('done')
