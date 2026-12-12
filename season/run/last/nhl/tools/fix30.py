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
S={'OTT-NSH_pl_PL1_SA': {'for': 'Sharp Action is lit on the Ottawa moneyline, which triggers the rule, and 59% of the puck line money sits on Ottawa with 47% of the tickets. Ottawa starts Linus Ullmark (13-2-0, .933, 1.66 GAA), the best save % on the slate, and is 17-8-3 overall. Ottawa lost 3-2 at Carolina on Saturday and is rested; Nashville won 3-2 at Detroit the same night. Our blended win chance for Ottawa is 55.6% and Sportradar has Ottawa at 55.9%.', 'against': 'Nashville is 7-3-3 at home and 7-2-1 in its last 10, with Juuse Saros (.914) in goal. Ottawa needs a two goal win: our cover chance is 33.0% against the 35.1% that +185 needs, and the total fell from 6.5 to 5.5 with Sharp Action on the Under, which points to a tight game.'}, 'CBJ-PIT_pl_PL1_SA': {'for': 'Sharp Action is lit on the Pittsburgh moneyline, which triggers the rule, and Sharp Action is also on the Under. Pittsburgh won 6-3 at Buffalo Friday and beat Toronto 3-2 Saturday; Columbus is 2-7-1 in its last 10 and 3-7-0 on the road, scoring 2.40 per road game. Columbus coach Rick Bowness is away from the team again after a health setback (ESPN). Our cover chance of 33.3% is just above the 32.3% that +210 needs.', 'against': 'Columbus starts Cam Talbot (confirmed, .907) against Pittsburgh backup Sergei Murashov (.889), a goalie edge for Columbus. Pittsburgh is only 5-6-1 at home and allows 3.42 per home game, and a two goal win is a big ask in a game our model projects at 5.5 goals.'}, 'CBJ-PIT_ml_ML1_3': {'for': "Pittsburgh leads the moneyline signals by 4 points: Sharp Action on Pittsburgh's moneyline, our projection (53.0% blended win chance), home ice and a bounce back profile (.598 points last season, .385 now). Pittsburgh has won two straight, 6-3 at Buffalo and 3-2 over Toronto. Columbus is 2-7-1 in its last 10, 3-7-0 on the road, and plays without coach Rick Bowness (health setback, ESPN) and defenseman Denton Mateychuk (concussion).", 'against': 'Columbus starts Cam Talbot (confirmed, .907) while Pittsburgh starts backup Sergei Murashov (.889) instead of Silovs. Pittsburgh is 9-15-2 and allows 3.42 per home game. Our 53.0% win chance is just short of the 53.5% that -115 needs.'}, 'CBJ-PIT_total_TOT2_3': {'for': 'The totals signals lean Under (Sharp Action on the Under, our 5.50 goal projection, recent games near 5.6 goals), and the contrarian totals rule takes the Over because following that lean has lost all season. Both defenses leak: Columbus allows 3.40 per road game and Pittsburgh 3.42 per home game, and Pittsburgh scored 9 goals in its last two games. Pittsburgh starts backup Murashov (.889).', 'against': 'Sharp Action is on the Under and our model projects only 5.50 goals against 6.5. Columbus scores 2.40 per road game and starts Cam Talbot (.907). At +105 the Over needs 48.8% and our model gives it 31.4%.'}, 'CAR-NYR_total_TOT2_3': {'for': 'The totals signals lean Under by 3+ points (Sharp Action on the Under, 82% of tickets on the Over to fade, our 5.98 goal projection, last 5 games averaging 5.1 goals), and the contrarian totals rule takes the Over because following that lean has lost all season. Carolina scores 4.08 goals a game (106 in 26) and both teams start backups: Brandon Bussi for Carolina instead of Kochetkov, and Joonas Korpisalo for the Rangers with Igor Shesterkin on injured reserve.', 'against': 'Sharp Action is on the Under. Carolina allows only 2.23 goals a game, the Rangers won 1-0 over Calgary Saturday, and Korpisalo has a .930 save %. Our model projects 5.98 goals against 6.5, and at +114 the Over needs 46.7% while our model gives it 39.0%.'}, 'PHI-TOR_pl_PL1_SA': {'for': "Sharp Action is lit on the Philadelphia moneyline, which triggers the rule, even with 73% of tickets and 85% of the money on Toronto. Toronto is 4-10-2 at home and 2-6-2 in its last 10, scoring 2.44 per home game, and is without Chris Tanev and Max Domi. Philadelphia is 6-3-1 in its last 10 and was a .598 points team last season to Toronto's .476.", 'against': "The puck line money (86%) is on Toronto with Big Money lit on the Toronto puck line. Toronto starts Anthony Stolarz (.907) and the Flyers' goalie is not confirmed (Daily Faceoff lists Woll, .889; RotoWire expects Vladar, .878). Our cover chance is 66.1%, short of the 69.2% that -225 needs."}, 'CHI-WPG_pl_PL1_SA': {'for': 'Sharp Action is lit on the Chicago moneyline, which triggers the rule, and Big Money is on the Chicago puck line with 63% of the money on 37% of tickets. Chicago is 7-2-1 in its last 10 and beat Minnesota 3-2 on Sunday. Winnipeg is only 7-5-2 at home and plays without Dylan DeMelo, with Josh Morrissey day to day.', 'against': 'Chicago is on the second night of a back to back, starts Drew Commesso (1 NHL start) instead of Spencer Knight, and is without Connor Bedard and Patrick Kane (36 points between them), about 0.23 goals a game in our model. Chicago allows 4.42 per road game. Our cover chance is 47.8%, short of the 50.5% that -102 needs.'}, 'CHI-WPG_ml_NHL_BACKUP_G_ML': {'for': 'The rule backs the team starting its backup against a No. 1 goalie: Chicago starts Drew Commesso (1 start) instead of Spencer Knight, against Winnipeg No. 1 Stuart Skinner (19 starts, .891, confirmed). Sharp Action is on the Chicago moneyline while 88% of tickets and 89% of the money are on Winnipeg, and the line moved from +250 to +230. Chicago is 7-2-1 in its last 10.', 'against': "Chicago is on the second night of a back to back and is without Bedard and Kane. Chicago is 3-8-1 on the road and allows 4.42 per road game. Winnipeg's home/road split edge (.542 vs .386) and our 71.8% blended win chance for Winnipeg leave Chicago at 25.2%, short of the 30.3% that +230 needs."}}
WHY={'OTT-NSH': 'Moneyline moved from Ottawa -135 to -142 with Sharp Action on Ottawa; Ottawa expects Linus Ullmark (.933) in goal. The total went from 6.5 (Under -135) to 5.5 with Sharp Action on the Under; no injury or lineup news found, market driven.', 'CAR-NYR': 'No moneyline move (Carolina -205) with 92% of tickets and 95% of the money on Carolina. The Rangers start Joonas Korpisalo with Igor Shesterkin on injured reserve; Sharp Action is on the Under 6.5.', 'CBJ-PIT': 'Moneyline moved from Columbus -108 to -105, then Sharp Action came in on Pittsburgh. Columbus coach Rick Bowness is away again after a health setback and Denton Mateychuk is out (concussion), ESPN.', 'PHI-TOR': "Moneyline moved from Philadelphia +110 to +114 with 85% of the money on Toronto, while Sharp Action is lit on Philadelphia. Philadelphia's goalie is unconfirmed (Woll or Vladar).", 'CHI-WPG': 'Moneyline moved from Chicago +250 to +230 with Sharp Action on Chicago against 89% of the money on Winnipeg. Chicago played Sunday and starts Drew Commesso; Bedard and Kane are on injured reserve.', 'MTL-UTA': 'Moneyline moved from Montreal -102 to -110 with Big Money on Montreal (90% of the money on 59% of tickets). Montreal confirmed Jacob Fowler (.911); Utah is without Nick Schmaltz.'}
DEMOTE={'2026-11-30_OTT-NSH_ml_ML1_2','2026-11-30_MTL-UTA_ml_ML1_2'}
PROMOTE=set()
card={}
for f in sorted(glob.glob(H+'sports_nhl_picks__2026-11-30_*.json')):
    x=fixls(ld(f)); x['line_source']=LS; x['logged_at']='2026-11-30 ~9:55 AM Phoenix'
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
assert len(card)==8, len(card)
for f in sorted(glob.glob(H+'sports_nhl_games__2026-11-30_*.json')):
    g=fixls(ld(f)); k=os.path.basename(f).split('2026-11-30_')[1][:-5]
    L=g['lines']; L['book']=LS; L['line_source']=LS; L['read_at']='9:20 AM (latest), 7:13 AM (open)'; L.pop('periods',None)
    nb=ld(NB+f'2026-11-30_{k}.json'); g['news']=nb.get('news') or []
    mw=dict(nb.get('move_why') or {}); mw['spread']=WHY[k]
    if k!='OTT-NSH': mw.pop('total',None)
    g['move_why']=mw
    rn=g.get('rules_note') or ''
    if 'Credit pause' not in rn: g['rules_note']=rn+' Credit pause: no period lines or team totals, so first period and team total rules log nothing.'
    g['source_read']='Read Nov 30: ESPN DraftKings (credit pause, one book) (open 7:13 AM, latest 9:20 AM), Action Network splits, sharp report and expert picks about 9:30 to 9:40 AM (Chrome), Daily Faceoff and RotoWire goalies about 9:40 AM, ESPN injury report and NHL API pulls (GitHub)'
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
