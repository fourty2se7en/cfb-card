import json,glob,re,os
os.chdir('/home/claude/season/nba/dec02/run')
GD='2026-12-01'
M=json.load(open('../w/meta_post01c.json'));M=M.get('data',M);R={r['key']:r for r in M['rules']}
SRC='ESPN DraftKings (credit pause, one book)'
def rec(x): return None if not x else f"{x['w']}-{x['l']}"+(f"-{x['p']}" if x.get('p') else '')+f" {x['u']:+.2f}u"
def why_off(rk,t):
    tr=(R[rk].get('tiers') or {}).get(t) or {}; r=tr.get('real'); n=(r['w']+r['l']+r.get('p',0)) if r else 0
    lab=R[rk].get('label') or rk
    if not r: return f"the {t} tier of {lab} is off: it has no graded status picks yet (20 needed to turn on)"
    if n<20: return f"the {t} tier of {lab} is off: its status record is {rec(r)} on {n} picks, under the 20 pick minimum"
    if r['u']<0: return f"the {t} tier of {lab} is off: its status record is {rec(r)}, red"
    return f"the {t} tier of {lab} is off"
def ld(f): d=json.load(open(f)); return d, d.get('data',d)
def sv(f,d): json.dump(d,open(f,'w'),indent=1)
NOW={}
for ln in open('../t222_now.txt').read().splitlines()[1:]:
    t,rest=ln.split(':',1); f=[x.strip() for x in rest.split('|')]; NOW[t]=dict(sp=f[0],tot=f[1],ml=f[2])
OPEN={}
for ln in open('../t222.txt').read().splitlines()[1:]:
    t,rest=ln.split(':',1); f=[x.strip() for x in rest.split('|')]; OPEN[t]=dict(sp=f[0],tot=f[1],ml=f[2])
INJ={}
for ln in open('../injuries_raw.txt').read().splitlines()[1:]:
    t,r=ln.split(': ',1); INJ[t]=[m.group(1) for it in r.split('; ') for m in [re.match(r'(.+?) Out \(',it)] if m]
# ---- preview (Nov 26) picks for change entries
PV=json.load(open('/home/claude/season/nba/dec01p/run/preview_out.json'))  # Mon Nov 30 preview of Dec 1
PREV={}
for pid,x in PV['sports/nba/preview'].items():
    PREV.setdefault(x['game_id'].split('_')[1],[]).append(x)
CHG_REASON=json.load(open('../w/chg_reasons01c.json')) if os.path.exists('../w/chg_reasons01c.json') else {}
SLOT={'Moneyline':'side','Spread':'side','Total':'total'}
P={}
for f in sorted(glob.glob('final/sports_nba_picks__*.json')):
    d,x=ld(f); rk=x['rule']; t=x['tier']; tr=(R[rk].get('tiers') or {}).get(t) or {}
    if not tr.get('on') and not x.get('shadow'):
        # legacy card pick id (_side/_total) from a tier that is off: a would-be pick with the rule key in its id (Dec 1 close-out fix)
        x['shadow']=True
        did0=f.split('__')[1][:-5]
        if not did0.endswith('_'+rk):
            nf=f.replace(did0+'.json',did0+'_'+rk+'.json'); os.remove(f); f=nf
            if 'doc_id' in x: x['doc_id']=did0+'_'+rk
    on=bool(tr.get('on')) and not x.get('shadow')
    x['rule_label']=R[rk].get('label') or x.get('rule_label')
    if x.get('shadow'):
        w=why_off(rk,t) if not tr.get('on') else None
        base=(w[0].upper()+w[1:]) if w else (x.get('conflict') if isinstance(x.get('conflict'),str) else 'Card picked another rule in this game')
        x['conflict']=base+(', so this fit is logged as a would-be pick.' if w else '')
        if x.get('opposes'): x['conflict']+=' '+x['opposes']+'.'
        x['tier_status']='turned off tier' if not tr.get('on') else 'on'
    else:
        if not isinstance(x.get('conflict'),dict): x.pop('conflict',None)
        x['tier_status']='on'
    if isinstance(x.get('tier_record'),dict): x['tier_record']['real']=rec(tr.get('real')); x['tier_record']['last_3_weeks']=rec(tr.get('real_month'))
    s=x.get('summary') or {}
    for k in ('for','against'):
        if s.get(k): s[k]=s[k].replace("; blended with the opener and calibrated on this season's games it gives",", which gives")
    x['line_source']=SRC+', opening line (A32: NBA picks at the opener)'
    if isinstance(x.get('note'),str): x['note']=x['note'].replace('the Odds API opening line (median of books','the ESPN DraftKings opening line (credit pause, one book').replace('Odds API','ESPN DraftKings')
    did=f.split('__')[1][:-5]; key=did.split('_')[1]
    # change vs preview
    slot=SLOT.get(x['market']); prev=None if not PREV else [p for p in PREV.get(key,[]) if SLOT.get(p['market'])==slot and p['rule']==rk]
    if prev is None: pass
    elif not prev:
        x['change']=dict(from_as_of='2026-11-30',**{'from':'No preview pick for this rule'},reason=CHG_REASON.get(key,{}).get(slot,'line move only, no news found'),source=CHG_REASON.get(key,{}).get('source','ESPN DraftKings lines, ESPN injury report'))
    elif prev[0]['pick']!=x['pick'] or prev[0]['tier']!=x['tier']:
        x['change']=dict(from_as_of='2026-11-30',**{'from':f"{prev[0]['pick']} ({prev[0]['tier']})"},reason=CHG_REASON.get(key,{}).get(slot,'line move only, no news found'),source=CHG_REASON.get(key,{}).get('source','ESPN DraftKings lines'))
    P.setdefault(key,[]).append((did,x))
    sv(f,d)
CHANGES={}
ACTIVE={did for k,v in P.items() for did,x in v if not x.get('shadow')}
for key in (set(list(P)+list(PREV)) if PREV else []):
    for slot in ('side','total'):
        now={(x['rule'],x['pick']):(did,x) for did,x in P.get(key,[]) if SLOT.get(x['market'])==slot}
        old={(p['rule'],p['pick']):p for p in PREV.get(key,[]) if SLOT.get(p['market'])==slot}
        rs=CHG_REASON.get(key,{}); why=rs.get(slot,'line move only, no news found'); src=rs.get('source','ESPN DraftKings lines')
        for k,(did,x) in now.items():
            if k not in old:
                o=[p for (r,pk),p in old.items() if r==k[0]]
                CHANGES.setdefault(key,[]).append(dict(as_of=GD,market=slot,rule=k[0],**{'from':(f"{o[0]['pick']} ({o[0]['tier']})" if o else 'No pick')},to=f"{x['pick']} ({x['tier']}{'' if x.get('shadow') else ', card pick'})",
                    line_from=(o[0].get('line') if o else None),line_to=x.get('line'),reason=why,source=src))
            elif old[k]['tier']!=x['tier']:
                CHANGES.setdefault(key,[]).append(dict(as_of=GD,market=slot,rule=k[0],**{'from':f"{old[k]['pick']} ({old[k]['tier']})"},to=f"{x['pick']} ({x['tier']})",line_from=old[k].get('line'),line_to=x.get('line'),reason=why,source=src))
        for k,p in old.items():
            if k not in now and not any(r==k[0] for r,_ in now):
                CHANGES.setdefault(key,[]).append(dict(as_of=GD,market=slot,rule=k[0],**{'from':f"{p['pick']} ({p['tier']})"},to='No pick',line_from=p.get('line'),line_to=None,reason=why,source=src))
json.dump(CHANGES,open('changes01c.json','w'),indent=1)
NEWS={os.path.basename(f)[:-5]:json.load(open(f)) for f in glob.glob('../newsout/*.json')}
MW=json.load(open('../w/move_why01c.json')) if os.path.exists('../w/move_why01c.json') else {}
for f in sorted(glob.glob(f'final/sports_nba_games__{GD}_*.json')):
    d,g=ld(f); gid=f.split('__')[1][:-5]; key=gid.split('_')[1]; a,h=key.split('-')
    g['props']=[]; g.pop('preview',None); g.pop('as_of',None)
    for slot in ('side','total'):
        v=g['picks'].get(slot) or {}
        v.pop('preview',None); v.pop('as_of',None)
        if v.get('pick') and v.get('doc_id') in ACTIVE: g['picks'][slot]=v; continue
        if v.get('pick'):
            A=[(did,x) for did,x in P.get(key,[]) if SLOT.get(x['market'])==slot and not x.get('shadow')]
            if A:
                did,x=A[0]; g['picks'][slot]=dict(pick=x['pick'],price=x['price'],line=x.get('line'),market=x['market'],tier=x['tier'],rule=x['rule'],rule_label=x['rule_label'],doc_id=did,summary=x.get('summary')); continue
        L=[(did,x) for did,x in P.get(key,[]) if SLOT.get(x['market'])==slot]
        if L:
            parts=[f"{x['pick']} ({x['price']:+d}) fits {x['rule_label']}, {x['tier']} tier" for did,x in L]
            v['none']="No card pick. "+'; '.join(parts)+". Every one of those tiers is off (under the 20 pick minimum or red), so each fit is logged as a would-be pick."
            v['shadow_doc_ids']=[did for did,x in L]
        else:
            v['none']=("No side rule fits: the spread did not move at both opening sources against the tickets, the favorite and underdog moneyline rules need a price inside -200 to +200 with the signals on that team, and the model edge was under the 1% the model rules need."
                       if slot=='side' else "No total rule fits: the total did not fall at both opening sources and the model total sits too close to the posted number for a model rule.")
            v.pop('shadow_doc_ids',None)
        for k in ('pick','price','tier','rule','rule_label','doc_id','summary','market','line','line_source','shadow','reasons','against'): v.pop(k,None)
        g['picks'][slot]=v
    L=g['lines']; L['book']=SRC; L['line_source']=SRC; L['read_at']='DraftKings open 7:13 AM, current 9:20 AM Tue Dec 1'
    L['openers']=L.get('openers','').replace('The Odds API open','DraftKings open')
    L['current']=dict(spread={'away':NOW[a]['sp'],'home':NOW[h]['sp']},moneyline={'away':NOW[a]['ml'],'home':NOW[h]['ml']},total={'over':NOW[a]['tot'][1:],'under':NOW[h]['tot'][1:]})
    L['note']='Spread, total and moneyline above are the DraftKings opening line (A32: NBA picks at the opener); current is the DraftKings line at 9:20 AM.'
    mv=[]
    for m in g.get('moves',[]):
        mm=re.match(r'(Spread|Total): Action Network open (.+?), DraftKings open (.+?), now .+? at texas222 \((.+?) at DraftKings\)\.',m)
        mv.append(f"{mm.group(1)}: DraftKings opened {mm.group(3)}, now {mm.group(4)} (Action Network open {mm.group(2)})." if mm else m.replace(' at texas222',''))
    g['moves']=mv
    g['notes']=[x.replace('texas222','DraftKings') for x in g.get('notes',[])]
    for ad in g['model'].get('adjustments',[]): ad['out']=INJ.get(ad['team'],[])
    src=None
    for side in ('away','home'):
        for p in g.get('lineups',{}).get(side,[]): src=p.pop('source',src)
    g['lineups_source']=src
    n=NEWS.get(gid,{}); g['news']=n.get('news',[]); g['move_why']={**(n.get('move_why') or {}), **(MW.get(key) or {})}
    # history: keep the Nov 26 preview entries, add today's
    pg=PV['sports/nba/games'].get(gid,{})
    ph=[e for e in pg.get('pick_history',[]) if e.get('as_of')!=GD]
    for slot in ('side','total'):
        L2=[x for did,x in P.get(key,[]) if SLOT.get(x['market'])==slot]
        if not L2: ph.append(dict(as_of=GD,market=slot,pick='No pick',price=None,line=None,tier=None,rule=None,shadow=None))
        for x in L2: ph.append(dict(as_of=GD,market=slot,pick=x['pick'],price=x['price'],line=x.get('line'),tier=x['tier'],rule=x['rule'],shadow=bool(x.get('shadow'))))
    g['pick_history']=ph
    lh=[e for e in pg.get('line_history',[]) if e.get('as_of')!=GD]
    lh.append(dict(as_of=GD,spread=f"{a} {NOW[a]['sp'].split()[0]}",total=NOW[a]['tot'].split()[0][1:],ml_away=NOW[a]['ml'],ml_home=NOW[h]['ml'],source=SRC+' current line 9:20 AM'))
    g['line_history']=lh
    g['changes']=[c for c in pg.get('changes',[]) if c.get('as_of')!=GD]+CHANGES.get(key,[])
    g['source_read']='Game day close-out read Tue Dec 1 about 9:30 AM Phoenix: ESPN DraftKings lines (credit pause, one book; open 7:13 AM, current 9:20 AM), Action Network splits, sharp report and experts (Chrome), Sportradar win chances, ESPN injury report of Dec 1, standings and box scores through Nov 29 (GitHub pull)'
    js=json.dumps(g)
    bad=re.findall(r'.{60}(?:texas222|Odds API).{30}',js)
    if bad: print('LABEL',gid,bad[:3])
    sv(f,d)
for f in glob.glob('final/sports_nba_picks__*.json'):
    js=open(f).read()
    if 'texas222' in js or 'Odds API' in js: print('LABEL pick',f,re.findall(r'.{50}(?:texas222|Odds API).{20}',js)[:2])
print('ok', sum(len(v) for v in P.values()), {k:len(v) for k,v in CHANGES.items()})
