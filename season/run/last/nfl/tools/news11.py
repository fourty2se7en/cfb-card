# Dec 11 news and move reasons (exec'd by seed11.py). Week 14 Friday refresh. Facts from the ESPN injury feed (repo pull 17:13 UTC Dec 11),
# Commanders official injury report (Dec 9 to 10), Action Network (Chrome Dec 11), DraftKings via ESPN (Chrome Dec 11), Open-Meteo (repo pull 18:43 UTC Dec 11).
LA_ = "The DraftKings and Action Network openers are lookahead lines posted weeks ago, so most of the move came with Week 13 results and the news below, not with money this week."
NEWS_SP = {
 'DEN@NYJ': "Geno Smith stays the Jets starter while healthy (Aaron Glenn via Rich Cimini, ESPN, Dec 7); Denver beat Miami 41-10. A web search found no injury report behind the move from the New York +5.5 lookahead to +3 (+3.5 on Tuesday); it reads as market driven, with sharp action and top experts on the Jets in the sharp report while 82% of spread tickets and 84% of the money sit on Denver.",
 'HOU@WAS': "Jayden Daniels (ankle, left hand, left elbow) was limited Wednesday and a full participant Thursday (Commanders official injury report; ESPN feed Dec 10), so he is expected to start. Houston lists both starting tackles Doubtful: Trent Brown (finger surgery) and Aireontae Ersery (Grade 2 groin strain) (Aaron Wilson, KPRC 2, via ESPN feed). The spread sits at the lookahead (Washington +2.5 to +3).",
 'TB@BAL': "Baltimore still starts Jacoby Brissett with Lamar Jackson (thumb) on IR, and WR Rashod Bateman (illness) missed practice again Thursday (Baltimore Sun). The 3.5 point move from the Baltimore -6 lookahead to -2.5 came with Jackson's injury. " + LA_,
 'TEN@DET': "Detroit is without RT Penei Sewell (knee) and Jahmyr Gibbs (ankle) did not practice Thursday (Dave Birkett, Detroit Free Press, via ESPN feed); Tennessee rules out OT Dan Moore Jr. The 2.5 point move from Detroit -7.5 to -10 held through the week; 98% of moneyline tickets are on Detroit. " + LA_,
 'NO@CAR': "New Orleans starts Spencer Rattler (Tyler Shough out about six weeks, separated shoulder; ESPN, Dec 1) and WR Barion Brown (knee) is ruled out for Sunday (Katherine Terrell, ESPN, Dec 10). That explains the 3 point move from Carolina -2.5 to -5.5. Carolina's OT Ikem Ekwonu (knee) is listed Out on the ESPN feed.",
 'IND@PHI': "Philadelphia starts Joe Milton III with Jalen Hurts on IR (blood clots) and lists TE Dallas Goedert (shoulder, no practice Thursday) and WR DeVonta Smith (limited) on its report; Indianapolis keeps Anthony Richardson as the starter (Shane Steichen, Dec 7). Hurts' injury explains the 2.5 point move from Philadelphia -5.5 to -3; sharp action, big money and top experts show on Indianapolis.",
 'CHI@MIA': "Miami starts Kyle McCord unless Malik Willis (core) is activated from IR: Willis practices Friday but Jeff Hafley has not decided whether he plays (C. Isaiah Smalls II, Miami Herald, via ESPN feed Dec 11), and RB Ollie Gordon II (ankle) is Doubtful. The 10 point move from the Miami +5.5 lookahead to +15.5 came with Willis' injury and Miami's recent blowouts; it came back 2 points from Tuesday's +17.5 in the week Willis returned to practice. " + LA_,
 'ATL@CLE': "Atlanta starts Andy Dalton (Michael Penix Jr. to IR, Grade 2 AC sprain; Kevin Stefanski confirmed Dalton Dec 9) and TE Kyle Pitts (foot) was downgraded to no practice Thursday (Tori McElhaney, Falcons official site). Cleveland starts Shedeur Sanders; RB Quinshon Judkins (concussion) missed practice again Friday (Elyria Chronicle-Telegram). Penix's injury explains the 1.5 point move from Cleveland -1.5 to -3 (it was -4 on Tuesday).",
 'KC@CIN': "Joe Burrow (ankle, ribs) upgraded to full practice Thursday (Charlie Goldsmith, Fox 19, via ESPN feed Dec 10); Kansas City beat the Rams 17-10 on Thursday Dec 3 and has extra rest. The move from Cincinnati -1.5 at the lookahead to Kansas City -2.5 came after Cincinnati's 27-10 loss at Cleveland; sharp action shows on Kansas City.",
 'LAC@LV': "The Chargers fired offensive coordinator Mike McDaniel Dec 7 after a 20-12 loss at Tampa Bay (two Justin Herbert interceptions) and list RB Kimani Vidal (knee) Doubtful; Las Vegas (Fernando Mendoza) comes off its bye. The 8.5 point swing from Las Vegas +5.5 at the lookahead to Las Vegas -3 came with the Chargers' slide (1-11). Sharp action and big money show on the Chargers while 78% of tickets are on Las Vegas.",
 'LA@SF': "Brock Purdy is back for San Francisco (no designation) and Matthew Stafford (right elbow) practiced fully Wednesday (Adam Caplan, SiriusXM, via ESPN feed); the Rams' Myles Garrett (hamstring, knee) has not practiced this week. That explains the 7 point move from San Francisco +1.5 at the lookahead to -5.5.",
 'NYG@SEA': "Seattle beat Dallas 36-10 Monday night; the Giants list WR Malik Nabers (heel) and RB Cam Skattebo (calf) as limited Thursday (Matt Citak, Giants official site). The spread moved from Seattle -7 on Tuesday to -9.5; a web search found no 2026 report behind it, so it reads as market driven, with sharp action on Seattle and the model tag on the Giants in the sharp report.",
 'BUF@GB': "Green Bay lists Micah Parsons (knee), Josh Jacobs (finger, ankle) and WR Christian Watson (rib) as limited and Buffalo's Greg Rousseau (knee) missed Wednesday's practice. A web search found no injury report behind the 4 point move from Green Bay -1.5 at the lookahead to Buffalo -2.5; it reads as market driven, with sharp action on Green Bay while 63% of tickets are on Buffalo.",
 'PIT@JAX': "Jacksonville lost 27-9 to Chicago (Trevor Lawrence three interceptions) and lists WR Jakobi Meyers and RB Bhayshul Tuten as limited; Pittsburgh (Mason Rudolph) beat Houston 13-10 and rules out CB Donte Kent, with RB Rico Dowdle (concussion) limited. The 3.5 point move from Jacksonville -3 to -6.5 held all week; big money shows on Jacksonville (72% of spread money).",
}
NEWS_TO = {
 'DEN@NYJ': "The total rose 2 points from the 40.5 lookahead to 42.5; dry forecast for MetLife (53F, wind 8 mph gusting to 18).",
 'HOU@WAS': "The total rose a point from the 44.5 lookahead to 45.5 with Daniels practicing fully; dry forecast in Landover (56F, wind 9 mph gusting to 21).",
 'TB@BAL': "The total fell 5 points from the 48.5 lookahead to 43.5, which came with Lamar Jackson going to IR; Baltimore plays with Jacoby Brissett.",
 'TEN@DET': "The total rose 6 points from the 47.5 lookahead to 53.5 (indoors). A web search found no injury news behind it (Detroit's Sewell and Gibbs injuries point the other way); it reads as market driven, and 69% of the total money is now on the Under.",
 'NO@CAR': "The total rose 2 points from the 43.5 lookahead to 45.5; the Charlotte forecast is 70% rain with light wind (Open-Meteo, Dec 11).",
 'IND@PHI': "The total fell 4 points from the 46.5 lookahead to 42.5 with Jalen Hurts on IR and two run-first starters (Milton, Richardson).",
 'CHI@MIA': "The total fell 6 points from the 46.5 lookahead to 40.5 after Miami's quarterback and receiver losses; the Miami forecast has wind 21 mph gusting to 28 (Open-Meteo, Dec 11), and sharp action, big money and PRO systems show on the Under.",
 'ATL@CLE': "The total fell 5 points from the 40.5 lookahead to 35.5 with two backup quarterbacks (Dalton, Sanders) and an 82% rain forecast with wind 11 mph gusting to 23 in Cleveland (Open-Meteo, Dec 11); sharp action and PRO systems show on the Under.",
 'KC@CIN': "The total fell a point from the 48.5 lookahead to 47.5; the Cincinnati forecast is 93% rain, wind gusting to 26 (Open-Meteo, Dec 11).",
 'LAC@LV': "The total sits at the 43.5 lookahead (indoors); sharp action and big money show on the Under.",
 'LA@SF': "The total fell 3 points from the 49.5 lookahead to 46.5; big money shows on the Over and sharp action and PRO systems on the Under.",
 'NYG@SEA': "The total fell 6 points from the 45.5 lookahead to 39.5; the Seattle forecast is 85% rain (Open-Meteo, Dec 11). Sharp action and top experts show on the Under.",
 'BUF@GB': "The total rose a point from the 49.5 lookahead to 50.5; cold and dry at Lambeau (30F, wind 7 mph gusting to 17). Sharp action shows on the Over.",
 'PIT@JAX': "The total fell 6 points from the 44.5 lookahead to 38.5 (40.5 on Tuesday) after Pittsburgh's 13-10 game and Jacksonville's 9 point output against Chicago; the Monday night forecast is 82% rain with wind 11 mph gusting to 28 (Open-Meteo, Dec 11). Sharp action and big money show on the Under.",
}
W_ = "Open-Meteo kickoff forecast, repo read 11:43 AM Phoenix Dec 11"
RAIN = {'CIN', 'CLE', 'SEA', 'CAR', 'JAX'}
RTXT = {
 'CIN': f"Rain game in Cincinnati: 93% rain at kickoff, 46F, wind 3 mph gusting to 26 (effective 15 mph) ({W_}). Wet footing and a wet ball cut explosive passing and favor the run game; this forecast is in the model (wind 15 mph and rain take points off the total).",
 'CLE': f"Rain game in Cleveland: 82% rain at kickoff, 46F, wind 11 mph gusting to 23 (effective 14 mph) ({W_}). Two backup-level passers in wind and rain point to a run-heavy, low scoring game; this forecast is in the model (wind and rain take points off the total).",
 'SEA': f"Rain game in Seattle: 85% rain at kickoff, 43F, wind 5 mph gusting to 19 (effective 11.5 mph) ({W_}). Rain and wind over 10 mph weigh on the passing game; this forecast is in the model.",
 'CAR': f"Rain game in Charlotte: 70% rain at kickoff, 56F, light wind (3 mph, gusts 11) ({W_}). Rain without wind matters less for the total; this forecast is in the model (rain only).",
 'JAX': f"Rain game for Monday night in Jacksonville: 82% rain at kickoff, 66F, wind 11 mph gusting to 28 (effective 17 mph) ({W_}). Wind over 15 mph and rain are the strongest weather Under spots; this forecast is in the model (3 days out).",
 'MIA': f"Windy in Miami: wind 21 mph gusting to 28 (effective 21 mph), 80F, 52% rain at kickoff ({W_}). Wind over 20 mph is the biggest weather adjustment the model makes on a total; this forecast is in the model.",
 'GB': f"Cold and dry at Lambeau Field: 30F, wind 7 mph gusting to 17 (effective 10 mph), no rain ({W_}). In the model.",
 'WAS': f"Dry in Landover: 56F, wind 9 mph gusting to 21 (effective 13 mph), 2% rain ({W_}). In the model (effective wind over 10 mph).",
 'BAL': f"Dry in Baltimore: 55F, wind 9 mph gusting to 19 (effective 11 mph), no rain ({W_}). In the model.",
 'NYJ': f"Dry at MetLife Stadium: 53F, wind 8 mph gusting to 18 (effective 11 mph), no rain ({W_}). In the model.",
 'PHI': f"Dry in Philadelphia: 54F, wind 9 mph gusting to 20 (effective 12 mph), no rain ({W_}). In the model.",
 'SF': f"Dry at Levi's Stadium: 57F, wind 3 mph, no rain ({W_}). In the model (no weather points).",
}
BQB = {
 'ATL': "Andy Dalton starts for Atlanta: Michael Penix Jr. went to IR with a Grade 2 AC sprain of his throwing shoulder and expects to be back by Week 18 (Josh Kendall, The Athletic); Kevin Stefanski confirmed Dalton Wednesday (Daniel Flick, Atlanta Journal-Constitution, Dec 9). Our model takes 3.0 points off Atlanta for the change.",
 'CLE': "Shedeur Sanders starts again for Cleveland (Deshaun Watson out for the season): he went 14 of 21 for 209 yards and two touchdowns with 75 rushing yards in the 27-10 win over Cincinnati.",
 'PHI': "Joe Milton III starts for Philadelphia with Jalen Hurts on IR (blood clots; his agent reported positive progress Dec 7). Milton went 15 of 28 for 155 yards, two touchdowns and two interceptions in the 39-38 loss at Arizona.",
 'MIA': "Kyle McCord is the expected starter for Miami: Malik Willis (core) returned to practice from IR, shared first-team reps Wednesday and practices Friday, but Jeff Hafley has not decided whether he plays (Miami Herald, Dec 11). McCord went 15 of 25 for 162 yards in the 41-10 loss at Denver. Miami passing and receiving props are held until the starter is set.",
 'PIT': "Mason Rudolph starts for Pittsburgh (Aaron Rodgers released Nov 25); he is 2-0 since, with 286 yards in the 13-10 win over Houston.",
 'NO': "Spencer Rattler starts for New Orleans (Tyler Shough out about six weeks, separated shoulder); he went 12 of 24 for 114 yards, two touchdowns and an interception in the 33-20 loss at Green Bay. Our model takes 3.0 points off New Orleans.",
 'BAL': "Jacoby Brissett starts for Baltimore with Lamar Jackson (thumb) on IR; GM Eric DeCosta said Jackson is in the early stages of rehab (Ravens official site, Nov 30).",
 'LV': "Fernando Mendoza starts for Las Vegas (Kirk Cousins traded to Minnesota Nov 10).",
 'IND': "Anthony Richardson starts for Indianapolis for the rest of the season (Shane Steichen, Dec 7); Daniel Jones was benched Nov 20.",
}
QBQ = {'WAS': "Jayden Daniels (ankle, left hand, left elbow) was limited Wednesday and a full participant Thursday (Commanders official report, ESPN feed Dec 10) and is expected to start against Houston; Washington passing and receiving props are no longer held.",
       'LA': "Matthew Stafford (right elbow) practiced fully Wednesday (Adam Caplan, SiriusXM, Dec 10) and is expected to start at San Francisco.",
       'CIN': "Joe Burrow (ankle, ribs) upgraded to full practice Thursday (Fox 19, Dec 10).",
       'DET': "Jared Goff starts; Detroit is without RT Penei Sewell (knee) and Jahmyr Gibbs (ankle) did not practice Thursday (Detroit Free Press)."}
QBNEWS = {'HOU@WAS': "Washington QB: Jayden Daniels full practice Thursday, expected to start (Commanders official report, Dec 10)",
          'CHI@MIA': "Miami QB: Malik Willis back at practice from IR, starter undecided (Miami Herald, Dec 11)",
          'LA@SF': "Rams QB: Matthew Stafford full practice Wednesday (SiriusXM, Dec 10)"}
