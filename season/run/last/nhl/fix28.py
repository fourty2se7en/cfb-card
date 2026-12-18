import json,glob,os
H='/home/claude/season/nhl/nov30/hub/'; NB='/home/claude/season/nhl/nov30/nb_out/'; D='2026-11-30'
def ld(p): return json.load(open(p))
def sv(p,d): json.dump(d,open(p,'w'),indent=1)
M=json.load(open('/tmp/hub/meta/nhl.json')); M=M.get('data',M); MR={r['key']:r for r in M['rules']}
LS='ESPN DraftKings (credit pause, one book)'
def fixls(o):
    if isinstance(o,dict): return {k:fixls(v) for k,v in o.items()}
    if isinstance(o,list): return [fixls(v) for v in o]
    if isinstance(o,str): return o.replace('The Odds API median of books',LS).replace('texas222 no-vig','DraftKings no-vig')
    return o
S={
'ANA-LAK_ml_NHL_BACKUP_G_ML':{'for':"The rule backs the team starting its backup against a No. 1 goalie: Los Angeles is expected to start Anton Forsberg (8 starts, .901) instead of Kuemper (.891), against Anaheim No. 1 Lukas Dostal (confirmed, 13 starts, .857). Anaheim is without Leo Carlsson (29 points in 24 games, injured reserve), about 0.16 goals a game in our model, and is 3-7-0 in its last 10 while allowing 3.64 per road game. Los Angeles is at home and beat Anaheim 5-3 yesterday.",
 'against':"Sharp Action and Big Money are on the Anaheim moneyline, with 72% of the money on 35% of tickets. Los Angeles is 2-8-0 at home, scoring 2.40 and allowing 3.60 per home game, and Forsberg is 0-7-1 in his starts. Our blended win chance for Los Angeles is 51.4%, short of the 58.7% that -142 needs."},
'EDM-SEA_ml_NHL_BACKUP_G_ML':{'for':"The rule backs the team starting its backup against a No. 1 goalie: Seattle is expected to start Joey Daccord (11 starts, .881) instead of Grubauer, against Edmonton No. 1 Devon Levi (14 starts, .892). Sharp Action is on the Seattle moneyline even with 92% of tickets and 96% of the money on Edmonton. Seattle beat Edmonton 4-2 in Edmonton last night, is 7-5-0 at home, and Edmonton is without Zach Hyman (out).",
 'against':"Edmonton is 17-7-4 and 10-2-2 on the road, scoring 4.14 and allowing 2.64 per road game, with PRO Systems on its moneyline. Edmonton was a .567 points team last season to Seattle's .482. Our model gives Seattle 39.2%, short of the 41.3% that +142 needs."},
'EDM-SEA_pl_PL1_SA':{'for':"Sharp Action is lit on the Seattle moneyline against 92% of tickets and 96% of the money on Edmonton, and the rule takes Seattle's puck line. Seattle won 4-2 in Edmonton last night, is 7-5-0 at home and allows 3.08 per home game. Edmonton is without Zach Hyman (out).",
 'against':"Our cover chance for Seattle +1.5 is 60.4%, short of the 63.6% that -175 needs. Edmonton is 10-2-2 on the road, scoring 4.14 per road game, with PRO Systems on its moneyline and a 60.6% blended win chance. Seattle starts Daccord (.881) rather than No. 1 Grubauer."},
'NSH-DET_total_TOT2_2':{'for':"The totals signals lean Under (Big Money on the Under, 84% of tickets on the Over to fade, 42% of the money on 16% of Under tickets, and the total dropped from 6.5 to 5.5), and the contrarian totals rule takes the Over because following that lean has lost all season. Sharp Action is on the Over, and our model projects 5.84 goals against 5.5. Nashville starts backup Justus Annunen (.864) instead of Saros.",
 'against':"Big Money is on the Under and the total fell a full goal from the open. Detroit's Daniil Tarasov has a .930 save % in 9 starts. At -130 the Over needs 56.5% and our model gives it 52.8%."},
'OTT-CAR_ml_NHL_BACKUP_G_ML':{'for':"The rule backs the team starting its backup against a No. 1 goalie: Ottawa is expected to start Samuel Ersson (8 starts, .869) instead of Ullmark, against Carolina No. 1 Pyotr Kochetkov (15 starts, .911). Ottawa is 17-7-3 and 7-1-2 in its last 10, allowing 2.79 per road game, and won 6-2 at Tampa Bay yesterday. The moneyline drifted from +195 to +215.",
 'against':"Carolina is 19-3-3 and 8-1-2 at home, scoring 4.27 and allowing 2.00 per home game. Ottawa is on the second night of a back to back, and 90% of tickets and 83% of the money are on Carolina. Our model gives Ottawa 23.4%, short of the 31.7% that +215 needs."},
'OTT-CAR_total_TOT2_3':{'for':"The totals signals lean Under by 4 points (Sharp Action on the Under, 82% of tickets on the Over to fade, 30% of the money on 18% of Under tickets), and the contrarian totals rule takes the Over because following that lean has lost all season. Carolina scores 4.27 per home game, and Ottawa starts backup Ersson (.869) on the second night of a back to back.",
 'against':"Sharp Action is on the Under. Carolina allows only 2.00 per home game with Kochetkov (.911) expected in goal. Our model projects 6.40 goals, under the 6.5 total."},
'SJS-COL_total_TOT2_2':{'for':"The totals signals lean Under by 2 points (89% of tickets on the Over to fade, and these teams' last 5 games averaged 6.0 goals), and the contrarian totals rule takes the Over because following that lean has lost all season. Our model projects 6.67 goals against 6.5. Both teams start backups: Nedeljkovic (.889) for San Jose and Wedgewood (.883) for Colorado.",
 'against':"Colorado is without Nathan MacKinnon and Martin Necas (59 points between them), which cuts its scoring in our model. At -112 the Over needs 52.8% and our model gives it 50.1%."},
'UTA-DAL_ml_ML1_3':{'for':"Dallas leads the moneyline signals by 5 points: our projection, the goalie edge, Utah's absence of Nick Schmaltz (20 points, injured reserve), home ice and a .683 points record last season. Jake Oettinger (19 starts, .912) faces Utah backup Sebastian Cossa (.880), and 84% of tickets and 91% of the money are on Dallas. Utah allows 3.69 per road game.",
 'against':"Dallas scores only 2.53 per home game and lost 5-3 at St. Louis yesterday; Utah scores 3.38 per road game and won 6-5 in a shootout at Nashville yesterday, so both teams are on back to backs. Our blended win chance of 56.7% is short of the 60.8% that -155 needs."},
'WSH-STL_pl_PL1_SA':{'for':"Sharp Action is lit on the Washington moneyline while 64% of tickets and 80% of the money are on St. Louis, and the rule takes Washington's puck line. St. Louis is without Jimmy Snuggerud (20 points, injured reserve) and starts backup Jordan Binnington (7 starts, .847). Our blended win chance for Washington is 50.9%.",
 'against':"St. Louis is 9-3-1 at home and 7-2-1 in its last 10, scoring 3.85 per home game. Washington is 3-5-0 on the road and 3-7-0 in its last 10 and starts backup Lindgren (.849). Our cover chance is 70.5%, short of the 74.0% that -285 needs."},
}
WHY={'MTL-VGK':"Moneyline moved from Montreal +102 to -102 (Action Network's earlier open was +130). Sharp Action and Big Money are on Montreal with 80% of the money on 40% of tickets; Montreal confirmed Jakub Dobes in goal and Vegas starts Adin Hill instead of Hart.",
 'TBL-FLA':"Moneyline moved from Tampa Bay -112 to -105 with 72% of the money on Florida. Florida starts backup Akira Schmid; market driven, no other news found.",
 'NSH-DET':"No moneyline move (Nashville -108). The total moved from 6.5 to 5.5 with the Under holding 42% of the money on 16% of tickets and Big Money on the Under; both teams start backups (Annunen, Tarasov).",
 'WPG-NJD':"Moneyline moved from Winnipeg +160 to +170. New Jersey confirmed Connor Hellebuyck while Winnipeg starts Nico Daws; market driven.",
 'CGY-NYR':"No moneyline or total move since the open (Rangers -185, total 5.5). The Rangers start Korpisalo with Shesterkin on injured reserve.",
 'TOR-PIT':"Moneyline moved from Toronto +105 to -102. Sharp Action and Big Money are on Toronto with nearly all the money; Toronto confirmed Sergei Bobrovsky and is without Tanev and Roslovic.",
 'OTT-CAR':"Moneyline moved from Ottawa +195 to +215 with 90% of tickets on Carolina. Ottawa played at Tampa Bay yesterday and starts backup Samuel Ersson.",
 'WSH-STL':"Moneyline moved from Washington -108 to -112 with Sharp Action on Washington, while 80% of the money is on St. Louis. St. Louis starts backup Jordan Binnington and is without Snuggerud.",
 'NYI-PHI':"Moneyline moved from the Islanders -112 to -118. The Islanders confirmed Ilya Sorokin; the Flyers' Matvei Michkov missed time for a team matter and is expected back Saturday (news feed).",
 'UTA-DAL':"Moneyline moved from Utah +136 to +130 even with 84% of tickets and 91% of the money on Dallas. Utah starts backup Sebastian Cossa; market driven.",
 'SJS-COL':"Moneyline moved from San Jose +240 to +210 with Sharp Action on San Jose. Colorado is without Nathan MacKinnon and Martin Necas (both out).",
 'ANA-LAK':"Moneyline moved from Anaheim +124 to +120. Sharp Action and Big Money are on Anaheim (72% of the money); Los Angeles starts backup Anton Forsberg.",
 'EDM-SEA':"No moneyline move since the open (Edmonton -170) despite 92% of tickets on Edmonton; Sharp Action is on Seattle, which won in Edmonton last night."}
DEMOTE={'2026-11-30_TBL-FLA_ml_ML1_2','2026-11-30_WSH-STL_ml_ML1_2'}
PROMOTE={'2026-11-30_ANA-LAK_ml_NHL_BACKUP_G_ML'}
card={}
for f in sorted(glob.glob(H+'sports_nhl_picks__2026-11-30_*.json')):
    x=fixls(ld(f)); x['line_source']=LS; x['logged_at']='2026-11-30 ~8:05 AM Phoenix'
    did=os.path.basename(f)[len('sports_nhl_picks__'):-5]; key=did[11:]
    r=MR.get(x.get('rule')); t=x.get('tier')
    if did in DEMOTE:
        x['shadow']=True
        x['conflict']={'reason':f"The {t} tier of {r.get('label')} is off ({r['tiers'][t].get('pending_on')}), so this is a would-be pick.",'with':None,'kept':None}
    if did in PROMOTE:
        x['shadow']=False; x.pop('conflict',None)
    if key in S: x['summary']=S[key]
    if not x.get('shadow'):
        assert r['tiers'][t]['on'], did
        x.pop('conflict',None); card[did]=x
    sv(f,x)
assert len(card)==9, len(card)
for f in sorted(glob.glob(H+'sports_nhl_games__2026-11-30_*.json')):
    g=fixls(ld(f)); k=os.path.basename(f).split('2026-11-30_')[1][:-5]
    L=g['lines']; L['book']=LS; L['line_source']=LS; L['read_at']='7:40 AM (latest), 7:13 AM (open)'; L.pop('periods',None)
    nb=ld(NB+f'2026-11-30_{k}.json'); g['news']=nb.get('news') or []
    mw=dict(nb.get('move_why') or {}); mw['spread']=WHY[k]
    if k!='NSH-DET': mw.pop('total',None)
    g['move_why']=mw
    rn=g.get('rules_note') or ''
    if 'Credit pause' not in rn: g['rules_note']=rn+' Credit pause: no period lines or team totals, so first period and team total rules log nothing.'
    g['source_read']='Read Nov 28: ESPN DraftKings (credit pause, one book) (open 7:13 AM, latest 7:40 AM), Action Network splits, sharp report and expert picks about 7:50 to 8:00 AM (Chrome), Daily Faceoff and RotoWire goalies about 7:55 AM, ESPN injury report and NHL API pulls (GitHub)'
    P=g['picks']
    for slot in ('side','puck_line','total'):
        v=P.get(slot) or {}
        did=v.get('doc_id')
        if did in DEMOTE:
            x=ld(H+f'sports_nhl_picks__{did}.json'); r=MR[x['rule']]
            P[slot]={'none':f"{r.get('label')} picks {x['pick']} at {x['price']:+d}, but its {x['tier']} tier is off ({r['tiers'][x['tier']].get('pending_on')}), so it is a would-be pick.",'analysis':(v.get('summary') or {}).get('for',''),'shadow_doc_id':did}
        elif did in card:
            v['summary']=card[did]['summary']; v['line_source']=LS
    for did,x in card.items():
        if did.startswith(f'2026-11-30_{k}_ml_') and P.get('side',{}).get('doc_id')!=did:
            P['side']=dict(pick=x['pick'],price=x['price'],tier=x['tier'],rule_label=MR[x['rule']].get('label'),doc_id=did,summary=x['summary'],market='Moneyline',line_source=LS)
    sv(f,g)
print('card',len(card)); [print(' ',d_,x['pick'],x['price'],x['rule'],x['tier']) for d_,x in card.items()]
