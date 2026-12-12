import json,glob,os,re,subprocess
T='/home/claude/season/ncaam/dec11/tools'
ops=[o for f in sorted(glob.glob(T+'/w/*.json')) for o in json.load(open(f))]
picks=[o for o in ops if '/picks/' in o['path']]; games=[o for o in ops if '/games/' in o['path']]
for f in glob.glob(T+'/wu/*.json'): os.remove(f)
for o in picks: json.dump(o['data'],open(f"{T}/wu/{o['path'].split('/')[-1]}.json",'w'))
r=subprocess.run(['python3','/home/claude/cfb-card/season/src/hub/writeups.py',T+'/wu','--write'],env=dict(os.environ,GAMES=T+'/gd',SPORT='ncaam'),capture_output=True,text=True)
open(T+'/writeups_log.txt','w').write(r.stdout+r.stderr); print('writeups changes',r.stdout.count('\n'),r.stderr[-300:])
REST=re.compile(r"^\S+ has \d+ days of rest to \S+'s \d+\.$")
def clean(t):
    ss=re.split(r'(?<=[.!?])\s+(?=[A-Z])',t or ''); out=[]; seen=set()
    has_rest=any('days of rest to' in s and not REST.match(s) for s in ss)
    for s in ss:
        k=s.strip().lower()
        if not k or k in seen: continue
        if has_rest and REST.match(s.strip()): continue
        seen.add(k); out.append(s.strip())
    return ' '.join(out)
for o in picks:
    d=json.load(open(f"{T}/wu/{o['path'].split('/')[-1]}.json")); d=d.get('data',d)
    if isinstance(d.get('summary'),dict): d['summary']={k:clean(v) for k,v in d['summary'].items()}
    o['data']=d
PS={o['path'].split('/')[-1]:o['data'] for o in picks}
NB='/home/claude/season/ncaam/dec11/nb/out2'; MW=json.load(open(T+'/move_web.json')) if os.path.exists(T+'/move_web.json') else {}
for o in games:
    g=o['data']; gid=o['path'].split('/')[-1]
    f=f'{NB}/{gid}.json'
    if os.path.exists(f):
        x=json.load(open(f)); nw=[n for n in x['news'] if not re.search(r'charleston southern|southern utah|game highlights',n['text'],re.I) or 'Colorado State' in n['text']]
        seen=set(); g['news']=[n for n in nw if not (n['text'] in seen or seen.add(n['text']))]
        g['move_why']=dict(x['move_why'],**MW.get(gid,{}))
    for mk,p in (g.get('picks') or {}).items():
        if isinstance(p,dict) and p.get('doc_id') in PS: p['summary']=PS[p['doc_id']].get('summary')
    for p in g.get('picks_extra') or []:
        if isinstance(p,dict) and p.get('doc_id') in PS: p['summary']=PS[p['doc_id']].get('summary')
card=[o for o in picks if not o['data'].get('shadow')]; sh=[o for o in picks if o['data'].get('shadow')]
for o in sh: o['data']['pending_hub']=True
def chunk(lst,lim=24000):
    ch=[];cur=[];b=0
    for o in lst:
        l=len(json.dumps(o,separators=(',',':'),ensure_ascii=False))
        if cur and (len(cur)>=50 or b+l>lim): ch.append(cur);cur=[];b=0
        cur.append(o);b+=l
    if cur: ch.append(cur)
    return ch
for f in glob.glob(T+'/fin/*'): os.remove(f)
for nm,lst in (('card',card),('games',games),('shadow',sh)):
    for n,c in enumerate(chunk(lst)): open(f'{T}/fin/{nm}_{n:02d}.json','w').write(json.dumps(c,separators=(',',':'),ensure_ascii=False))
print('card',len(card),'games',len(games),'shadow',len(sh)); os.system(f'ls -la {T}/fin')
