import json,glob
O='/home/claude/season/nhl/dec13/out/'
def ld(p): return json.load(open(p))
def sv(p,d): json.dump(d,open(p,'w'),indent=1)
D='2026-12-13_'
S={}
S['BOS-CAR_ml_NHL_BACKUP_G_ML']={'for':"The backup goalie rule backs the team starting its backup when the other side starts its No. 1, because the market tends to overprice the No. 1: Boston is expected to start Michael DiPietro (8 starts, 6-2-0, 2.10 GAA, .925) while Carolina starts No. 1 Pyotr Kochetkov (.913). DiPietro has been better than Jeremy Swayman (.890) this season, and Boston allows only 2.75 goals per road game (7-4-1 on the road). At +340 the Bruins need to win just 22.7% of the time.",
 'against':"Carolina is 24-4-3, 8-1-1 in its last 10 and 12-2-2 at home, allowing 2.00 goals per home game and outshooting opponents 34.2 to 22.8 a game. Boston is on the second night of a back to back after a 5-3 home loss to New Jersey and is without David Pastrnak and Elias Lindholm (our model takes 0.24 goals a game off Boston), with Nikita Zadorov moved to injured reserve Saturday. Our model gives Carolina 77% (Sportradar 79%), and Sharp Action plus 91% of the money is on the Hurricanes."}
S['BOS-CAR_total_TOT2_3']={'for':"The totals signals lean Under by 3 points (Sharp Action on the Under), and the contrarian totals rule takes the Over against that lean, a rule that has made money all season while the totals signals followed have lost. 71% of tickets and 63% of the money sit on the Over. Boston's last five games averaged 8.4 total goals, and Carolina scores 4.06 a game, the most in the league among tonight's teams. At -102 the Over needs 50.5%.",
 'against':"Our model projects 6.20 goals (Carolina 3.76, Boston 2.32), short of the 6.5 total, and gives the Over 42.6%. Carolina allows only 2.00 goals per home game, its last five games averaged 5.6 goals, and Boston plays without Pastrnak and Lindholm on the second night of a back to back."}
S['BOS-CAR_p1_P1O']={'for':"The 1P Over 1.5 follows the contrarian total Over in this game (TOT2 Over). Boston averages 1.13 first period goals for and 0.94 against, and Carolina 1.03 for, with Carolina's 34.2 shots a game the most of tonight's teams. DiPietro starts on the second night of a back to back for Boston.",
 'against':"The -148 price needs 59.7%. Carolina allows only 0.58 first period goals a game, the best mark on tonight's slate, and our full game projection of 6.20 goals sits under the 6.5 total."}
S['CBJ-NYR_ml_NHL_BACKUP_G_ML']={'for':"The backup goalie rule backs the team starting its backup when the other side starts its No. 1: Columbus is expected to start Jet Greaves (14 starts, .893) while the Rangers' No. 1 by starts, Dylan Garand (17 starts, .901), is listed by Daily Faceoff. Columbus is 6-3-1 in its last 10, won four of its last five before Saturday, and the Rangers are 3-6-1 in their last 10. At +119 the Blue Jackets need 45.7%.",
 'against':"Columbus is on the second night of a back to back after a 5-2 home loss to Montreal, and the Rangers are 11-5-1 at home, scoring 3.53 per home game. Our model gives the Rangers 57% (Sportradar 55.6%), and 78% of tickets and 70% of the money are on New York. The Rangers' goalie is not settled: RotoWire expects Joonas Korpisalo (.892); if he starts, both teams start backups and this pick's premise weakens."}
S['CBJ-NYR_total_TOT2_2']={'for':"The totals signals lean Over by 2 points (79% of the total money and 68% of tickets on the Over), and the contrarian totals rule takes the Under against that lean. Our model projects 5.80 goals against a total of 6. Columbus scores just 2.64 per road game and the Rangers score 2.13 per road game but allow only 2.94 per home game. Columbus plays the second night of a back to back.",
 'against':"Both teams' last five games averaged high totals (Columbus 6.2, the Rangers 9.2), Greaves (.893) and Garand (.901) are below the league's better starters, and our model gives the Under 47.8% (a 6 goal push takes the rest) against 51.9% needed at -108. The Rangers' goalie is not settled (RotoWire expects Korpisalo, .892)."}
S['TBL-STL_pl_PL1_SA']={'for':"Action Network shows Sharp Action on the St. Louis moneyline even though 68% of tickets and 80% of the money are on Tampa Bay. Tampa Bay is without Nikita Kucherov, Brandon Hagel and Anthony Cirelli (our model takes 0.31 goals a game off the Lightning), starts backup Dennis Hildeby (.864) and lost four of its last five. St. Louis is at home (12-5-1, 3.67 goals per home game), so +1.5 needs only a one goal loss or better; our model gives St. Louis a 68.9% cover chance.",
 'against':"The -242 price needs 70.8%, a little above our 68.9% cover chance. St. Louis is without Robert Thomas (35 points), gave up 8 goals at Dallas Saturday and starts Jordan Binnington (.852). Both teams played Saturday, and Tampa Bay outshoots opponents 28.4 to 24.5 a game against a St. Louis team that allows 30 shots a game."}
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
