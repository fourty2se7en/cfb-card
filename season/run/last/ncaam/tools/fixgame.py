import json,glob,os
V='/home/claude/season/ncaam/dec11/vhub/sports/ncaam'
PS={os.path.basename(f)[:-5]:json.load(open(f)) for f in glob.glob(V+'/picks/2026-12-11_*.json')}
n=0
for f in glob.glob(V+'/games/2026-12-11_*.json'):
    g=json.load(open(f)); ch=False
    for mk in ('side','total'):
        p=(g.get('picks') or {}).get(mk)
        if isinstance(p,dict) and p.get('doc_id') in PS and PS[p['doc_id']].get('shadow'):
            sd=PS[p['doc_id']]; kept=(sd.get('conflict') or {}).get('with') if isinstance(sd.get('conflict'),dict) else None
            ex=[x for x in g.get('picks_extra') or [] if x.get('doc_id')==kept]
            if ex:
                x=ex[0]; g['picks_extra']=[y for y in g['picks_extra'] if y is not x]
                g['picks'][mk]={k:x[k] for k in ('pick','price','tier','rule_label','doc_id','summary') if k in x}
            else:
                g['picks'][mk]={'none':'The only rules that fit this market lost to an opposing card pick or are not active at their tier, so they are tracked as would be picks'}
            print(os.path.basename(f),mk,p['pick'],'->',g['picks'][mk].get('pick')); ch=True
    if ch: json.dump(g,open(f,'w'),ensure_ascii=False); n+=1
# also check every card pick appears in game doc picks or picks_extra
for i,d in PS.items():
    if d.get('shadow'): continue
    gid=i.split('_')[0]+'_'+i.split('_')[1]; g=json.load(open(f'{V}/games/{gid}.json'))
    ids=[p.get('doc_id') for p in (g.get('picks') or {}).values() if isinstance(p,dict)]+[p.get('doc_id') for p in g.get('picks_extra') or []]
    if i not in ids: print('MISSING in game doc',i)
print('fixed',n)
