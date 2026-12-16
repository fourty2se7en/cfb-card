import json,glob
O='/home/claude/season/nhl/dec12/out/'
def ld(p): return json.load(open(p))
def sv(p,d): json.dump(d,open(p,'w'),indent=1)
D='2026-12-12_'
S={}
S['ANA-BUF_pl_PL1_SA']={'for':"Action Network shows Sharp Action on the Anaheim moneyline even though 73% of tickets and 70% of the money are on Buffalo. Anaheim scores 3.73 goals a game (3.35 on the road), Buffalo is 5-8-0 at home and scores only 2.54 per home game, and Buffalo starts Alex Lyon (4 starts, 0-3-1) in place of Ukko-Pekka Luukkonen. Our model gives Anaheim 56.6% to win outright, so +1.5 needs only a one goal loss or better.",
 'against':"The -209 price needs a 67.6% cover rate. Anaheim allows 3.82 goals per road game and starts Ville Husso (.858) per Daily Faceoff; RotoWire expects Lukas Dostal, and Buffalo's goalie is also not settled (RotoWire expects Luukkonen)."}
S['ANA-BUF_total_TOT2_3']={'for':"The money leans Over (57% of tickets but 68% of the money) and the last five games of these teams averaged 7.2 goals; the contrarian totals rule takes the Under against that lean, which has lost all season. Buffalo scores only 2.54 goals per home game, and at +120 the Under needs just 45.5%.",
 'against':"Our model projects 6.42 goals, right on the 6.5 total. Both teams start backups (Husso .858 and Lyon .897 per Daily Faceoff), Anaheim allows 3.82 per road game and scores 4.12 per home game, and the goalie choices for both teams are not settled."}
S['EDM-OTT_total_TOT2_2']={'for':"The totals signals lean Under (the last five games averaged 5.4 goals and the two starters average a .895 card save percentage); the contrarian totals rule takes the Over against that lean. Edmonton scores 4.06 goals per road game, the best road offense on the slate, and Ottawa scores 3.53 per home game. Our model projects 6.08 goals against a total of 6.",
 'against':"Linus Ullmark (.930, 1.69 GAA) and Devon Levi (.902) are both No. 1 starters, Edmonton allows only 2.39 per road game and Ottawa 2.76 per home game. 59% of tickets are on the Over with no sharp signal either way."}
S['EDM-OTT_p1_P1O']={'for':"The 1P Over 1.5 follows the contrarian total Over in this game. Edmonton scores 4.06 per road game and Ottawa 3.53 per home game, and the model total of 6.08 sits above the 6 line.",
 'against':"Ullmark (.930) and Levi (.902) start, the -125 price needs 55.6%, and the last five games of these teams averaged only 5.4 goals."}
S['FLA-DET_ml_ML1_3']={'for':"Florida leads the moneyline signals by 4 points, and 93% of tickets and 99% of the money are on the Panthers. Detroit plays the second night of a back to back (lost 5-4 in overtime to the Rangers Friday), is 2-7-1 in its last 10 and 5-10-2 at home, and starts John Gibson (.861). Florida is 7-3-0 in its last 10 and starts Jacob Markstrom (.904); our blended win chance for the Panthers is 63.7% (Sportradar 63.2%).",
 'against':"The -199 price needs 66.6%, above both our model and Sportradar. Florida scores only 2.79 goals per road game, and the total moved up from 5.5 to 6 since the open."}
S['NSH-SEA_ml_NHL_BACKUP_G_ML']={'for':"Seattle starts Philipp Grubauer (12 starts, .894) rather than Joey Daccord, the No. 1 by starts (.874); the backup goalie rule backs the team with the backup, and here the backup has the better save percentage. At +132 the price needs 43.1%, and our model gives Seattle 49.2%. Seattle is 9-7-1 at home.",
 'against':"85% of tickets and 94% of the money are on Nashville, with PRO Systems on the Predators. Nashville starts Juuse Saros (.913), won 5-1 at Vancouver Thursday, and Seattle allows 30.2 shots a game and lost 6-3 to Washington Thursday."}
S['NSH-SEA_total_TOT2_3']={'for':"Action Network shows Big Money on the Over, with 90% of the money on only 55% of tickets, and the last five games of these teams averaged 7.9 goals; the contrarian totals rule takes the Under against that lean. Saros (.913) and Grubauer (.894) give the game better goaltending than either team's season average.",
 'against':"Our model projects 6.42 goals, near the 6.5 total, and Seattle allows 30.2 shots and 3.63 goals per game. Big Money is on the Over."}
S['PIT-TBL_pl_PL1_SA']={'for':"Action Network shows Sharp Action on the Pittsburgh moneyline while 86% of tickets are on Tampa Bay. Tampa Bay is without Nikita Kucherov and Brandon Hagel (0.31 goals per game in our model) and is 4-5-1 in its last 10, including a 5-1 home loss to Boston Thursday. Pittsburgh at +1.5 needs only a one goal loss or better.",
 'against':"The -198 price needs 66.4%. Pittsburgh is 5-10-1 on the road and allows 3.44 per road game, Tampa Bay is 10-5-1 at home with Andrei Vasilevskiy, and our model has the Lightning at 57.4%. Pittsburgh's goalie is not settled: Daily Faceoff lists Arturs Silovs, RotoWire expects Sergei Murashov."}
S['PIT-TBL_total_TOT2_3']={'for':"The totals signals lean Under (Sharp Action on the Under, our model at 5.51 and the last five games averaging 5.2 goals); the contrarian totals rule takes the Over against that lean, which has lost all season. 90% of the money is on the Over, and Pittsburgh allows 3.53 goals a game.",
 'against':"Sharp Action is on the Under, our model projects only 5.51 goals against a 6 total, and Tampa Bay without Kucherov and Hagel scores 3.00 per home game."}
S['PIT-TBL_p1_P1O']={'for':"The 1P Over 1.5 follows the contrarian total Over in this game, and 90% of the full game total money is on the Over. Pittsburgh allows 3.53 goals a game and starts Silovs (.879) per Daily Faceoff.",
 'against':"Sharp Action is on the full game Under and our model projects 5.51 goals; the -135 price needs 57.4%."}
S['STL-DAL_pl_PL1_SA']={'for':"Action Network shows Sharp Action on the St. Louis moneyline while 88% of tickets are on Dallas. Joel Hofer (.922, 2.26 GAA) starts for St. Louis, and Dallas scores only 2.82 goals per home game, so a one goal game is likely: our model projects 5.41 total goals.",
 'against':"The -167 price needs 62.5%. Dallas is 7-3-0 in its last 10 with Jake Oettinger (.913, 2.01 GAA), St. Louis is 5-7-2 on the road, and Robert Thomas is day to day. Our model has Dallas at 57.8%."}
S['UTA-CHI_pl_PL1_SA']={'for':"Action Network shows Sharp Action on the Chicago moneyline while 90% of tickets and 98% of the money are on Utah. Utah is without Mikhail Sergachev and is 8-10-1 on the road, allowing 4.00 goals per road game; Chicago is 8-7-1 at home. Chicago +1.5 needs only a one goal loss or better.",
 'against':"Chicago has lost five straight, is without Patrick Kane and Connor Bedard, and scores 2.48 goals a game on 22.6 shots. Our model has Utah at 56.6% and PRO Systems are on the Mammoth."}
S['WPG-MIN_ml_ML1_3']={'for':"Minnesota leads the moneyline signals by 5 points: 87% of tickets and 95% of the money are on the Wild. Jesper Wallstedt (27 starts, .910, Confirmed) starts against Nico Daws (8 starts, .915) per Daily Faceoff. Minnesota is 21-7-6 and allows 2.62 goals a game; our blended win chance for the Wild is 64.4% (Sportradar 64.3%).",
 'against':"The -200 price needs 66.7%, just above both our model and Sportradar. Minnesota lost 7-4 at Columbus Thursday and is without Jonas Brodin and Nick Foligno; Big Money is on Winnipeg's puck line +1.5."}
S['WPG-MIN_total_TOT2_2']={'for':"The totals signals lean Under (Sharp Action on the Under and strong goaltending); the contrarian totals rule takes the Over against that lean. The last five games of these teams averaged 7.4 goals, 73% of the money is on the Over, and Winnipeg allows 3.53 goals per road game.",
 'against':"Sharp Action is on the Under, our model projects 6.30 goals against the 6.5 total, and Wallstedt (.910) starts for Minnesota, which allows 2.62 goals a game."}
S['WPG-MIN_p1_P1O']={'for':"The 1P Over 1.5 follows the contrarian total Over in this game. These teams' last five games averaged 7.4 goals and Winnipeg allows 3.53 per road game.",
 'against':"Sharp Action is on the full game Under, our model projects 6.30 goals, and the -139 price needs 58.2%."}
S['WSH-COL_ml_NHL_BACKUP_G_ML']={'for':"Colorado starts Ilya Nabokov (2 starts, .886) with Mackenzie Blackwood (ankle) and Scott Wedgewood out; the backup goalie rule backs the team with the backup. Colorado is 10-1-2 at home, scores 4.77 goals per home game, is 8-2-0 in its last 10 and had three days off; our model gives the Avalanche 57.7%, just short of the 58.0% the -138 price needs.",
 'against':"The price needs more than our win chance. Action Network shows Sharp Action on Washington and 88% of tickets are on Colorado. Colorado is without Nathan MacKinnon (0.21 goals per game in our model), Washington scores 3.85 per road game and won 6-3 at Seattle Thursday."}
S['WSH-COL_total_TOT2_2']={'for':"The totals signals lean Over (our model at 7.01 and weak goaltending, both starters at .883); the contrarian totals rule takes the Under against that lean, which has lost all season. Colorado allows only 2.23 goals per home game and is without MacKinnon, and Washington's Jakob Chychrun is out. At +105 the Under needs 48.8%.",
 'against':"Our model projects 7.01 goals against a 6.5 total: Colorado scores 4.77 per home game and Washington 3.85 per road game, and Nabokov has two NHL starts."}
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
