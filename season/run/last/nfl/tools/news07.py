# Dec 7 MNF game day news and move reasons (exec'd by seed07.py). Starts from the Dec 6 text and updates DAL@SEA with the final Week 13 reports
# (ESPN injury feed repo read 17:13 UTC Dec 7), the Odds API median lines (18:47 UTC Dec 7), Action Network (Chrome ~11:55 AM Dec 7) and Open-Meteo (repo read 18:43 UTC Dec 7).
exec(open('/home/claude/season/nfl/dec06r2/tools/news06.py').read().replace('dec06r2', 'dec06r2'))
NEWS_SP.update({
 'DAL@SEA': "Dallas is without TE Jake Ferguson (knee, ankle), WR KaVontae Turpin (toe) and WR Jonathan Mingo (ankle), all ruled Out on the final report (Cowboys official site and The Dallas Morning News via ESPN injury feed Dec 4 to 6); Seattle is without RT Abraham Lucas (ankle) and DT Jarran Reed (toe), with G Anthony Bradford done for the season (Seahawks official site and FOX 13 via ESPN feed Dec 6) and rookie RB Jadarian Price lost to a torn ACL in Thursday's practice. Seattle went from -4.5 at the lookahead to -7 by Sunday as Sam Darnold kept the job, then back to -6 Monday as big money hit the Dallas moneyline (Action Network sharp report); a web search found no single report behind Monday's move from -7 to -6, so it reads as market driven.",
})
NEWS_TO.update({
 'DAL@SEA': "The total opened 48.5 at the lookahead and has sat at 51.5 since midweek; a web search (SI, VegasInsider previews) found no injury or weather report behind the climb, so it reads as market driven after Dallas's 39-38 Thanksgiving loss to Philadelphia (Dallas scores 31.2 and allows 29.2 a game). Wind 13.5 mph gusting to 33 is now forecast at Lumen Field (Open-Meteo, repo read 11:43 AM Phoenix Dec 7), which our model counts against the total.",
})
RAIN = set()
RTXT = {'SEA': 'Windy but mostly dry at Lumen Field (open air) at kickoff (Open-Meteo, repo read 11:43 AM Phoenix Dec 7: 48F, wind 13.5 mph gusting to 33, 24% rain). Effective wind about 20 mph is the validated wind Under signal and our model takes 3 points off the total for it; not a rain game.'}
BQB = {}
QBQ = {'SEA': "Sam Darnold starts for Seattle: no injury designation on the final report (Seahawks official site via ESPN feed Dec 6) and Mike Macdonald kept him as the starter after the Week 12 loss (FOX 13, Nov 30). Drew Lock is on IR (elbow surgery) and Jalen Milroe is QB2; Seattle signed Nick Mullens Dec 2.",
       'DAL': "Dak Prescott starts for Dallas with no injury designation (Cowboys official site via ESPN feed Dec 6)."}
QBNEWS = {'DAL@SEA': "QBs: Dak Prescott and Sam Darnold both carry no designation on the final reports (team sites via ESPN feed Dec 6); Dallas lost TE Jake Ferguson, WR KaVontae Turpin and WR Jonathan Mingo, Seattle RT Abraham Lucas and DT Jarran Reed (all Out)"}
