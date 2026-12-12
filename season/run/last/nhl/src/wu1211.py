import json,glob
O='/home/claude/season/nhl/dec11/out/'
def ld(p): return json.load(open(p))
def sv(p,d): json.dump(d,open(p,'w'),indent=1)
D='2026-12-11_'
S={}
S['NYI-CAR_pl_PL1_SA']={'for':"Action Network shows Sharp Action on the Carolina moneyline, and 96% of tickets and 86% of the money are on the Hurricanes. Our model projects Carolina 3.93 goals to 2.19 with 34.5 expected shots against 22.3: Carolina is 23-4-3, 11-2-2 at home and scores 4.13 per home game, while the Islanders play the second night of a back to back with Semyon Varlamov (.895, 2-4-3) in net and Ryan Pulock out.",
 'against':"Our cover chance for Carolina -1.5 is 56.7%, short of the 60.8% the -155 price needs. Carolina starts backup Brandon Bussi (.901) instead of Pyotr Kochetkov, and the Islanders are 8-3-3 on the road and allow only 2.71 per road game."}
S['NYI-CAR_total_TOT2_3']={'for':"Action Network shows Sharp Action on the Under and 85% of tickets are on the Over; the contrarian totals rule takes the other side of that lean, which has lost all season. Both teams start backups (Varlamov .895 and Bussi .901), the Islanders are on a back to back, and Carolina scores 4.13 goals per home game with our model at 3.93 for the Hurricanes.",
 'against':"Our model projects 6.24 goals, under the 6.5 total, because the Islanders project for only 2.19 on 22.3 shots. The last five games averaged 5.5 goals, Carolina allows 2.00 per home game, and Sharp Action is on the Under."}
S['CGY-PHI_ml_NHL_BACKUP_G_ML']={'for':"Calgary starts Devin Cooley (15 starts, .899) rather than Dustin Wolf, the No. 1 by starts (.879); the backup goalie rule backs the team with the backup because the market tends to overprice the No. 1, and Cooley has the better save percentage of the two. At +170 the price needs 37.0%, and our model gives Calgary 44.1% (2.34 goals to 2.62). Philadelphia is 10-17-6, 4-6-0 in its last 10, scores 2.67 per home game and lost Dan Vladar to injured reserve; Calgary won 3-2 at the Islanders Thursday.",
 'against':"Calgary is on the second night of a back to back, scores only 2.24 per road game and has Jonathan Huberdeau on injured reserve. 79% of tickets and 63% of the money are on Philadelphia, which moved from -191 to -202, and Sportradar has the Flyers at 64.5%."}
S['CGY-PHI_total_TOT2_3']={'for':"Action Network shows Sharp Action on the Under and 86% of tickets are on the Over; the contrarian totals rule takes the other side of that lean, which has lost all season. Philadelphia allows 3.40 goals per home game and Calgary 3.18 per road game, and Joseph Woll has a .885 save percentage.",
 'against':"Our model projects only 5.08 goals against a 6 total: Calgary scores 2.24 per road game on a back to back and Philadelphia 2.67 per home game. Sharp Action is on the Under."}
S['NYR-DET_total_TOT2_2']={'for':"Action Network shows Sharp Action on the Over and the two teams' recent games averaged 7.1 goals over the last five; the contrarian totals rule takes the other side of that lean, which has lost all season. Our model also projects 4.82 goals against a 6 total: the Rangers score 1.93 per road game and Detroit 2.50 per home game, and Daniil Tarasov has a .909 save percentage.",
 'against':"Sharp Action is on the Over and 74% of tickets agree. Both teams are coming off blowouts (New York lost 6-0 at Carolina, Detroit 7-1 at New Jersey), New York allows 3.36 per road game, and Joonas Korpisalo starts for New York at .894."}
S['NYR-DET_tt_TT1_NYR']={'for':"Our model projects the Rangers for 2.14 goals on 24.1 shots against Daniil Tarasov (.909), so two or fewer lands 63.8% of the time against a 44.6% break even at +124. New York scores only 1.93 goals per road game (4-9-1 on the road), was shut out 6-0 at Carolina Tuesday and is without Pavel Dorofeyev and Eeli Tolvanen.",
 'against':"Detroit allows 3.06 per home game, lost 7-1 at New Jersey Wednesday and has a 71.4% penalty kill. Sharp Action is on the full game Over."}
S['NYR-DET_tt_TT1_DET']={'for':"Our model projects Detroit for 2.56 goals, so two or fewer lands 52.8% of the time against a 41.8% break even at +139. Detroit scores 2.50 per home game, is 5-10-1 at home and 3-7-0 in its last 10, and is without Michael Rasmussen and Mason Appleton.",
 'against':"The Rangers allow 3.36 per road game and start backup Joonas Korpisalo (.894). Sharp Action is on the full game Over and Detroit projects for 28.2 shots."}
S['LAK-SJS_ml_NHL_BACKUP_G_ML']={'for':"San Jose starts Alex Nedeljkovic per Daily Faceoff rather than Yaroslav Askarov, the No. 1 by starts; the backup goalie rule backs the team with the backup at +114. Action Network shows Big Money on San Jose, with only 20% of tickets but 45% of the money on the Sharks, and San Jose is 8-7-1 at home.",
 'against':"Our model gives San Jose only 41.6% against the 46.7% the price needs: Nedeljkovic has a .873 save percentage, San Jose allows 3.25 per home game and has a 69.7% penalty kill, and Los Angeles is 8-2-0 in its last 10 and beat the Sharks 6-3 Wednesday. RotoWire expects Askarov; if he starts, this rule no longer fits."}
S['LAK-SJS_tt_TT1_LAK']={'for':"Our model projects Los Angeles for 3.11 goals, so three or fewer lands 62.2% of the time against a 58.0% break even at -138. The Kings score 3.15 per road game and the line sits at 3.5.",
 'against':"Nedeljkovic has a .873 save percentage and San Jose's penalty kill is 69.7%; the Kings scored six on the Sharks Wednesday and 88% of tickets are on the full game Over."}
S['LAK-SJS_tt_TT1_SJS']={'for':"Our model projects San Jose for 2.62 goals against Darcy Kuemper (.889), so two or fewer lands 51.4% of the time against a 44.8% break even at +123. San Jose scores 2.75 per home game and is 3-6-1 in its last 10, and Los Angeles allows 2.92 per road game.",
 'against':"San Jose scored three in Los Angeles Wednesday and 93% of the money is on the full game Over. Los Angeles allows 3.21 goals per game this season."}
S={D+k:v for k,v in S.items()}
for d,s in S.items():
    p=O+f'sports__nhl__picks__{d}.json'; x=ld(p); assert not x.get('shadow'),d; x['summary']=s; sv(p,x)
for f in glob.glob(O+'sports__nhl__games__*.json'):
    g=ld(f)
    for slot,v in (g.get('picks') or {}).items():
        if isinstance(v,dict) and v.get('doc_id') in S: v['summary']=S[v['doc_id']]
    sv(f,g)
print('ok',len(S))
