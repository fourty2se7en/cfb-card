import json,glob
O='/home/claude/season/nhl/dec14/out/'
def ld(p): return json.load(open(p))
def sv(p,d): json.dump(d,open(p,'w'),indent=1)
D='2026-12-14_'
S={}
S['BUF-OTT_total_TOT2_3']={'for':"The totals signals lean Under by 3 points, led by Sharp Action on the Under, and the contrarian totals rule takes the Over against that lean, which has lost all season when followed. The money disagrees with the sharp read: 73% of the total money is on the Over, and the number rose from 5.5 at Action Network's open to 6. Buffalo starts backup Colten Ellis (.876) in place of Ukko-Pekka Luukkonen, and the Sabres allow 3.34 goals a game with a 72.4% penalty kill, the worst on tonight's slate. Buffalo scores 3.56 per road game. At -109 the Over needs 52.2%.",
 'against':"Our model projects 6.01 goals (Ottawa 3.32, Buffalo 2.57), right on the 6 and gives the Over 39.5% to win outright with a push likely. Linus Ullmark has a .932 save percentage and a 1.66 GAA for Ottawa, and the Senators allow 2.67 goals per home game. Sharp Action is on the Under."}
S['BUF-OTT_p1_P1O']={'for':"The 1P Over 1.5 rides with the contrarian full game Over in this game, the pairing that went 123-74 at the 1st period close this season. Buffalo scores 0.97 first period goals a game and allows 1.09, the most allowed among tonight's early teams, and backup Colten Ellis (.876) starts for the Sabres.",
 'against':"The -130 price needs 56.5%. Ottawa allows only 0.63 first period goals a game and scores 0.74, and Ullmark (.932) is the best goalie on the slate. Our full game projection of 6.01 goals sits right on the total."}
S['EDM-MTL_ml_ML1_3']={'for':"Sharp Action is on Edmonton and the bigger bets agree: 61% of tickets but 82% of the money is on the Oilers, so they lead the moneyline signals by 5 points. Edmonton is 24-7-4, 15-2-2 on the road (3.89 goals for and 2.26 against per road game) and has won seven straight, with Connor McDavid (74 points) and Leon Draisaitl (59) and a 30.1% power play. Montreal is 2-6-2 in its last 10 and 6-8-4 at home, allowing 3.39 goals per home game, with Kaiden Guhle and Chris Kreider on injured reserve. Our model gives Edmonton 62.9% (blended 51.8% with the market), above the 51.2% that -105 needs.",
 'against':"The price moved toward Montreal from Action Network's opener (Edmonton -125 to -105) even with the money on the Oilers, and Sportradar has Montreal at 50.8%. Jacob Fowler (.907, 21 starts) matches Devon Levi's .907 in goal, and Montreal has home ice."}
S['EDM-MTL_total_TOT2_2']={'for':"The totals signals lean Under by 2 points (recent scoring and the two goalies' .907 save percentages), and the contrarian totals rule takes the Over against that lean, which has lost all season when followed. 67% of tickets and 69% of the money are on the Over. Edmonton scores 3.69 a game with a 30.1% power play, and Montreal allows 3.39 per home game; three of Montreal's last five games had 7 or more goals. At -115 the Over needs 53.5%.",
 'against':"Our model projects 5.86 goals (Edmonton 3.25, Montreal 2.49), under the 6, and gives the Over 37.1%. The total fell from 6.5 at Action Network's open to 6, Edmonton allows only 2.26 goals per road game, and Montreal has scored 2.0 a game over its last 10."}
S['EDM-MTL_p1_P1O']={'for':"The 1P Over 1.5 rides with the contrarian full game Over in this game, the pairing that went 123-74 at the 1st period close this season. Montreal scores 1.00 first period goals a game and Edmonton 0.97, and the Oilers' power play (30.1%) is the best on the slate.",
 'against':"The -127 price needs 55.9%. Edmonton allows only 0.51 first period goals a game, the fewest of tonight's teams, and our full game projection of 5.86 goals is under the 6."}
S['UTA-COL_total_TOT2_3']={'for':"The totals signals lean Over by 3 points (Big Money on the Over, 37% of the money against only 6% of tickets), and the contrarian totals rule takes the Under against that lean, which has lost all season when followed. Colorado plays without Nathan MacKinnon (30 points in 20 games, our model takes 0.21 goals a game off the Avalanche) and Utah without Mikhail Sergachev (0.10 off), and Colorado allows only 2.21 goals per home game. At -103 the Under needs 50.7%.",
 'against':"Our model projects 6.65 goals (Colorado 3.69, Utah 2.84), over the 6.5, and Colorado scores 4.43 per home game. Utah starts Karel Vejmelka (.882) and Colorado starts a backup with Mackenzie Blackwood out (Daily Faceoff lists Ilya Nabokov, RotoWire expects Scott Wedgewood). Big Money is on the Over."}
S={D+k:v for k,v in S.items()}
n=0
for d,s in S.items():
    p=O+f'sports__nhl__picks__{d}.json'; x=ld(p); assert not x.get('shadow'),d; x['summary']=s; sv(p,x); n+=1
for f in glob.glob(O+'sports__nhl__games__*.json'):
    g=ld(f)
    for slot,v in (g.get('picks') or {}).items():
        if isinstance(v,dict) and v.get('doc_id') in S: v['summary']=S[v['doc_id']]
    sv(f,g)
print('ok',n)
