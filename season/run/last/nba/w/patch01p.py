import json
p='/home/claude/season/nba/dec02/run/preview_out.json'; o=json.load(open(p))
S={'2026-11-30_2026-12-01_MIN-POR_side_MODEL_ONLY_SPREAD':dict(
 **{'for':"Our model has Minnesota by 0.6 at Portland, so the +3.5 opener gives 63% at -110 against 52.4% needed. The market has moved the same way: DraftKings opened Minnesota +3.5 and is +2.5 now, and Action Network shows Big Money on the Minnesota moneyline (85% of the money on 24% of the tickets). Minnesota's defense allows 104.5 points per 100 possessions this season, best in this matchup, against Portland's 109.4.",
    'against':"Action Network's sharp report shows Sharp Action on Portland's spread. Portland just got Ja Morant back (24 points and 10 assists in the Nov 29 win over New Orleans), and Sportradar gives Portland a 58.8% win chance at home. Minnesota is still without Anthony Edwards, and LaMelo Ball (ankle) is day-to-day; Portland's Damian Lillard and Deni Avdija are day-to-day too."}),
 '2026-11-30_2026-12-01_UTA-GSW_side_MODEL_ONLY_SPREAD':dict(
 **{'for':"Our model has Golden State by 6.7 at home against the -4.5 opener, which gives 57% at -110 against 52.4% needed. Utah is without Lauri Markkanen (out since Nov 6) and Jaren Jackson Jr., and its net rating this season is -6.0 against Golden State's -0.1. Sportradar gives Golden State a 60.9% win chance.",
    'against':"The money is on Utah: Action Network shows Sharp Action and Big Money on the Jazz spread, 74% of the spread money on Utah, and DraftKings has moved from Golden State -4.5 to -3.5. Golden State is without Stephen Curry (targeting a Dec 7 or Dec 10 return, ESPN), Kristaps Porzingis and Jimmy Butler III, and Utah beat Phoenix 112-105 in its last game."})}
for k,v in S.items():
    x=o['sports/nba/preview'][k]; x['summary']=v
    gid=x['game_id']; g=o['sports/nba/games'][gid]
    if g['picks']['side'].get('doc_id')==k: g['picks']['side']['summary']=v
json.dump(o,open(p,'w'),indent=1); print('patched',len(S))
