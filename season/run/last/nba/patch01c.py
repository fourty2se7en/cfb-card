import json,glob
F='/home/claude/season/nba/dec02/run/final/'
S={'2026-12-01_IND-CLE_side_MODEL_ONLY_SPREAD':{
 'for':"Our model projects Cavaliers 119, Pacers 112, a 7.0 point Cleveland margin against the -5.5 opener, which gives 55% at -110 against 52.4% needed. Indiana is without Tyrese Haliburton (out since Oct 26) and T.J. McConnell is day-to-day. Sportradar gives Cleveland a 57.8% win chance at home, and 77% of spread tickets and 71% of the money are on the Cavaliers.",
 'against':"Action Network's sharp report shows Sharp Action on Indiana's spread, and DraftKings has moved from Indiana +5.5 to +3.5. Cleveland is without Evan Mobley (out since Nov 11) and has lost 3 straight, including 124-119 at home to Miami on Nov 29."},
 '2026-12-01_TOR-HOU_side_MODEL_ONLY_SPREAD':{
 'for':"Our model projects Rockets 113, Raptors 103, a 10.3 point Houston margin against the -7.5 opener, which gives 59% at -110 against 52.4% needed. Houston has won 4 straight (110-105 over the Lakers on Nov 30) and is 16-5; Toronto is 8-11 and without RJ Barrett (out since Nov 17) and Kawhi Leonard. Sportradar gives Houston a 66.2% win chance.",
 'against':"Houston is on the second night of a back-to-back. The line has moved against the pick: DraftKings went from Houston -7.5 to -5.5 with 79% of spread tickets on Houston, and Action Network shows Sharp Action on Toronto. Scottie Barnes scored 41 in Toronto's last game."},
 '2026-12-01_UTA-GSW_side_MODEL_ONLY_SPREAD':{
 'for':"Our model projects Warriors 114, Jazz 107, a 7.2 point Golden State margin against the -4.5 opener, which gives 59% at -110 against 52.4% needed. Utah is without Lauri Markkanen (out since Nov 6), Jaren Jackson Jr. and Svi Mykhailiuk (ruled out Dec 1). Sportradar gives Golden State a 62.5% win chance at home, and DraftKings has the Warriors at -4.5 after briefly sitting at -3.5.",
 'against':"Golden State is without Stephen Curry, and Brandin Podziemski (16.2 points), De'Anthony Melton and Gui Santos are day-to-day on the Dec 1 ESPN report. Action Network shows Sharp Action on Utah's spread, and the Northwest has been 3.0 points per game better than the Pacific against other divisions."}}
for did,v in S.items():
    p=F+f'sports_nba_picks__{did}.json'; d=json.load(open(p)); x=d.get('data',d); x['summary']=v; json.dump(d,open(p,'w'),indent=1)
    gid='_'.join(did.split('_')[:2]); g=F+f'sports_nba_games__{gid}.json'; d=json.load(open(g)); gg=d.get('data',d)
    if gg['picks']['side'].get('doc_id')==did: gg['picks']['side']['summary']=v
    else: print('game doc side not linked', gid, gg['picks']['side'].get('doc_id'))
    json.dump(d,open(g,'w'),indent=1)
print('patched',len(S))
