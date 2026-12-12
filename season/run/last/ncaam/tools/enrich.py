import json,os,re,glob,copy
W='/home/claude/season/ncaam/dec11/w'; T='/home/claude/season/ncaam/dec11/tools'
S=json.load(open(T+'/splits.json')); SH=json.load(open(T+'/sharp.json'))
P=json.load(open(W+'/out/hubw/picks.json')); SD=json.load(open(W+'/out/hubw/shadow.json')); G=json.load(open(W+'/out/hubw/games_today.json'))
GD={g['id']:g['data'] for g in G}
key=lambda a,h: f"{a}-{h}"
def nm(d,c):
    t=d['away'] if d['away'].get('code')==c else d['home']; return t.get('short') or t.get('name') or c
def avg(x): x=[v for v in (x or []) if v is not None]; return sum(x)/len(x) if x else None
def num(s):
    m=re.search(r'[-+]?\d+(\.\d+)?',str(s or '')); return float(m.group()) if m else (0.0 if 'PK' in str(s) else None)
def sharp_items(d,g):
    a,h=d['away'],d['home']; k=key(a,h); mk=d.get('market'); pick=d.get('pick','')
    if pick.startswith('1H') or 'NCAAM_1H' in (d.get('rule') or ''): return [],[]
    sec={'Spread':'spread','Moneyline':'ml','Total':'total'}.get(mk)
    if not sec: return [],[]
    v=S.get(k); pro=[];con=[]
    idx=(0 if pick.startswith('Over') else 1) if sec=='total' else (0 if pick.split(' ')[0]==a else 1)
    for s_,name,i in SH.get(k,[]):
        if s_!=sec: continue
        side=(['Over','Under'][i] if sec=='total' else [nm(g,a),nm(g,h)][i])
        it=dict(label=name,detail=f"Action Network sharp report: {name} on {side} ({ {'spread':'spread','ml':'moneyline','total':'total'}[sec]})",points=None,market=mk,source='Action Network')
        (pro if i==idx else con).append(it)
    if v and sec=='total' and v['total']['over_tickets'] is not None:
        ot,om=v['total']['over_tickets'],v['total']['over_money']; t,m=(ot,om) if idx==0 else (100-ot,100-om)
        if m!=t:
            it=dict(label='Money ahead of tickets' if m>t else 'Public side',detail=f"{'Over' if idx==0 else 'Under'} has {t}% of tickets and {m}% of the money",points=None,market='Total',source='Action Network')
            (pro if m>t else con).append(it)
    if v and sec=='ml' and v['ml']['home_tickets'] is not None:
        ht,hm=v['ml']['home_tickets'],v['ml']['home_money']; t,m=(100-ht,100-hm) if idx==0 else (ht,hm)
        if m!=t:
            it=dict(label='Money ahead of tickets' if m>t else 'Public side',detail=f"{pick.split(' ')[0]} has {t}% of moneyline tickets and {m}% of the money",points=None,market='Moneyline',source='Action Network')
            (pro if m>t else con).append(it)
    return pro,con
def facts(d,g):
    """Plain game facts split into (for, against) sentences."""
    F,A=[],[]; a,h=d['away'],d['home']; ta,th=g['trends'].get('away') or {},g['trends'].get('home') or {}
    na,nh=nm(g,a),nm(g,h); pick=d.get('pick',''); mk=d.get('market')
    isT=pick.startswith('Over') or pick.startswith('Under') or pick.startswith('1H')
    def form(t,n):
        l5=t.get('last5') or []; w=l5.count('W'); m=avg(t.get('last5_margins'))
        s=f"{n} is {w}-{len(l5)-w} in its last {len(l5)}" if l5 else f"{n}"
        if t.get('pf') is not None and t.get('pa') is not None: s+=f", scoring {t['pf']:.1f} and allowing {t['pa']:.1f} a game"
        if t.get('streak'): s+=f" ({t['streak']})"
        return s+'.',(t.get('pf') or 0)-(t.get('pa') or 0)
    if not isT:
        pc=pick.split(' ')[0]; pt,ot=(ta,th) if pc==a else (th,ta); pn,on=(na,nh) if pc==a else (nh,na)
        s1,n1=form(pt,pn); s2,n2=form(ot,on)
        (F if n1>=n2 else A).append(s1); (F if n2<n1 else A).append(s2)
        ra,rh=pt.get('rest_days'),ot.get('rest_days')
        if ra is not None and rh is not None and abs(ra-rh)>=2:
            (F if ra>rh else A).append(f"{pn} has {ra} days of rest to {on}'s {rh}.")
        if g.get('neutral'): pass
        elif pc==h: F.append(f"{pn} is at home ({g.get('venue','')}).".replace(' ()',''))
        else: A.append(f"{on} has the home court ({g.get('venue','')}).".replace(' ()',''))
        mv=[m for m in (g.get('moves') or []) if 'spread' in m.lower() and 'Odds API' in m] or [m for m in (g.get('moves') or []) if 'spread' in m.lower()]
        if mv:
            m=re.search(r'opened (\S+) ([+-]?[\d.]+|PK).*?now (?:\S+ )?(\S+) ([+-]?[\d.]+|PK)',mv[0])
            if m:
                o=num(m[2]) if m[2]!='PK' else 0.0; n_=num(m[4]) if m[4]!='PK' else 0.0
                oh=o if m[1]==h else -o; nh_=n_ if m[3]==h else -n_
                if abs(nh_-oh)>=0.5:
                    toward_home=nh_<oh
                    s=f"The spread opened {m[1]} {m[2]} and is now {m[3]} {m[4]}, a move toward {nh if toward_home else na}."
                    (F if (toward_home==(pc==h)) else A).append(s)
    else:
        tl=num(pick.split()[-1] if not pick.startswith('1H') else pick.split()[-1])
        ua=avg(ta.get('last5_totals')); uh=avg(th.get('last5_totals'))
        over=('Over' in pick)
        if ua is not None and uh is not None and tl:
            comb=(ua+uh)/2; s=f"{na} games have averaged {ua:.1f} total points and {nh} games {uh:.1f} lately, about {comb:.1f} against a {tl:g} line." if not pick.startswith('1H') else f"{na} games have averaged {ua:.1f} total points and {nh} games {uh:.1f} lately."
            if not pick.startswith('1H'): (F if (comb>tl)==over else A).append(s)
            else: A.append(s) if comb>150 else F.append(s)
        if ta.get('pf') is not None and th.get('pf') is not None:
            pr=(ta['pf']+th['pa'])/2+(th['pf']+ta['pa'])/2
            if tl and not pick.startswith('1H'):
                s=f"Season scoring (each offense against the other's defense) points to about {pr:.0f} points."
                (F if (pr>tl)==over else A).append(s)
        mv=[m for m in (g.get('moves') or []) if 'total' in m.lower()]
        if mv:
            m=re.search(r'total opened ([\d.]+), now ([\d.]+)',mv[0])
            if m and abs(float(m[2])-float(m[1]))>=0.5:
                up=float(m[2])>float(m[1]); s=f"The total opened {m[1]} and is now {m[2]}, a move toward the {'Over' if up else 'Under'}."
                (F if up==over else A).append(s)
    return F,A
def sent(items): return ' '.join(f"{x['detail']}." for x in items)
out={}
for lst,fn in ((P,'picks'),(SD,'shadow')):
    for x in lst:
        d=x['data']; g=GD.get(f"{d['date']}_{d['away']}-{d['home']}")
        if not g or d.get('market')=='Prop': continue
        pro,con=sharp_items(d,g)
        d['reasons']=(d.get('reasons') or [])+pro; d['against']=(d.get('against') or [])+con
        F,A=facts(d,g); sm=d.get('summary') or {}
        f0=sm.get('for') or ''; a0=sm.get('against') or ''
        d['summary']={'for':' '.join(s for s in [f0]+F+([sent(pro)] if pro else []) if s).strip(),'against':' '.join(s for s in [a0]+A+([sent(con)] if con else []) if s).strip()}
        d['facts_for']=F  # temp
os.makedirs(T+'/pd',exist_ok=True)
for f in glob.glob(T+'/pd/*.json'): os.remove(f)
for x in P+SD: json.dump(x,open(f"{T}/pd/{x['id']}.json",'w'))
os.makedirs(T+'/gd',exist_ok=True)
for x in G: json.dump(x['data'],open(f"{T}/gd/{x['id']}.json",'w'))
print('pick docs',len(P)+len(SD))
