# Dec 18 news and move reasons (exec'd by seed18.py). Week 15 previews: Saturday SEA@PHI and CHI@BUF, Sunday's 12 games, MNF NE@KC.
# Openers: DraftKings via ESPN and the Action Network open (book 30) agree on every game; both are lookahead lines posted long before
# Week 15. Facts: repo ESPN injury and news feeds (Dec 14 to 18 pulls), CBS Sports Week 15 grid (team records), web search (SI, Dec 2026).
LA_ = 'The DraftKings and Action Network openers are lookahead lines posted before the season, so most of this move is the season since then. '
NEWS_SP = {
 'SEA@PHI': LA_ + "Philadelphia opened a 1.5 point favorite and Seattle is now an 11.5 point road favorite: Jalen Hurts is on injured reserve (blood clots), Joe Milton III stays the starter (coach Nick Sirianni, NBC Sports Philadelphia, Dec 15), and the 4-9 Eagles lost 27-0 at Indianapolis in Week 14 while 8-5 Seattle beat the Giants 38-10 behind five Sam Darnold touchdowns (ESPN, Dec 14).",
 'BAL@PIT': LA_ + "Baltimore opened a 2.5 point favorite and Pittsburgh is now a 2.5 point favorite: Lamar Jackson (thumb) is on injured reserve and Jacoby Brissett starts, the Ravens are 4-9, and Pittsburgh starts Mason Rudolph after moving on from Aaron Rodgers (ESPN injury feed Dec 15 and 16).",
 'NO@TB': "Tampa Bay grew from a 3.5 to a 6.5 point favorite: New Orleans is 3-10 with Spencer Rattler starting for the injured Tyler Shough (shoulder, not throwing yet, Big 870 Dec 16), though Tampa Bay does not expect running back Bucky Irving, excused for personal reasons (ESPN, Dec 16 and 17).",
 'MIA@GB': "Green Bay grew from a 10.5 to a 13.5 point favorite: Miami is 1-12 and starts Kyle McCord with Malik Willis (groin) on injured reserve (Miami Herald, Dec 16). Green Bay lost tight end Tucker Kraft (torn MCL, ESPN Dec 14).",
 'NYJ@ARI': LA_ + "The openers disagree (DraftKings had the Jets -1.5, Action Network had Arizona -1.5), and the Jets are now 5.5 point road favorites. Arizona starts Kedon Slovis again with Carson Beck (back) as the backup (Cardinals official site, Dec 16); no other injury news explains the move, so the rest is market driven.",
 'DAL@LA': "The Rams came down from 5.5 to 3.5 point favorites: both teams are on losing skids (ESPN, Dec 18) and Matthew Stafford keeps playing through a UCL sprain in his throwing elbow (NFL Network, Dec 13).",
 'DEN@LV': "Denver grew from a 4.5 to a 7 point road favorite: Las Vegas traded Kirk Cousins to Minnesota in November and starts rookie Fernando Mendoza, and the Raiders lost 41-18 to the Chargers in Week 14 while Denver is 10-3 (ESPN, CBS Sports).",
 'DET@MIN': "Minnesota grew from a 1.5 to a 4 point favorite: Detroit's Jahmyr Gibbs (ankle) missed Week 14 and was limited Wednesday while targeting a return (SI and FantasyFootballers, Dec 2026), safety Chuck Clark is suspended after losing his appeal and right tackle Miller is out six weeks (ESPN, Dec 14 and 16).",
 'NE@KC': LA_ + "Kansas City opened a 2.5 point favorite and is now a 10.5 point favorite: Drake Maye (fibula) is out again (coach Mike Vrabel, Boston Herald, Dec 14) and Tommy DeVito (ribs, chest) is Questionable after a limited Thursday, with Behren Morton next up (NFL Network, Dec 13). Patrick Mahomes (hamstring) was a full participant Thursday and expects to play (ESPN, Dec 17).",
 'ATL@WAS': "Washington grew from a 3.5 to a 5.5 point favorite: Atlanta is 3-10 and starts Andy Dalton for the injured Michael Penix Jr.; Washington's Brandon Aiyuk likely will not make his debut this week (ESPN, Dec 18).",
 'JAX@HOU': "Jaguars quarterback Trevor Lawrence (concussion) is ruled out and Quinn Ewers starts (Florida Times-Union and ESPN, Dec 18); Houston is a 3.5 point favorite, only half a point more than the opener.",
}
NEWS_TO = {
 'SEA@PHI': "The total fell from 43.5 to 39 with a backup quarterback starting for Philadelphia, which was shut out 27-0 in Week 14.",
 'CHI@BUF': "The total rose from the 51.5 lookahead to 56.5 with both teams 11-2 and Buffalo coming off a 40-37 win at Green Bay (ESPN, Dec 14); D'Andre Swift returns for Chicago (ESPN, Dec 17). The kickoff forecast has 18 mph wind, which our model counts against the total.",
 'BAL@PIT': "The total fell from 45.5 to 39.5 with Lamar Jackson on injured reserve and Pittsburgh scoring 9 points in its Monday loss at Jacksonville (ESPN, Dec 15). Kickoff wind is forecast near 16 mph.",
 'CIN@CAR': "The total rose from the 47.5 lookahead to 56: Carolina scored 52 in a 52-35 win over New Orleans with four Bryce Young touchdown passes, and Joe Burrow (ribs) led Friday's red zone work (FOX 19, Dec 18). No other news explains the move; the rest is market driven.",
 'ATL@WAS': "The total fell from 46.5 to 41.5 with Andy Dalton starting for Atlanta and Washington's rookie linebacker Sonny Styles leading a defense focused on the Falcons' run game (ESPN, Dec 18).",
 'NE@KC': "The total fell from 45.5 to 37.5 with New England down to its third quarterback and a forecast of 27 mph wind at Arrowhead, which our model counts against the total.",
 'DEN@LV': "The total rose from 41.5 to 45 after the Raiders allowed 41 points to the Chargers in Week 14; no other news found, market driven.",
 'MIA@GB': "The total fell from 45.5 to 42.5 with Miami's backup quarterback starting and a forecast of 17 mph wind at Lambeau Field.",
 'NO@TB': "The total fell from 45.5 to 42.5 with Spencer Rattler starting for New Orleans and Bucky Irving not expected for Tampa Bay.",
}
BQB = {
 'PHI': "Philadelphia starts Joe Milton III with Jalen Hurts on injured reserve (blood clots); Sirianni confirmed Milton as the starter on Dec 15 (NBC Sports Philadelphia). The Eagles are 4-9 and were shut out 27-0 at Indianapolis last week.",
 'BAL': "Baltimore starts Jacoby Brissett with Lamar Jackson (thumb) on injured reserve. Brissett threw for 303 yards and 3 TD in the 33-32 loss at Tampa Bay last week.",
 'PIT': "Pittsburgh starts Mason Rudolph, who went 19 of 30 for 231 yards and an interception in the 27-9 Monday loss at Jacksonville.",
 'JAX': "Jacksonville starts Quinn Ewers: Trevor Lawrence (concussion) is ruled out (coach Liam Coen via the Florida Times-Union and ESPN, Dec 18). The Jaguars are 9-4 and lean on Bhayshul Tuten and J.K. Dobbins in the run game.",
 'NE': "New England is without Drake Maye (fibula); Tommy DeVito (ribs, chest) is Questionable after a limited Thursday and Behren Morton starts if he cannot. Passing and receiving props are held until the starter is set.",
 'MIA': "Miami starts Kyle McCord again with Malik Willis (groin) on injured reserve and limited in practice (Miami Herald, Dec 16).",
 'NO': "New Orleans starts Spencer Rattler again; Tyler Shough (shoulder) is not throwing yet (Big 870, Dec 16).",
 'ATL': "Atlanta starts Andy Dalton for the injured Michael Penix Jr.; Dalton went 23 of 41 for 250 yards and 2 TD in last week's 27-13 loss at Cleveland.",
 'ARI': "Arizona starts Kedon Slovis again, with Carson Beck (back) as his backup (coach Mike LaFleur, Dec 16).",
 'LV': "Las Vegas starts rookie Fernando Mendoza, who went 17 of 33 for 211 yards in the 41-18 loss to the Chargers.",
}
QBQ = {'CIN': "Joe Burrow (ribs) is listed Questionable but led Friday's red zone work (FOX 19, Dec 18); our numbers use him.",
       'KC': "Patrick Mahomes (knee, hamstring) was a full participant Thursday and expects to play Monday (ESPN, Dec 17)."}
QBNEWS = {'SEA@PHI': "QB: Joe Milton III starts for Philadelphia (Hurts on IR)", 'BAL@PIT': "QBs: Brissett (Jackson on IR) and Rudolph start",
          'JAX@HOU': "QB: Quinn Ewers starts for Jacksonville (Lawrence out, concussion)", 'NE@KC': "QB: Maye out, DeVito Questionable",
          'NO@TB': "QB: Rattler starts for New Orleans (Shough out)", 'MIA@GB': "QB: McCord starts for Miami (Willis on IR)",
          'ATL@WAS': "QB: Dalton starts for Atlanta (Penix out)"}
