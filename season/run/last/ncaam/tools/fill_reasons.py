import json,glob,re,sys
B='/home/claude/season/ncaam/dec19'; V=B+'/vhub/sports/ncaam/games'
S=json.load(open(B+'/tools/splits.json')); SH=json.load(open(B+'/tools/sharp.json'))
BD={}
for l in open(B+'/w/data/espn_board.txt'):
    f=l.rstrip('\n').split('|')
    if len(f)>18: BD[f[3]+'-'+f[4]]=dict(osp=float(f[14]) if f[14] else None,csp=float(f[15]) if f[15] else None,otot=float(f[16]) if f[16] else None,ctot=float(f[17]) if f[17] else None)
num=lambda s:(float(re.search(r'[-+]?\d+(\.\d+)?',s).group()) if s and re.search(r'\d',s) else None)
def row(label,detail,points,source,market): return dict(label=label,detail=detail,points=points,source=source,market=market,auto=True)
stat={'games':0,'with_signals':0}
for f in sorted(glob.glob(V+'/2026-12-19_*.json')):
    g=json.load(open(f)); a,h=g['away']['code'],g['home']['code']; k=f"{a}-{h}"
    nm={a:g['away'].get('short') or a,h:g['home'].get('short') or h}
    v=S.get(k); b=BD.get(k,{}); sh=SH.get(k,[]); m=g.get('model') or {}
    # ---------- side rows, scored toward home (+) / away (-)
    SR=[]  # (dir, row) dir=+1 home, -1 away
    if v and v['spread']['home_tickets'] is not None:
        ht,hm=v['spread']['home_tickets'],v['spread']['home_money']
        for t,mn,dirn,cd in ((ht,hm,1,h),(100-ht,100-hm,-1,a)):
            if mn-t>=10: SR.append((dirn,row('Money ahead of tickets',f"{nm[cd]} has {t}% of spread tickets and {mn}% of the money",1,'Action Network','Spread')))
            if t>=65: SR.append((-dirn,row('Fade the public',f"{nm[cd]} has {t}% of spread tickets; the public side",1,'Action Network','Spread')))
    if v and v['ml']['home_tickets'] is not None:
        ht,hm=v['ml']['home_tickets'],v['ml']['home_money']
        for t,mn,dirn,cd in ((ht,hm,1,h),(100-ht,100-hm,-1,a)):
            if mn-t>=10: SR.append((dirn,row('Money ahead of tickets',f"{nm[cd]} has {t}% of moneyline tickets and {mn}% of the money",None,'Action Network','Moneyline')))
    for sec,lab,i in sh:
        if sec in('spread','ml'):
            cd=[a,h][i]; SR.append((1 if i==1 else -1,row(lab,f"Action Network sharp report: {lab} on {nm[cd]} ({'spread' if sec=='spread' else 'moneyline'})",1 if sec=='spread' else None,'Action Network','Spread' if sec=='spread' else 'Moneyline')))
    if b.get('osp') is not None and b.get('csp') is not None and b['osp']!=b['csp']:
        d=b['osp']-b['csp']  # >0 home got more favored
        cd=h if d>0 else a
        SR.append((1 if d>0 else -1,row('Line moved toward it',f"Spread moved {abs(d):g} toward {nm[cd]} (home line {b['osp']:+g} to {b['csp']:+g}, Odds API median of books)",2 if abs(d)>=1 else 1,'Odds API median of books','Spread')))
    if v and v.get('open') and b.get('csp') is not None:
        ao=v['open']['home_spread']; d=ao-b['csp']
        if abs(d)>=1:
            cd=h if d>0 else a
            SR.append((1 if d>0 else -1,row('Move since the Action Network open',f"Opened {nm[h]} {ao:+g} at Action Network, now {b['csp']:+g}: {abs(d):g} toward {nm[cd]}",None,'Action Network','Spread')))
    ms=m.get('our_spread')
    if ms and b.get('csp') is not None:
        mt=ms.split(' ')[0]; mv=num(ms) or 0.0; mh=mv if mt==h else -mv  # model home spread
        e=b['csp']-mh  # >0: home better than line
        if abs(e)>=0.5:
            cd=h if e>0 else a
            SR.append((1 if e>0 else -1,row('Model vs spread',f"Our model {ms} against {nm[h]} {b['csp']:+g}: {abs(e):.1f} points of value on {nm[cd]}",min(4,int(abs(e)//2)) or None,'Card model','Spread')))
    ra=(g.get('trends') or {}).get('away',{}).get('rest_days'); rh=(g.get('trends') or {}).get('home',{}).get('rest_days')
    if isinstance(ra,(int,float)) and isinstance(rh,(int,float)) and ra!=rh:
        cd=h if rh>ra else a
        SR.append((1 if rh>ra else -1,row('Rest edge',f"{nm[cd]} has {max(ra,rh)} days of rest to {min(ra,rh)}",1 if abs(ra-rh)>=2 else None,'ESPN schedule','Game context')))
    if not g.get('neutral'): SR.append((1,row('Home court',f"{nm[h]} at home",1,'ESPN schedule','Game context')))
    # ---------- total rows (+ over)
    TR=[]
    if v and v['total']['over_tickets'] is not None:
        ot,om=v['total']['over_tickets'],v['total']['over_money']
        for t,mn,dirn,sd in ((ot,om,1,'Over'),(100-ot,100-om,-1,'Under')):
            if mn-t>=10: TR.append((dirn,row('Money ahead of tickets',f"{sd} has {t}% of tickets and {mn}% of the money",1,'Action Network','Total')))
            if t>=65: TR.append((-dirn,row('Fade the public',f"{sd} has {t}% of total tickets; the public side",1,'Action Network','Total')))
    for sec,lab,i in sh:
        if sec=='total': TR.append((1 if i==0 else -1,row(lab,f"Action Network sharp report: {lab} on the {['Over','Under'][i]}",1,'Action Network','Total')))
    if b.get('otot') is not None and b.get('ctot') is not None and b['otot']!=b['ctot']:
        d=b['ctot']-b['otot']
        TR.append((1 if d>0 else -1,row('Total moved',f"Total {'rose' if d>0 else 'fell'} from {b['otot']:g} to {b['ctot']:g} (Odds API median of books)",2 if abs(d)>=2 else 1,'Odds API median of books','Total')))
    if v and v.get('open') and b.get('ctot') is not None and abs(b['ctot']-v['open']['total'])>=1.5:
        d=b['ctot']-v['open']['total']
        TR.append((1 if d>0 else -1,row('Move since the Action Network open',f"Total opened {v['open']['total']:g} at Action Network, now {b['ctot']:g}",None,'Action Network','Total')))
    mt_=num(m.get('our_total'))
    if mt_ is not None and b.get('ctot') is not None and abs(mt_-b['ctot'])>=1:
        e=mt_-b['ctot']
        TR.append((1 if e>0 else -1,row('Model vs total',f"Our model total {mt_:.1f} against {b['ctot']:g}: {abs(e):.1f} points {'over' if e>0 else 'under'}",min(4,int(abs(e)//2)) or None,'Card model','Total')))
    # ---------- orientation
    P=g.get('picks') or {}; ps=P.get('side') or {}; pt=P.get('total') or {}
    if ps.get('pick'): xs=1 if ps['pick'].split(' ')[0]==h else -1
    else:
        sc=sum(d*(r['points'] or 0.5) for d,r in SR); xs=1 if sc>0 else -1 if sc<0 else (1 if (num(ms or '') or 0)<=0 and ms and ms.split(' ')[0]==h else -1)
    if pt.get('pick'): xt=1 if 'Over' in pt['pick'] else -1
    else:
        sc=sum(d*(r['points'] or 0.5) for d,r in TR); xt=1 if sc>=0 else -1
    R=g.setdefault('reasons',{})
    for key,rows,x in (('side',SR,xs),('total',TR,xt)):
        pro=[r for d,r in rows if d==x]; con=[r for d,r in rows if d!=x]
        for kk,new in ((key,pro),(key+'_against',con)):
            cur=R.get(kk) or []
            if cur: continue
            have={(c.get('label'),c.get('detail')) for c in cur}; labs={c.get('label') for c in cur}
            add=[r for r in new if (r['label'],r['detail']) not in have and not (r['label'] in labs and r['label'] in ('Home court','Rest edge'))]
            # skip rows whose topic already sits on the other list
            other=R.get(key+'_against' if kk==key else key) or []
            add=[r for r in add if not any(r['detail']==o.get('detail') for o in other)]
            R[kk]=cur+add
        if not P.get(key,{}).get('pick'):
            lean=(nm[h] if x==1 else nm[a]) if key=='side' else ('Over' if x==1 else 'Under')
            R[key+'_lean']=lean
    stat['games']+=1; stat['with_signals']+=int(all(R.get(z) for z in ('side','total')) )
    json.dump(g,open(f,'w'),ensure_ascii=False)
    print(k,{z:len(R.get(z) or []) for z in ('side','side_against','total','total_against')})
print(stat)
