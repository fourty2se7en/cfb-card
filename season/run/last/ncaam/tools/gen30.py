import json,glob,os,re
exec(open('ops.py').read().split("ops.sort")[0].replace("'2026-12-02'","'2026-12-02'"))
CUT=0
U=set(l.split('|')[2]+'-'+l.split('|')[3] for l in open(W+'/data/espn_today_m.txt').read().splitlines()[1:] if l.split('|')[-1]=='p')
U|=set(re.sub(r'[^A-Za-z0-9]','',l.split('|')[2])+'-'+re.sub(r'[^A-Za-z0-9]','',l.split('|')[3]) for l in open(W+'/data/espn_today_m.txt').read().splitlines()[1:] if l.split('|')[-1]=='p')
ops=[o for o in ops if o[2]['path'].split('/')[-1].split('_')[1] in U]
LS='Odds API median of books'
def short(t,n=2):
    import re as _r
    x=_r.split(r'(?<=\.) ',t or ''); return ' '.join(x[:n])
DROP_S=('facts_for','last5','day','rule_variant')
SHP=json.load(open('sharp.json'))
_M=json.load(open('/home/claude/season/ncaam/dec11/w/hub/meta/ncaam.json')); _M=_M.get('data',_M)
TR={r['key']:(r.get('tiers') or {}) for r in _M['rules']}
def trec(rule,tier):
    t=(TR.get(rule) or {}).get(tier) or {}; s_=t.get('real')
    if not s_: return None
    return f"{tier} tier: {s_['w']}-{s_['l']}"+(f"-{s_['p']}" if s_.get('p') else '')+f" {s_['u']:+.2f}u (season record at the close, Dec 11 nightly rebuild)"

def sh_side(k,sec,i):
    a,h=k.split('-',1)
    return ['Over','Under'][i] if sec=='total' else [a,h][i]
out=[]
for t,pr,o in ops:
    d=dict(o['data']); p=o['path']
    if '/games/' in p:
        d.pop('lineups',None); d.pop('units',None); d['lineups_note']='Lineups and unit ratings added by the lineup step'
        tr_=d.get('trends') or {}
        for s_ in tr_:
            if isinstance(tr_[s_],dict) and tr_[s_].get('games'): tr_[s_]['games']=tr_[s_]['games'][:5]
        if isinstance(d.get('lines'),dict): d['lines']['book']=LS
        k=p.split('_',1)[1]; L=SHP.get(k,[])
        d['sharp']=[dict(market={'spread':'Spread','ml':'Moneyline','total':'Total'}[a],signal=b,side=sh_side(k,a,i),source='Action Network sharp report Dec 11 12:50 PM') for a,b,i in L]
        if L: d.setdefault('notes',[]).append('Action Network sharp report: '+'; '.join(f"{x['signal']} on {x['side']} ({x['market'].lower()})" for x in d['sharp']))
    else:
        for k in DROP_S: d.pop(k,None)
        d.pop('facts_for',None)
        if isinstance(d.get('rule_record'),dict):
            tr=trec(d.get('rule_key') or d.get('rule'),d.get('tier'))
            if tr: d['rule_record']=dict(d['rule_record'],tier=tr)
        d['line_source']=LS; d['run']='2026-12-11'
        if d.get('shadow') and isinstance(d.get('summary'),dict): d['summary']={'for':short(d['summary'].get('for')),'against':short(d['summary'].get('against'))}
        k=p.split('/')[-1].split('_')[1]; mk=d.get('market')
        if mk=='Moneyline':
            team=(d.get('pick') or '').split(' ')[0]
            for a,b,i in SHP.get(k,[]):
                if a!='spread': continue
                side=sh_side(k,a,i); it=dict(label=b,detail=f"Action Network sharp report: {b} on {side} (spread)",points=None,market='Spread',source='Action Network')
                (d.setdefault('reasons',[]) if side==team else d.setdefault('against',[])).append(it)
                if side!=team and d.get('summary'): d['summary']=dict(d['summary'],against=d['summary'].get('against','')+f" The sharp report shows {b.lower()} on {side} against the spread.")
    out.append((t,pr,dict(op='set',path=p,data=d)))
out.sort(key=lambda o:(o[1]!=1,o[0],o[1],o[2]['path']))
slots={}
for t,pr,o in out: slots.setdefault((pr!=1,t),[]).append(o)
CH=[]
for t in sorted(slots):
    cur=[];b=0
    for o in slots[t]:
        l=len(json.dumps(o,separators=(',',':'),ensure_ascii=False))
        if cur and (len(cur)>=50 or b+l>22000): CH.append((t,cur));cur=[];b=0
        cur.append(o);b+=l
    if cur: CH.append((t,cur))
os.makedirs('w',exist_ok=True)
for f in glob.glob('w/*'): os.remove(f)
for n,(t,c) in enumerate(CH):
    open(f'w/w_{n:02d}.json','w').write(json.dumps(c,separators=(',',':'),ensure_ascii=False))
    print(n,t,len(c),len(json.dumps(c,separators=(',',':'),ensure_ascii=False)))
