import json,glob
O='/home/claude/season/nhl/dec07/out/'
def ld(p): return json.load(open(p))
def sv(p,d): json.dump(d,open(p,'w'),indent=1)
S={}
S['2026-12-07_CBJ-TBL_ml_NHL_BACKUP_G_ML']={'for':"Columbus starts backup Jet Greaves (12 starts, .887) while Tampa Bay starts its No. 1 Andrei Vasilevskiy, the spot where the backup goalie rule backs the underdog because the market tends to overprice the No. 1. Action Network shows Sharp Action on the Columbus moneyline even though 88% of tickets are on Tampa Bay, and the price moved from +125 to +118. Tampa Bay is without Nikita Kucherov (out Monday) and Brandon Hagel (injured reserve), which costs it about 0.31 goals per game in our model.",
 'against':"Our model gives Tampa Bay a 57% chance to win (2.91 goals to 2.20) and the Lightning are 10-4-0 at home, allowing 2.57 goals per home game. Columbus is 6-7-0 on the road, and Greaves has a .887 save percentage against Vasilevskiy's .898. Tampa Bay also carries the better track record and Cup odds."}
S['2026-12-07_CBJ-TBL_pl_PL1_SA']={'for':"Action Network shows Sharp Action on the Columbus moneyline against 88% of tickets on Tampa Bay, and the line moved toward Columbus from +125 to +118. Tampa Bay plays without Nikita Kucherov and Brandon Hagel, its top two scorers, so our model has it scoring only 2.91 goals. Our model projects a 5.2 goal game, which keeps a two goal Tampa Bay win less likely; it gives Tampa Bay a 39.5% chance to cover -1.5.",
 'against':"Tampa Bay is 10-4-0 at home and our model still gives it a 57% chance to win. At -220 the price needs Columbus to stay within one goal about 69% of the time, close to our 60.5%, and Columbus starts backup Greaves (.887) against Vasilevskiy."}
S['2026-12-07_NJD-NYR_ml_NHL_BACKUP_G_ML']={'for':"New York starts Joonas Korpisalo (7 starts, .912) in place of its No. 1 Garand, while New Jersey starts its No. 1 Connor Hellebuyck: the backup goalie rule backs the team with the backup because the market tends to overprice the No. 1. Korpisalo has the better save percentage of the two this season (.912 to .911). The Rangers are 11-4-1 at home, allowing 2.56 goals per home game, and New Jersey is without Jesper Bratt and Brett Pesce.",
 'against':"Our model gives New Jersey a 57% chance to win (3.37 goals to 2.96) and Sportradar has the Devils at 57.4%. New Jersey is 22-8-0 and 8-2-0 in its last 10, scoring 4.14 per road game. 89% of tickets and 82% of the money are on New Jersey, and Action Network shows PRO Systems on the Devils."}
S['2026-12-07_WSH-VAN_tt_TT1_WSH']={'for':"Our model projects Washington for 3.83 goals, so 4 goals or fewer lands 66.1% of the time against a 58.5% no-vig break-even at -167. Vancouver starts Leevi Meriläinen (confirmed) and allows 30.5 shots per game, but Washington's shot quality projects to 31 shots and under four goals. Washington is without Jakob Chychrun and Jordan Kyrou.",
 'against':"Vancouver allows 4.44 goals per game (4.64 at home), the worst in the league, and its penalty kill is 59.0%. Washington scored 10 goals at Calgary on Saturday and is averaging 3.70 goals per game. The -167 price leaves little margin."}
S['2026-12-07_CBJ-TBL_p1_P1O']={'for':"The contrarian totals rule takes the Over in this game, and the 1st period Over 1.5 follows it at -115. The totals signals lean to the Under (Sharp Action, the total moving from 6 to 5.5, our 5.2 goal projection), and following that lean has lost all season.",
 'against':"Our model projects 5.2 goals, under the 5.5 total, and Tampa Bay is without Kucherov and Hagel. Action Network shows Sharp Action on the Under, and both teams average under one goal in the 1st period (Columbus 0.89, Tampa Bay 1.00)."}
S['2026-12-07_NJD-NYR_p1_P1O']={'for':"The contrarian totals rule takes the Over in this game, and the 1st period Over 1.5 follows it at -129. New Jersey scores 1.17 goals per 1st period, and our model projects 6.5 goals against a total of 6.",
 'against':"Action Network shows Sharp Action on the Under while 82% of tickets are on the Over. New York allows only 0.72 goals per 1st period, and both starters are above .910 this season."}
for d,s in S.items():
    p=O+f'sports__nhl__picks__{d}.json'; x=ld(p); x['summary']=s; sv(p,x)
for f in glob.glob(O+'sports__nhl__picks__*.json'):
    x=ld(f); s=x.get('summary') or {}
    for k in ('for','against'):
        if s.get(k): s[k]=s[k].replace(' The -220 price asks for a high cover rate on +1.5.','')
    sv(f,x)
for f in glob.glob(O+'sports__nhl__games__*.json'):
    g=ld(f); g['changes']=[]
    for slot,v in (g.get('picks') or {}).items():
        if isinstance(v,dict) and v.get('doc_id') in S: v['summary']=S[v['doc_id']]
        if isinstance(v,dict) and v.get('analysis'): v['analysis']=v['analysis'].replace(' The -220 price asks for a high cover rate on +1.5.','')
    sv(f,g)
print('ok')
