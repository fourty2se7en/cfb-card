import json,glob,os,copy
H='/home/claude/season/nhl/dec01c/hub/'; NB='/home/claude/season/nhl/dec01c/nb/out/'; D='2026-12-01'; AS='2026-11-30'
OUTD='/home/claude/season/nhl/dec01c/out/'; os.makedirs(OUTD,exist_ok=True)
for f in glob.glob(OUTD+'*.json'): os.remove(f)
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
S={
'BUF-EDM_ml_ML1_3':{'for':"The moneyline signals lead Edmonton by 4: 95% of the money on 85% of tickets, home ice, a goalie edge with Devon Levi (confirmed, .893) against Ukko-Pekka Luukkonen (.878, not confirmed), roster strength and Buffalo missing Zach Benson (23 points). Edmonton is 18-7-4 with the league's best first period margin (1.07 for, 0.48 against) and scores 3.76 a game; Buffalo is 3-6-1 in its last 10. Our model projects 6.75 goals with Edmonton at 59.5%.",
  'against':"Buffalo was a .665 points team last season and plays well on the road (6-4-4, 3.50 goals a game), and Edmonton is only 7-5-2 at home, allowing 3.50 per home game. Our blended win chance of 57.7% is short of the 59.7% that -148 needs, and the Buffalo goalie is not set (RotoWire expects Alex Lyon, .897)."},
'CGY-DET_ml_NHL_BACKUP_G_ML':{'for':"The rule backs the team starting its backup against a No. 1: Detroit starts Daniil Tarasov (confirmed, 9 starts, .930, 1.88 GAA) in place of John Gibson, against Calgary No. 1 Dustin Wolf (.884). Calgary scores 2.13 goals per road game, the fewest of any team on the slate, and was shut out 1-0 in New York Saturday. Our model gives Detroit 66.2% against the 61.8% that -162 needs.",
  'against':"Detroit is 3-7-0 in its last 10 and 5-8-1 at home, scoring 2.65 a game. Sharp Action is lit on the Calgary moneyline, and the line has moved from Detroit -125 at the Action Network open to -162 with 86% of tickets on Detroit."},
'COL-BOS_ml_NHL_BACKUP_G_ML':{'for':"The rule backs the team starting its backup against a No. 1: Daily Faceoff lists Scott Wedgewood (8 starts, .885) for Colorado against Boston No. 1 Jeremy Swayman (.899). Boston placed its top two scorers, David Pastrnak and Elias Lindholm, on injured reserve Monday, which our model counts as 0.26 goals a game. Colorado is 7-1-2 in its last 10 and 16-7-3 overall, scoring 4.08 a game.",
  'against':"Colorado is without Nathan MacKinnon (injured reserve, 30 points in 20 games) and Martin Necas is day to day. Colorado is only 6-6-1 on the road, allowing 3.46 per road game, while Boston is 10-6-0 at home. Our model gives Colorado 48.1% against the 54.1% that -118 needs, and the goalie is not set (RotoWire expects Mackenzie Blackwood)."},
'DAL-SEA_ml_NHL_BACKUP_G_ML':{'for':"The rule backs the team starting its backup against a No. 1: Seattle starts Joey Daccord (.882) with Philipp Grubauer on injured reserve, against Dallas No. 1 Jake Oettinger (.910). Seattle is 7-5-1 at home and our model gives Seattle 42.3% against the 41.3% that +142 needs, after the line moved from Dallas -125 at the Action Network open to -170.",
  'against':"Dallas leads the moneyline signals with 94% of the money, a goalie edge and a .654 points pace, and has allowed only 2.40 per road game. Seattle placed Berkly Catton and Bobby McMann on injured reserve Monday and its penalty kill is 65.7%, the worst on the slate."},
'MIN-ANA_ml_ML1_3':{'for':"The moneyline signals lead Minnesota by 3: PRO Systems on Minnesota, our projection (58.2% blended), a goalie edge with Jesper Wallstedt (.919) against Lukas Dostal (.856), Minnesota's road record (12-4-3, 2.16 allowed per road game) against Anaheim's home record, and Anaheim missing Leo Carlsson (29 points). Anaheim is 2-8-0 in its last 10.",
  'against':"Minnesota plays without Quinn Hughes (34 points, injured reserve), about 0.20 goals a game in our model, and lost 3-2 in Chicago Sunday. Anaheim scores 3.92 per home game with a 33.7% power play. Our 58.2% is short of the 60.8% that -155 needs."},
'VAN-WSH_pl_PL1_SA':{'for':"Sharp Action is lit on the Washington moneyline, which triggers the rule. Vancouver is 6-21-2, 2-10-0 on the road... allowing 4.41 goals a game with a 58.9% penalty kill, and is without Elias Pettersson (injured reserve). The line moved from Washington -244 at the Action Network open to -325.",
  'against':"Washington is only 12-12-0, has lost 6 of its last 10 and placed Jakob Chychrun on injured reserve Monday. A two goal win is needed: our cover chance is 52.4% against the 56.5% that -130 needs. Puck line splits are not posted yet."},
'VAN-WSH_total_TOT2_2':{'for':"The totals signals lean Over by 2 points (both goalies under .885, Vancouver allowing 4.41 a game), and the contrarian totals rule takes the Under because following that lean has lost this season. Washington placed Jakob Chychrun on injured reserve and Vancouver is without Elias Pettersson, which trims both offenses.",
  'against':"Our model projects 6.57 goals, a hair over 6.5, and Vancouver has allowed 4.35 per road game. Logan Thompson (.879) and Leevi Meriläinen (.884) are both below league average. Total splits are not posted yet."},
'VGK-LAK_ml_ML1_3':{'for':"The moneyline signals lead Vegas by 4: PRO Systems on Vegas, 97% of the money on 87% of tickets, our projection (55.0% blended), Vegas's road form (8-3-2) against a Kings team that is 3-8-0 at home, and roster strength. Vegas has the stronger power play (29.2% to 21.6%) and the Kings' penalty kill is 70.1%.",
  'against':"Los Angeles has won three straight and is 5-5-0 in its last 10, and Vegas's goalie is not set: Daily Faceoff lists Adin Hill (.900), RotoWire expects Carter Hart (.887). Mark Stone missed Saturday's game. Our 55.0% is just short of the 55.6% that -125 needs."},
'VGK-LAK_total_TOT2_2':{'for':"Sharp Action is lit on the Over, which gives the totals signals a 2 point lean to the Over, and the contrarian totals rule takes the Under because following that lean has lost this season. Our model projects 6.02 goals, under the 6.5 line, and the Kings score only 2.64 per home game.",
  'against':"Sharp money is on the Over. Vegas scores 3.46 a game with a 29.2% power play and the Kings' penalty kill is 70.1%. At -135 the Under needs 57.4%; our model gives it 60.3%."},
}
S['VAN-WSH_pl_PL1_SA']['for']=S['VAN-WSH_pl_PL1_SA']['for'].replace('2-10-0 on the road... allowing','4-11-2 on the road and allowing')
# 1) pick docs -> decide active (tier on), resolve opposing among active
P={}
for f in sorted(glob.glob(H+'sports_nhl_picks__2026-12-01_*.json')):
    did=os.path.basename(f)[len('sports_nhl_picks__'):-5]; P[did]=fixls(ld(f))
def on(x): r=MR.get(x.get('rule')); return bool(r and r.get('tiers',{}).get(x.get('tier'),{}).get('on'))
def side_team(x):
    pk=x.get('pick','')
    if pk.startswith('Over') or pk.startswith('Under'): return None
    return pk.split(' moneyline')[0].rsplit(' ',1)[0] if ' moneyline' not in pk else pk.split(' moneyline')[0]
active={d for d,x in P.items() if on(x)}
# opposing: within a game, side picks on different teams (active only)
TU={'Strong':3,'Solid':2,'Lean':1}
for g in TIME:
    ids=[d for d in active if d.startswith(f'{D}_{g}_') and ('_ml_' in d or '_pl_' in d)]
    teams={}
    for d in ids:
        t=P[d]['pick'].replace(' moneyline','').rsplit(' ',1)[0] if '_pl_' in d else P[d]['pick'].replace(' moneyline','')
        teams.setdefault(t,[]).append(d)
    assert len(teams)<=1, (g,teams)
card=set()
for d,x in P.items():
    r=MR.get(x.get('rule')); t=x.get('tier')
    if d in active:
        x['shadow']=False; x.pop('conflict',None); card.add(d)
    else:
        x['shadow']=True
        if not x.get('conflict') or 'card already backs' in str(x.get('conflict')) or 'New separate rule' in str(x.get('conflict')):
            x['conflict']={'reason':f"The {t} tier of {(r or {}).get('label',x.get('rule'))} is off ({(r or {}).get('tiers',{}).get(t,{}).get('pending_on')}), so this is a would-be pick.",'with':None,'kept':None}
    x['line_source']=LS
    k=d[11:]
    if k in S: x['summary']=S[k]
print('active',len(card)); [print(' ',d,P[d]['pick'],P[d]['price'],P[d]['rule'],P[d]['tier']) for d in sorted(card)]
# 2) preview docs
PV={}
for d,x in P.items():
    g=d[11:].split('_')[0]
    y=copy.deepcopy(x); y.pop('result',None); y.pop('final',None)
    y.update(as_of=AS, game_id=f'{D}_{g}', game_date=D, time=TIME[g], preview=True, preview_note='Preview built Mon Nov 30 about 9:35 PM Phoenix; never a card pick, never graded. Goalies projected, puck line and total splits not posted yet.')
    if y.get('shadow') is False: y['shadow']=False
    pid=f'{AS}_{d}'; y['doc_id']=pid; PV[pid]=y
    sv(OUTD+f'sports__nhl__preview__{pid}.json',y)
# 3) game docs
WHY={'CGY-DET':'Moneyline moved from Calgary +105 at the Action Network open to +136 (ESPN DraftKings) with 86% of tickets on Detroit, while Sharp Action is lit on Calgary. Detroit confirmed Daniil Tarasov (.930) in goal Monday morning (Daily Faceoff); no other injury news explains it.',
 'FLA-NYI':'Moneyline moved from Florida -125 to -135 with 86% of tickets on Florida, while Sharp Action is lit on the Islanders. The Islanders placed Anthony Duclair on injured reserve Sunday (4 to 6 weeks) and lost Kyle Palmieri (torn ACL) last week (ESPN).',
 'VAN-WSH':'Moneyline moved from Washington -244 to -325 with Sharp Action on Washington. Vancouver is without Elias Pettersson (injured reserve Nov 28) and Filip Chytil (injured reserve Nov 30), and played Sunday in Boston (ESPN injuries feed).',
 'SJS-NJD':'Moneyline moved from San Jose +195 to +215 with 93% of tickets on New Jersey; Jacob Trouba is a game time decision for San Jose (ESPN). No other news found, market driven.',
 'COL-BOS':'Moneyline moved from Colorado -111 to -118 after Boston placed David Pastrnak and Elias Lindholm on injured reserve Monday (ESPN). Colorado is also without Nathan MacKinnon and Martin Necas is day to day.',
 'BUF-EDM':'Moneyline moved from Buffalo +135 to +124 even with 85% of tickets and 95% of the money on Edmonton. Buffalo lists Zach Benson out; no other injury news explains the move, market driven.',
 'DAL-SEA':'Moneyline moved from Dallas -125 to -170 with 92% of tickets on Dallas. Seattle placed Berkly Catton and Bobby McMann on injured reserve Monday (ESPN; CBS Sports) and starts Joey Daccord with Philipp Grubauer on injured reserve.',
 'MIN-ANA':'Moneyline steady (Minnesota -156 to -155) with PRO Systems on Minnesota. Minnesota is without Quinn Hughes; Anaheim is without Leo Carlsson (ESPN).',
 'VGK-LAK':'Moneyline moved from Vegas -132 to -125 even with 97% of the money on Vegas, with PRO Systems on Vegas and Sharp Action on the Over. The Vegas goalie is not set (Adin Hill or Carter Hart); no injury news found.'}
GJ=ld('/home/claude/season/nhl/dec01c/w/goalies_dec01.json')['games']
DKN=ld('/home/claude/season/nhl/dec01c/w/dk_now.json')
for f in sorted(glob.glob(H+'sports_nhl_games__2026-12-01_*.json')):
    g=fixls(ld(f)); k=os.path.basename(f).split('2026-12-01_')[1][:-5]; a,h=k.split('-')
    L=g['lines']; L['book']=LS; L['line_source']=LS; L['read_at']='9:14 PM Nov 30 (preview; ESPN scoreboard pull 04:14 UTC)'; L.pop('periods',None)
    nb=ld(NB+f'2026-12-01_{k}.json'); g['news']=nb.get('news') or []
    mw=dict(nb.get('move_why') or {}); mw['spread']=WHY[k]; mw.pop('total',None); g['move_why']=mw
    rn=g.get('rules_note') or ''
    if 'Credit pause' not in rn: g['rules_note']=rn+' Credit pause: no period lines or team totals, so first period and team total rules log nothing.'
    g['source_read']='Preview read Mon Nov 30: ESPN DraftKings (credit pause, one book) 9:14 PM; Action Network moneyline splits and sharp report about 9:20 PM (Chrome; puck line and total splits not posted yet); Daily Faceoff and RotoWire goalies about 9:22 PM (projected); ESPN injuries feed Nov 30; NHL API team, skater and standings pulls about 9:30 PM (Chrome)'
    g['preview']=True; g['as_of']=AS
    g['goalie_status']={'read_at':'Nov 30 ~9:22 PM Phoenix','away':GJ[k]['away'],'home':GJ[k]['home'],'note':'Projected starters; the close-out confirms them.'}
    dn=DKN[k]
    lh=[x for x in (g.get('line_history') or []) if x.get('as_of')!=AS]
    lh.append(dict(as_of=AS, spread=f"{a if dn['pl'][0]<0 else h} -1.5", total=str(dn['total'][0]), ml_away=f"{dn['ml'][0]:+d}", ml_home=f"{dn['ml'][1]:+d}", source='ESPN DraftKings (credit pause, one book) 9:14 PM Nov 30'))
    g['line_history']=lh
    ph=[x for x in (g.get('pick_history') or []) if x.get('as_of')!=AS]
    for d,x in sorted(P.items()):
        if d.startswith(f'{D}_{k}_'):
            ph.append(dict(as_of=AS, market=('total' if '_total_' in d else 'puck_line' if '_pl_' in d else 'side'), pick=x['pick'], price=x['price'], line=x.get('line'), tier=x['tier'], rule=x['rule'], shadow=bool(x.get('shadow'))))
    g['pick_history']=ph; g.setdefault('changes',[])
    Pk=g['picks']
    for slot,mk in (('side','_ml_'),('puck_line','_pl_'),('total','_total_')):
        act=[d for d in sorted(card) if d.startswith(f'{D}_{k}{mk}') or d.startswith(f'{D}_{k}_{mk.strip("_")}_')]
        act=[d for d in card if d.startswith(f'{D}_{k}_') and mk in d[len(D)+len(k)+1:]+'_' ]
        if act:
            pr={'Strong':3,'Solid':2,'Lean':1}
            d=sorted(act,key=lambda z:-pr[P[z]['tier']])[0]; x=P[d]
            Pk[slot]=dict(pick=x['pick'],price=x['price'],line=x.get('line'),tier=x['tier'],rule=x['rule'],rule_label=MR[x['rule']].get('label'),doc_id=d,preview_doc_id=f'{AS}_{d}',summary=x.get('summary'),market=x.get('market'),line_source=LS,preview=True,as_of=AS)
            if len(act)>1: Pk[slot]['also_rules']=[P[z]['rule'] for z in act if z!=d]
        else:
            v=Pk.get(slot) or {}
            wb=[d for d in P if d.startswith(f'{D}_{k}_') and mk in d[len(D)+len(k)+1:]+'_']
            if v.get('doc_id') in P and v.get('doc_id') not in card or not v.get('none'):
                if wb:
                    x=P[sorted(wb)[0]]; r=MR.get(x['rule'],{})
                    none=f"No active rule tier fits. {r.get('label',x['rule'])} would pick {x['pick']} at {x['price']:+d}, but its {x['tier']} tier is off, so it is a would-be pick. Picks post at the morning close-out."
                    an=(x.get('summary') or {}).get('for','') or v.get('analysis','')
                    Pk[slot]={'none':none,'analysis':an,'shadow_doc_id':sorted(wb)[0],'preview':True,'as_of':AS}
                else:
                    Pk[slot]={'none':(v.get('none') or 'No rule fits this market.')+' Picks post at the morning close-out.','analysis':v.get('analysis',''),'preview':True,'as_of':AS}
            else:
                v['preview']=True; v['as_of']=AS; v['none']=(v.get('none') or '')+(' Picks post at the morning close-out.' if 'close-out' not in (v.get('none') or '') else '')
    sv(OUTD+f'sports__nhl__games__2026-12-01_{k}.json',g)
# standings
st=ld(H+'standings__nhl.json'); sv(OUTD+'standings__nhl.json',fixls(st))
print('preview docs',len(PV),'card-like (active) previews',len(card))
