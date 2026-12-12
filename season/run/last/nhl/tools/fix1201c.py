import json,glob,os,copy,shutil
C='/home/claude/season/nhl/dec01c/'; H=C+'hub/'; NB=C+'nb/out/'; D='2026-12-01'; AS='2026-12-01'; PAS='2026-11-30'
OUTD=C+'out/'; shutil.rmtree(OUTD,ignore_errors=True); os.makedirs(OUTD)
def ld(p): return json.load(open(p))
def sv(p,d): json.dump(d,open(p,'w'),indent=1)
M=ld('/tmp/hub/meta/nhl.json'); M=M.get('data',M); MR={r['key']:r for r in M['rules']}
LS='ESPN DraftKings (credit pause, one book)'
def fixls(o):
    if isinstance(o,dict): return {k:fixls(v) for k,v in o.items()}
    if isinstance(o,list): return [fixls(v) for v in o]
    if isinstance(o,str): return o.replace('The Odds API median of books',LS).replace('The Odds API median of all books',LS).replace('texas222 no-vig','DraftKings no-vig').replace('texas222','DraftKings')
    return o
TIME={'CGY-DET':'5:00 PM','FLA-NYI':'5:00 PM','VAN-WSH':'5:00 PM','SJS-NJD':'5:30 PM','COL-BOS':'6:00 PM','BUF-EDM':'6:00 PM','DAL-SEA':'7:40 PM','MIN-ANA':'8:00 PM','VGK-LAK':'8:00 PM'}
P={}
for f in sorted(glob.glob(H+'sports_nhl_picks__2026-12-01_*.json')):
    did=os.path.basename(f)[len('sports_nhl_picks__'):-5]; P[did]=fixls(ld(f))
def tinfo(x): return (MR.get(x.get('rule')) or {}).get('tiers',{}).get(x.get('tier'),{})
def on(x): return bool(tinfo(x).get('on'))
def units(x): return ((tinfo(x).get('real') or {}).get('u') or 0)
def team(d):
    x=P[d]; pk=x['pick']
    if '_total_' in d: return None
    return pk.replace(' moneyline','').rsplit(' ',1)[0] if '_pl_' in d else pk.replace(' moneyline','')
active={d for d,x in P.items() if on(x)}
TR={'Strong':3,'Solid':2,'Lean':1}
dropped={}
for g in TIME:
    ids=[d for d in active if d.startswith(f'{D}_{g}_') and ('_ml_' in d or '_pl_' in d)]
    tm={}
    for d in ids: tm.setdefault(team(d),[]).append(d)
    if len(tm)>1:
        best=max(tm, key=lambda t: max((TR[P[d]['tier']],units(P[d])) for d in tm[t]))
        keep=sorted(tm[best],key=lambda d:-TR[P[d]['tier']])[0]
        for t,ds in tm.items():
            if t==best: continue
            for d in ds:
                active.discard(d)
                k=P[keep]; x=P[d]
                same=TR[x['tier']]==TR[k['tier']]
                why=(f"same {x['tier']} tier, and {k['rule_label'] if k.get('rule_label') else k['rule']} {k['tier']} has more season units ({units(k):+.2f}u vs {units(x):+.2f}u)" if same else f"{k['tier']} beats {x['tier']}")
                dropped[d]={'reason':f"Opposing picks in one game: the card keeps {k['pick']} ({k['rule']} {k['tier']}) over this pick ({why}), so this is a would-be pick.",'with':keep,'kept':k['pick']}
# totals opposing (over vs under among active)
for g in TIME:
    ids=[d for d in active if d.startswith(f'{D}_{g}_total_')]
    sides={P[d]['pick'].split()[0] for d in ids}
    assert len(sides)<=1,(g,ids)
card=set(active)
for d,x in P.items():
    r=MR.get(x.get('rule')) or {}; t=x.get('tier')
    x['line_source']=LS; x.pop('preview',None)
    if d in card:
        x['shadow']=False; x.pop('conflict',None)
    else:
        x['shadow']=True
        if d in dropped: x['conflict']=dropped[d]
        elif on(x):
            x['conflict']={'reason':'Card picked another rule in this game.','with':None,'kept':None}
        else:
            x['conflict']={'reason':f"The {t} tier of {r.get('label',x.get('rule'))} is off ({tinfo(x).get('pending_on')}), so this is a would-be pick.",'with':None,'kept':None}
    x['result']='pending'; x.setdefault('final',None)
    x['read_at']='Dec 1 ~9:20 AM Phoenix (ESPN DraftKings); Action Network ~9:30 AM; goalies ~9:40 AM'
    sv(OUTD+f'sports__nhl__picks__{d}.json',x)
print('card',len(card),'would-be',len(P)-len(card))
for d in sorted(card): print(' CARD',d,P[d]['pick'],P[d]['price'],P[d]['rule'],P[d]['tier'])
for d in sorted(dropped): print(' DROP',d,dropped[d]['reason'])
# previews from last night (pending hub) copied for writing
PREV={}
LV=ld('/home/claude/season/nhl/dec01p/ledger/ledger_versions.json')
for e in LV:
    if e['collection']=='sports/nhl/preview':
        y=ld(f"/home/claude/season/nhl/dec01p/ledger/sports__nhl__preview/{e['doc_id']}.json"); PREV[e['doc_id']]=y
        if e.get('version') is None: sv(OUTD+f"sports__nhl__preview__{e['doc_id']}.json",y)
def slot_of(d): return 'total' if '_total_' in d else 'puck_line' if '_pl_' in d else 'side'
prevcard={}
for pid,y in PREV.items():
    if y.get('shadow') is False:
        d=pid[len(PAS)+1:]; g=d[11:].split('_')[0]; prevcard.setdefault((g,slot_of(d)),[]).append((d,y))
REASON=json.load(open(C+'w/change_reasons.json'))
WHY=json.load(open(C+'w/move_why.json'))
GJ=ld(C+'w/goalies_dec01c.json')['games']; DKN=ld(C+'w/dk_now.json')
for f in sorted(glob.glob(H+'sports_nhl_games__2026-12-01_*.json')):
    g=fixls(ld(f)); k=os.path.basename(f).split('2026-12-01_')[1][:-5]; a,h=k.split('-')
    old=ld(f'/home/claude/season/nhl/dec01p/out/sports__nhl__games__2026-12-01_{k}.json')
    L=g['lines']; L['book']=LS; L['line_source']=LS; L['read_at']='9:20 AM Dec 1 (ESPN DraftKings, repo pull 16:20 UTC)'; L.pop('periods',None)
    try: nb=ld(NB+f'2026-12-01_{k}.json')
    except Exception: nb={}
    g['news']=nb.get('news') or old.get('news') or []
    mw=dict(old.get('move_why') or {}); mw['spread']=WHY[k]; mw.pop('total',None); g['move_why']=mw
    rn=g.get('rules_note') or ''
    if 'Credit pause' not in rn: g['rules_note']=rn+' Credit pause: no period lines or team totals, so first period and team total rules log nothing.'
    g['source_read']='Close-out read Tue Dec 1: ESPN DraftKings (credit pause, one book) 9:20 AM; Action Network moneyline, puck line and total splits plus sharp report about 9:30 AM (Chrome, PRO); Daily Faceoff and RotoWire goalies about 9:40 AM; ESPN injuries and news Dec 1 morning pull; NHL API team, skater and standings pulls Dec 1 6:30 AM (repo)'
    g.pop('preview',None); g['as_of']=AS
    g['goalie_status']={'read_at':'Dec 1 ~9:40 AM Phoenix','away':GJ[k]['away'],'home':GJ[k]['home'],'note':'Daily Faceoff and RotoWire; stronger status of the two kept.'}
    dn=DKN[k]
    lh=[x for x in (old.get('line_history') or []) if x.get('as_of')!=AS]
    lh.append(dict(as_of=AS, spread=f"{a if dn['pl'][0]<0 else h} -1.5", total=str(dn['total'][0]), ml_away=f"{dn['ml'][0]:+d}", ml_home=f"{dn['ml'][1]:+d}", source='ESPN DraftKings (credit pause, one book) 9:20 AM Dec 1'))
    g['line_history']=lh
    ph=[x for x in (old.get('pick_history') or []) if x.get('as_of')!=AS]
    for d,x in sorted(P.items()):
        if d.startswith(f'{D}_{k}_'):
            ph.append(dict(as_of=AS, market=slot_of(d), pick=x['pick'], price=x['price'], line=x.get('line'), tier=x['tier'], rule=x['rule'], shadow=bool(x.get('shadow'))))
    g['pick_history']=ph
    ch=[c for c in (old.get('changes') or []) if c.get('as_of')!=AS]
    Pk=g['picks']
    for slot,mk in (('side','_ml_'),('puck_line','_pl_'),('total','_total_')):
        act=[d for d in card if d.startswith(f'{D}_{k}_') and mk in d[len(D)+len(k)+1:]+'_']
        before=prevcard.get((k,slot),[])
        bstr=' and '.join(f"{y['pick']} {y['price']:+d} ({y['rule']} {y['tier']})" for _,y in before) or 'No pick'
        if act:
            d=sorted(act,key=lambda z:-TR[P[z]['tier']])[0]; x=P[d]
            Pk[slot]=dict(pick=x['pick'],price=x['price'],line=x.get('line'),tier=x['tier'],rule=x['rule'],rule_label=(MR[x['rule']].get('label')),doc_id=d,summary=x.get('summary'),market=x.get('market'),line_source=LS,as_of=AS)
            also=[P[z]['rule'] for z in act if z!=d and P[z]['pick']==x['pick'] and P[z].get('line')==x.get('line')]
            if also: Pk[slot]['also_rules']=also
            astr=' and '.join(f"{P[z]['pick']} {P[z]['price']:+d} ({P[z]['rule']} {P[z]['tier']})" for z in sorted(act))
        else:
            wb=[d for d in P if d.startswith(f'{D}_{k}_') and mk in d[len(D)+len(k)+1:]+'_']
            if wb:
                d0=sorted(wb,key=lambda z:(-TR[P[z]['tier']],z))[0]; x=P[d0]; r=MR.get(x['rule'],{})
                why=(x.get('conflict') or {}).get('reason','')
                none=f"No active rule tier fits. {r.get('label',x['rule'])} would pick {x['pick']} at {x['price']:+d}: {why}"
                Pk[slot]={'none':none,'analysis':(x.get('summary') or {}).get('for',''),'shadow_doc_id':d0}
            else:
                v=Pk.get(slot) or {}
                Pk[slot]={'none':(v.get('none') or 'No rule fits this market.').replace(' Picks post at the morning close-out.',''),'analysis':v.get('analysis','')}
            astr='No pick'
        if astr!=bstr:
            rs=REASON.get(f'{k}_{slot}','Close-out inputs changed; line move only, no news found.')
            ch.append(dict(as_of=AS, market=slot, **{'from':bstr,'to':astr}, line_from=None, line_to=None, reason=rs, source='Action Network splits and sharp report Dec 1 ~9:30 AM; Daily Faceoff and RotoWire ~9:40 AM; ESPN DraftKings 9:20 AM'))
    g['changes']=ch
    sv(OUTD+f'sports__nhl__games__2026-12-01_{k}.json',g)
    for c in ch:
        if c['as_of']==AS: print(' CHANGE',k,c['market'],':',c['from'],'->',c['to'])
st=ld(H+'standings__nhl.json'); sv(OUTD+'standings__nhl.json',fixls(st))
