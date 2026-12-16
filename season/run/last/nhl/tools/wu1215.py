import json,glob
O='/home/claude/season/nhl/dec15/out/'
def ld(p): return json.load(open(p))
def sv(p,d): json.dump(d,open(p,'w'),indent=1)
D='2026-12-15_'
S={}
S['NYI-UTA_total_TOT2_3']={'for':"The totals signals lean Under by 4 points (Sharp Action on the Under, our 5.72 projection and the last five games), and the contrarian totals rule takes the Over against that lean, which has lost all season when followed. The public agrees with the Over: 69% of tickets and 68% of the money. Utah is on the second night of a back to back after a 3-2 overtime win at Colorado Monday, so Sebastian Cossa (.868 save percentage, 3.51 GAA in 12 starts) is expected in goal instead of Karel Vejmelka. Utah scores 3.37 goals a game and allows 3.40, is 9-3-2 at home and has won three straight, and four of its last five games went over five goals (7, 5, 4, 8, 5). The Islanders are 8-3-4 on the road and the Utah power play runs through Clayton Keller and Logan Cooley (37 points each). The total has stayed at 6 all day.",
 'against':"Our model projects only 5.72 goals (Utah 2.90, New York 2.70) and gives the Over 34.9%. Ilya Sorokin is confirmed for the Islanders with a .917 save percentage and a 2.43 GAA, the Islanders average 2.88 goals for and against, and their last five games totaled 5, 5, 3, 5 and 5. Utah plays without defenseman Mikhail Sergachev (26 points in 28 games, injured reserve) and on tired legs. Action Network shows Sharp Action on the Under."}
S['WSH-DAL_total_TOT2_3']={'for':"The totals signals lean Under by 4 points (Sharp Action on the Under, the public fade, the drop from 6.5 to 5.5 and the goalies), and the contrarian totals rule takes the Over against that lean, which has lost all season when followed. At 5.5 the number is a full goal lower than the open, and our model projects 5.76 goals (Dallas 2.91, Washington 2.73), so it sits over the new total. Washington scores 3.73 goals a game and allows 3.40, with a .868 team save percentage that ranks 30th, and its last five games totaled 6, 13, 6, 9 and 2. Dallas has won three straight, including 8-4 over St. Louis Saturday, and four of its last five went over 5.5 (6, 7, 7, 12). 84% of tickets and 81% of the money are on the Over.",
 'against':"Action Network shows Sharp Action on the Under, and the total fell from 6.5 to 5.5 against 84% of the tickets, the clearest sign the bigger money is on the Under. Jake Oettinger is confirmed for Dallas (.910 save percentage, 2.09 GAA, 18-5-1) and Dallas allows only 2.58 goals a game. Washington is without Jakob Chychrun and Jordan Kyrou (both injured reserve), which costs it about 0.10 goals a game in our model. Our Over chance is 51.6% against the 53.9% the -117 price needs."}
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
