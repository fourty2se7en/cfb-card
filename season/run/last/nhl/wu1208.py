import json,glob
O='/home/claude/season/nhl/dec08/out/'
def ld(p): return json.load(open(p))
def sv(p,d): json.dump(d,open(p,'w'),indent=1)
D='2026-12-08_'
CT="Action Network shows Sharp Action on the Under and {pub}% of tickets are on the Over; the contrarian totals rule takes the other side of that lean, which has lost all season when followed."
S={}
S['ANA-OTT_ml_ML1_3']={'for':"Ottawa leads the moneyline signals by 5 points: our blended win chance is 61% (Sportradar 62.8%), Linus Ullmark is confirmed with a .931 save percentage against Lukas Dostal's .853, and Ottawa's adjusted home record (.640) beats Anaheim's road mark (.480). Ottawa is 10-3-2 at home and allows 2.93 goals per home game; 87% of tickets and 91% of the money are on the Senators.",
 'against':"Anaheim scores 3.47 goals per road game and Cutter Gauthier leads its attack, while Ottawa has lost William Eklund and Warren Foegele to injured reserve. At -190 the price needs a 65.5% win chance, above our 61%, and Ottawa is only 6-3-1 in its last 10."}
S['ANA-OTT_total_TOT2_3']={'for':CT.format(pub=83)+" Anaheim allows 3.73 goals per road game and scores 3.47, and Lukas Dostal has a .853 save percentage.",
 'against':"Ullmark (.931) is the best goalie on tonight's slate and our model projects 6.4 goals, a shade under 6.5. Sharp Action is on the Under."}
S['ANA-OTT_p1_P1O']={'for':"The contrarian totals rule takes the Over in this game, and the 1st period Over 1.5 follows it at -139. Anaheim's road games average 7.2 goals combined and Dostal has a .853 save percentage.",
 'against':"Ullmark (.931) starts for Ottawa, Sharp Action is on the full game Under, and -139 needs the 1st period to reach two goals 58% of the time."}
S['ANA-OTT_tt_TT1_ANA']={'for':"Our model projects Anaheim for 3.01 goals, so three or more lands 58% of the time against a 56.9% break even at -132. Anaheim scores 3.47 goals per road game and has 26.3 expected shots against Ottawa.",
 'against':"Ullmark has a .931 save percentage and Ottawa allows 2.93 per home game. The edge over the price is small (about one point)."}
S['BOS-FLA_pl_PL1_SA']={'for':"Action Network shows Sharp Action on the Boston moneyline while 82% of tickets and money are on Florida. Boston is 6-3-1 on the road and allows only 2.50 goals per road game, and our model projects a close game (Florida 3.13 goals, Boston 3.03).",
 'against':"Boston is without Elias Lindholm (wrist surgery), Florida is 7-4-0 at home and scores 3.82 per home game, and -205 needs a 67.2% cover rate against our 66.1%. Boston is 4-6-0 in its last 10."}
S['BOS-FLA_tt_TT1_BOS']={'for':"Our model projects Boston for 3.03 goals and 25.9 shots on Jacob Markstrom (.900), so three or more lands 58.4% of the time. Boston scores 3.30 goals per road game.",
 'against':"Boston lost Elias Lindholm to wrist surgery and has gone 4-6-0 in its last 10. At -137 the break even is 57.8%, close to our number."}
S['BOS-FLA_tt_TT1_FLA']={'for':"Our model projects Florida for 3.13 goals, so three or fewer lands 61.9% of the time against a 59.5% break even at -147. Jeremy Swayman (.899) starts for Boston, which allows only 2.50 goals per road game.",
 'against':"Florida scores 3.82 goals per home game and has 28.7 expected shots. 87% of tickets are on the full game Over."}
S['CHI-PIT_total_TOT2_3']={'for':CT.format(pub=84)+" Both starters sit under .893 (Spencer Knight .892, Sergei Murashov .891).",
 'against':"Our model projects only 5.75 goals: Chicago is without Patrick Kane, Connor Bedard and Bowen Byram and projects for 2.24 goals. The last five games averaged 5.9 goals and Sharp Action is on the Under."}
S['COL-STL_ml_ML1_3']={'for':"St. Louis leads the moneyline signals by 6 points. Action Network shows Sharp Action on the Blues, and they carry 44% of the money on only 24% of tickets. Colorado plays the second night of a back to back without Nathan MacKinnon (0.21 goals per game in our model) and starts Scott Wedgewood (.896) with Mackenzie Blackwood out, while Joel Hofer (.920) starts for St. Louis, 11-5-1 at home and 7-2-1 in its last 10.",
 'against':"Colorado is 20-7-3 and 9-1-0 in its last 10, scored 3.53 per road game, and has PRO Systems behind it; it carried last season's .738 points percentage. Our blended win chance for St. Louis is only 50.2%, close to the 51.2% the -105 price needs."}
S['COL-STL_total_TOT2_3']={'for':CT.format(pub=83)+" Our model projects 6.74 goals, over the 6.5 total: Colorado projects 32.7 shots on Hofer and backup Wedgewood (.896) starts for a team on a back to back.",
 'against':"Sharp Action is on the Under, Hofer has a .920 save percentage, and Colorado is without MacKinnon."}
S['COL-STL_tt_TT1_STL']={'for':"Our model projects St. Louis for 3.46 goals against backup Scott Wedgewood (.896) and a Colorado team on the second night of a back to back; St. Louis scores 3.59 per home game. Four or more pays +119.",
 'against':"Our hit chance (45.6%) is only at the break even for +119, and St. Louis projects for just 26.4 shots. Sharp Action is on the full game Under."}
S['EDM-MIN_total_TOT2_3']={'for':CT.format(pub=86)+" Our model also projects 6.43 goals, over the 6 total, with Connor McDavid and Leon Draisaitl (56 points) leading an Edmonton offense that scores 3.11 per game in our model.",
 'against':"Jesper Wallstedt (.915, 18-3-5) starts for Minnesota, and Sharp Action is on the Under."}
S['EDM-MIN_p1_P1O']={'for':"The contrarian totals rule takes the Over in this game, and the 1st period Over 1.5 follows it at -125. Our model projects 6.43 goals for the game, over the 6 total.",
 'against':"Wallstedt (.915) and Devon Levi (.901) are both above league average, and -125 needs two 1st period goals 55.6% of the time."}
S['EDM-MIN_tt_TT1_EDM']={'for':"Our model projects Edmonton for 3.11 goals, so three or more lands 60.2% of the time against a 56.1% break even at -128. Draisaitl has 56 points and Evan Bouchard 49, and 68% of the moneyline money is on Edmonton with Big Money lit.",
 'against':"Wallstedt has a .915 save percentage and 18-3-5 record, and Edmonton projects for only 24.1 shots in Minnesota."}
S['NSH-CGY_ml_NHL_BACKUP_G_ML']={'for':"Calgary starts Devin Cooley (14 starts, .903) per Daily Faceoff rather than Dustin Wolf, the No. 1 by starts (.873); the backup goalie rule backs the team with the backup because the market tends to overprice the No. 1. Cooley has the better save percentage of Calgary's two goalies, and 98% of the money on Nashville leaves the Flames at +125.",
 'against':"Our model gives Calgary only 40.5% (break even 44.4%): Calgary is 12-17-2, 3-6-1 in its last 10 and allows 3.87 per home game, while Juuse Saros (.915) starts for Nashville. RotoWire expects Wolf instead of Cooley; if Wolf starts, this rule no longer fits."}
S['NSH-CGY_total_TOT2_2']={'for':"The totals signals lean to the Under (88% of tickets on the Over to fade, and a .895 average card save percentage for the two starters), and the contrarian totals rule takes the Over at 6. Calgary allows 3.87 goals per home game.",
 'against':"Our model projects 5.87 goals, under the total, with Saros (.915) in net for Nashville; Calgary scores just 2.73 per home game."}
S['NSH-CGY_p1_P1O']={'for':"The contrarian totals rule takes the Over in this game, and the 1st period Over 1.5 follows it at -123. Calgary allows 3.87 goals per home game.",
 'against':"Our model projects 5.87 goals for the game, and Saros is at .915. -123 needs two 1st period goals 55% of the time."}
S['NYR-CAR_total_TOT2_3']={'for':CT.format(pub=82)+" New York allowed nine goals Monday and plays the second night of a back to back, and our model has Carolina for 3.89 goals with 33.5 expected shots on Dylan Garand.",
 'against':"Our model projects 6.06 goals, under the 6.5 total, because New York projects for only 2.04 against Pyotr Kochetkov (.910). The total rose from 6 to 6.5 and Sharp Action is on the Under."}
S['PHI-WPG_pl_PL1_SA']={'for':"Action Network shows Sharp Action on the Philadelphia moneyline, and the price moved from +116 to +109 even though 84% of tickets and 90% of the money are on Winnipeg. Winnipeg starts backup Nico Daws (6 starts) and our model projects a low scoring 5.6 goal game, which keeps a two goal Winnipeg win less likely.",
 'against':"Philadelphia has lost four straight, is 5-9-3 on the road and scores 2.41 per road game, and Dan Vladar went to injured reserve Dec 7. At -235 the price needs a 70.1% cover rate, above the 65.6% our model gives Philadelphia."}
S['PHI-WPG_total_TOT2_3']={'for':CT.format(pub=83)+" Joseph Woll (.889) starts for Philadelphia, and Winnipeg starts backup Nico Daws.",
 'against':"Our model projects 5.6 goals and the last five games averaged 5.4; Philadelphia scores only 2.41 per road game. Sharp Action is on the Under."}
S['SEA-SJS_ml_NHL_BACKUP_G_ML']={'for':"Seattle starts Nikke Kokko (2 starts, .902) in place of No. 1 Joey Daccord (.877), the spot where the backup goalie rule backs the team with the backup. Our model makes Seattle a 52.6% favorite (3.19 goals to 3.02) against Yaroslav Askarov (.891), and San Jose is 3-6-1 in its last 10 and scores 2.60 per home game.",
 'against':"Seattle is without Berkly Catton and allows 4.00 goals per road game; Sportradar has San Jose at 55.5% and 67% of tickets are on the Sharks. Kokko has only two NHL starts this season."}
S['SEA-SJS_tt_TT1_SJS']={'for':"Our model projects San Jose for 3.02 goals, so three or fewer lands 64.3% of the time against a 57.3% break even at -134. San Jose scores 2.60 per home game.",
 'against':"Seattle allows 4.00 goals per road game and starts Kokko with two starts this season; 87% of tickets are on the full game Over."}
S['VGK-MTL_ml_NHL_BACKUP_G_ML']={'for':"Vegas starts Adin Hill (14 starts, .903) in place of No. 1 Adin Hart by starts, and the backup goalie rule backs the team with the backup. Our model makes Vegas a 58% favorite (3.02 goals to 2.55): Vegas is 8-3-3 on the road and 5-2-3 in its last 10, Montreal 3-6-1 in its last 10 and 6-7-3 at home.",
 'against':"Montreal leads the moneyline signals by 2 points: Big Money is on the Canadiens with 62% of the money on 35% of tickets, and Jacob Fowler (.913) is confirmed. Mark Stone is day to day for Vegas."}
S['VGK-MTL_total_TOT2_3']={'for':CT.format(pub=84)+" Vegas projects for 28.4 shots on Fowler.",
 'against':"Our model projects 5.69 goals against a 6 total, the last five games averaged 5.3, and Fowler (.913) and Hill (.903) are both strong. Sharp Action is on the Under."}
S={D+k:v for k,v in S.items()}
S[D+'VGK-MTL_ml_NHL_BACKUP_G_ML']['for']=S[D+'VGK-MTL_ml_NHL_BACKUP_G_ML']['for'].replace('No. 1 Adin Hart by starts','Hart, the No. 1 by starts (.888)')
n=0
for d,s in S.items():
    p=O+f'sports__nhl__picks__{d}.json'; x=ld(p); assert not x.get('shadow'),d; x['summary']=s; sv(p,x); n+=1
for f in glob.glob(O+'sports__nhl__picks__*.json'):
    x=ld(f); s=x.get('summary') or {}
    for k in ('for','against'):
        if s.get(k): s[k]=s[k].replace(' The -235 price asks for a high cover rate on +1.5.','').replace(' The -205 price asks for a high cover rate on +1.5.','')
    sv(f,x)
for f in glob.glob(O+'sports__nhl__games__*.json'):
    g=ld(f); g['changes']=[]
    for slot,v in (g.get('picks') or {}).items():
        if isinstance(v,dict) and v.get('doc_id') in S: v['summary']=S[v['doc_id']]
    sv(f,g)
print('ok',n)
