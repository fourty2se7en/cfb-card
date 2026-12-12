# Dec 6 game day news and move reasons (exec'd by seed06.py). Starts from the Dec 5 text and updates with the ESPN injury feed (repo read
# 13:12 UTC Dec 6), the Odds API median lines (15:09 UTC Dec 6), Action Network (Chrome ~8:20 AM Dec 6) and Open-Meteo (repo read 7:43 AM Phoenix Dec 6).
exec(open('/home/claude/season/nfl/dec05/tools/news05.py').read())
NEWS_SP.update({
 'SF@NYG': "Brock Purdy flew to New Jersey Saturday after missing the team flight for personal reasons, no longer carries an injury designation and will start (Mike Garafolo, NFL Network, and Dianna Russini, via ESPN injury feed Dec 6); Mac Jones (ankle, Questionable) is the backup. With Purdy back the spread went from San Francisco -7 Saturday to -7.5 this morning, and 73% of the spread money is on San Francisco.",
 'DET@ATL': "Michael Penix Jr. (back) is Questionable but expected to play barring a surprise (Jeremy Fowler, ESPN, via ESPN injury feed Dec 6); Andy Dalton starts if he cannot. The spread is Detroit -6.5, a point past Friday morning's -5.5 when the back injury was first reported, and 88% of the spread money is on Detroit.",
 'LAC@TB': "Justin Herbert (concussion) is expected to start after full practices Thursday and Friday (Adam Schefter, ESPN, via ESPN injury feed Dec 5); DJ Uiagalelei starts only if he is not cleared. The spread held at Tampa Bay -6; the swing from Tampa Bay +2.5 at the lookahead came while Herbert was out and Uiagalelei fumbled four times at New England.",
})
NEWS_TO.update({
 'DET@ATL': "The total is 54.5 now, back up a point from Saturday and 6 points above the 48.5 lookahead, with Penix expected to play; indoors, with sharp action and big money on the Over and 77% of the money on the Over.",
 'JAX@CHI': "The total fell another point to 42.5 (5 below the opener) with 91% rain and gusts to 32 mph forecast for Soldier Field (Open-Meteo, repo read 7:43 AM Dec 6); sharp action, big money, PRO systems and top experts show on the Under.",
 'CIN@CLE': "The total fell another point to 39.5 (6 below the opener) with 80% rain and wind 14 mph gusting to 37 forecast in Cleveland (Open-Meteo, Dec 6); sharp action, big money and PRO systems show on the Under.",
 'WAS@TEN': "The total fell another point to 41.5 (5 below the opener) with 92% rain and gusts to 29 mph in Nashville (Open-Meteo, Dec 6). Sharp action, big money and PRO systems sit on the Under.",
 'SF@NYG': "The total went from 46.5 to 47.5 with Purdy back; 78% of the money is on the Over.",
 'BUF@NE': "The total is 44.5 (44 Saturday), 4 below the lookahead opener after Maye's injury; dry and cold in Foxborough (0% rain, 38F, Open-Meteo Dec 6).",
 'HOU@PIT': "The total held at 36.5 (5 below the opener) with 87% rain and wind 16 mph gusting to 42 forecast for Sunday night (Open-Meteo, Dec 6); sharp action, big money, PRO systems and top experts all show on the Under.",
 'MIA@DEN': "The total is 37, 5.5 below the 42.5 opener, with Kyle McCord starting for Miami against Denver's defense; cold and calm in Denver (34F, Open-Meteo Dec 6).",
})
RAIN = {'CHI', 'TEN', 'PIT', 'CLE'}
RTXT = {'CHI': 'Rain is forecast at kickoff at Soldier Field (Open-Meteo, repo read 7:43 AM Phoenix Dec 6: 91%, 50F, wind 10 mph gusting to 32). Rain and gusty wind favor the run game and the Under and trim passing and receiving props; the total has fallen 5 points from the opener.',
        'TEN': 'Rain and strong gusts are forecast at kickoff in Nashville (Open-Meteo, Dec 6: 92%, 70F, wind 8 mph gusting to 29). Rain trims the passing game and favors the Under; the total fell another point to 41.5.',
        'PIT': 'Rain and wind are forecast for Sunday night in Pittsburgh (Open-Meteo, Dec 6: 87%, 58F, wind 16 mph gusting to 42). That is the validated wind Under signal and favors the run game; the total sits at 36.5.',
        'CLE': 'Rain and high wind are forecast at kickoff in Cleveland (Open-Meteo, Dec 6: 80%, 60F, wind 14 mph gusting to 37). Wind over 10 mph is the validated wind Under signal; it hurts the passing game behind Shedeur Sanders and the kicking game; the total fell to 39.5.',
        'DEN': 'Cold at kickoff in Denver (Open-Meteo, Dec 6: 34F, calm wind, no rain): not a rain game.',
        'NYG': 'Dry and cold at MetLife Stadium (Open-Meteo, Dec 6: 45F, 2% rain, wind 8 mph gusting to 22): not a rain game.',
        'TB': 'Warm and dry in Tampa (Open-Meteo, Dec 6: 82F, wind 8 mph, no rain): not a rain game.',
        'NE': 'Dry and cold in Foxborough (Open-Meteo, Dec 6: 38F, wind 5 mph, no rain): not a rain game.'}
BQB.pop('SF', None)
QBQ['SF'] = "Brock Purdy starts for San Francisco: he missed the team flight Friday for personal reasons, joined the team in New Jersey Saturday and has no injury designation (Mike Garafolo, NFL Network, and Dianna Russini, via ESPN injury feed Dec 6). Mac Jones (ankle, Questionable) is the backup. The model no longer takes the QB1 out value off San Francisco."
QBQ['LAC'] = "Justin Herbert (concussion) is expected to start (Adam Schefter, ESPN, via ESPN injury feed Dec 5) after full practices Thursday and Friday; DJ Uiagalelei starts only if he is not cleared. The model has Herbert starting."
QBQ['ATL'] = "Michael Penix Jr. (back) is Questionable but expected to play barring a surprise (Jeremy Fowler, ESPN, via ESPN injury feed Dec 6); Andy Dalton starts if he cannot. The model keeps Penix."
QBQ['CIN'] = "Joe Burrow (ankle) is Questionable but expected to play at Cleveland (Geoff Hobson, Bengals official site); Cincinnati elevated QB Sean Clifford from the practice squad Saturday for depth (ESPN feed Dec 5)."
QBNEWS = {'SF@NYG': "San Francisco QB: Brock Purdy joined the team Saturday and starts, no designation (NFL Network Garafolo and Russini via ESPN feed Dec 6)",
          'LAC@TB': "Chargers QB: Justin Herbert (concussion) expected to start (ESPN Schefter via ESPN feed Dec 5)",
          'PHI@ARI': "Arizona QB: Kedon Slovis makes his first NFL start, Carson Beck Out (Cardinals official site Dec 4)",
          'CIN@CLE': "Cincinnati QB: Joe Burrow (ankle) Questionable, expected to play (Bengals official site)",
          'DET@ATL': "Atlanta QB: Michael Penix Jr. (back) Questionable, expected to play barring a surprise (ESPN Fowler via ESPN feed Dec 6)"}
