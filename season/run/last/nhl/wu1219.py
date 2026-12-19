import json,glob
O='/home/claude/season/nhl/dec19/out/'
def ld(p): return json.load(open(p))
def sv(p,d): json.dump(d,open(p,'w'),indent=1)
D='2026-12-19_'
S={}
A={}
P1="The 1P Over 1.5 rule rides with the full game Contrarian Total whenever that rule takes the Over, and its Solid tier is on. "
S['CGY-FLA_p1_P1O']={'for':P1+"Calgary allows 3.58 goals a game and 3.30 on the road, and Devin Cooley (.898) or Dustin Wolf (.880) starts against a Florida team scoring 3.29 a game. The last five games of these teams averaged 6.9 goals.",
 'against':"At -130 the first period Over needs 56.5%. Calgary scores only 2.20 goals a game on the road, Jacob Markstrom (.903) is confirmed for Florida, and Action Network shows Sharp Action on the full game Under."}
S['CGY-FLA_total_TOT1_DIV']={'for':"Calgary (Pacific) at Florida (Atlantic) is a cross division game the Division Over, One rule fires on, and its Lean tier is on. Calgary allows 3.58 goals a game, Florida scores 3.92 a game at home, and the two teams' last five games averaged 6.9 goals.",
 'against':"Action Network shows Sharp Action on the Under while 91% of tickets sit on the Over. Our model projects 5.84 goals against a total of 6, and Calgary scores only 2.20 a game on the road. Calgary's starter is not settled: Daily Faceoff lists Devin Cooley (.898), RotoWire expects Dustin Wolf (.880)."}
S['LAK-CBJ_p1_P1O']={'for':P1+"Columbus allows 3.44 goals a game at home, Jet Greaves (.890) starts for the Blue Jackets, and the last five games of these teams averaged 6.7 goals. Our model projects 5.7 goals against a total of 5.5.",
 'against':"At -118 the first period Over needs 54.1%. Action Network shows Sharp Action on the full game Under, Anton Forsberg (.906) starts for Los Angeles with Darcy Kuemper on injured reserve, and Columbus scores only 2.64 goals a game."}
S['MTL-MIN_total_MODEL_ONLY_TOTAL']={'for':"Our model projects 5.27 goals against a total of 6, a 56.9% Under chance against the 53.5% the -115 price needs, and the Model Only Total Strong tier is on. Action Network shows Sharp Action on the Under while 84% of tickets are on the Over. Both starters are strong: Jacob Fowler (.907) for Montreal and Jesper Wallstedt (.910, 20-5-5) for Minnesota, which allows only 2.54 goals a game. Both teams played last night, and Minnesota is still without Kirill Kaprizov (52 points in 34 games).",
 'against':"Minnesota scores 3.49 goals a game, and both teams are on the second night of a back to back, which can tire defenses late. 89% of the total money is on the Over, and the 1P Over 1.5 card pick in this game points the other way (flagged as a contradiction)."}
S['SJS-VAN_ml_ML1_3']={'for':"San Jose leads the moneyline signals by 4 points: a PRO System on the Sharks, a 58.2% blended win chance, the goalie edge (Yaroslav Askarov .887 against Leevi Merilainen .876) and Vancouver's home record (2-14-0). Vancouver is 7-28-2, 1-8-1 in its last 10, allows 4.38 goals a game and plays without Jake DeBrusk; Elias Pettersson left Thursday's game hurt and is day to day.",
 'against':"At -163 the price needs 62.0% and our blended chance is 58.2%. San Jose is only 7-11-2 on the road and allows 4.45 goals a game away from home, and 95% of tickets are on the Sharks, a public side."}
S['STL-WSH_pl_PL1_SA']={'for':"Action Network shows Sharp Action on St. Louis' moneyline while 87% of tickets are on Washington, so the Sharp Puck Line Only rule takes the Blues +1.5 (Lean tier on). Joel Hofer (.918, 14-9-3) has the goalie edge over Logan Thompson (.890), and St. Louis scores 3.28 goals a game. Washington is without Boone Jenner (fractured finger) and Jakob Chychrun.",
 'against':"At -167 the puck line needs 62.5% and our cover chance is 60.9%. Washington is 7-3-0 in its last 10 and scores 3.62 a game, St. Louis is 6-8-2 on the road, and our blended win chance has the Capitals at 60.8%. Hofer is not confirmed yet (Daily Faceoff unconfirmed, RotoWire expected)."}
S['TBL-TOR_p1_P1O']={'for':P1+"Dennis Hildeby (.870) is confirmed for Tampa Bay with Andrei Vasilevskiy day to day, and Tampa Bay's road games average 6.88 goals (3.44 for and against).",
 'against':"At -128 the first period Over needs 56.1%. Our model projects 5.73 goals against 6, Toronto scores only 2.50 a game at home, and Anthony Stolarz (.909) is the likely Toronto starter. Tampa Bay is without Brandon Hagel."}
S['UTA-EDM_p1_P1O']={'for':P1+"Edmonton scores 3.65 goals a game and Utah 3.33 on the road, and our model projects 6.5 goals for the full game.",
 'against':"At -135 the first period Over needs 57.4%. Utah's last five games averaged only 4.5 goals, and Tristan Jarry (.911) is confirmed for Edmonton."}
S['UTA-EDM_pl_PL1_SA']={'for':"Action Network shows Sharp Action on Utah's moneyline while 87% of tickets and 96% of the money are on Edmonton, so the Sharp Puck Line Only rule takes Utah +1.5 (Lean tier on). Utah is 20-13-4 and 6-3-1 in its last 10, and the moneyline is close to even (Edmonton -120), so a one goal loss still cashes. Sportradar gives Utah a 47.4% win chance.",
 'against':"At -245 the puck line needs 71.0% and our cover chance is 66.0%. 72% of the puck line money is on Edmonton on 55% of tickets. Edmonton is 25-8-4, 8-2-0 in its last 10, allows only 2.73 goals a game, and Tristan Jarry (.911) is confirmed; Karel Vejmelka (.889) is likely for Utah."}
S['UTA-EDM_total_TOT1_DIV']={'for':"Utah (Central) at Edmonton (Pacific) is a cross division game the Division Over, One rule fires on, and its Lean tier is on. Edmonton scores 3.65 goals a game, Utah allows 3.76 on the road, and the total moved up from 6 at the open to 6.5. Our model projects 6.51 goals, and the Over pays +105.",
 'against':"84% of tickets are on the Over, a public side, and Utah's last five games averaged only 4.5 goals. Edmonton allows only 2.35 goals a game on the road and Tristan Jarry (.911) is confirmed."}
S={D+k:v for k,v in S.items()}
n=0
for d,s in S.items():
    p=O+f'sports__nhl__picks__{d}.json'; x=ld(p); assert not x.get('shadow'),d; x['summary']=s; sv(p,x); n+=1
for f in glob.glob(O+'sports__nhl__games__*.json'):
    g=ld(f); k=f.split('2026-12-19_')[1][:-5]
    for slot,v in (g.get('picks') or {}).items():
        if isinstance(v,dict) and v.get('doc_id') in S: v['summary']=S[v['doc_id']]
        if isinstance(v,dict) and (k,slot) in A: v['analysis']=A[(k,slot)]
    sv(f,g)
print('ok',n)
