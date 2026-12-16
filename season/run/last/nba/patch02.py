import json,glob
F='/home/claude/season/nba/dec02/run/final/'
S={'2026-12-02_IND-ATL_total_NBA_TOT_MOVE':{
 'for':"The total has fallen from 230.5 to 227.5 at DraftKings with 78% of the money on the Under against 56% of the tickets, and Action Network shows Sharp Action and Big Money on the Under. Our model projects Hawks 117, Pacers 109, a 225.3 total against the 230.5 opener, which gives the Under 61% at -110 against 52.4% needed. Both teams are on the second night of a back-to-back with travel (Indiana won 124-107 at Cleveland, Atlanta lost 105-100 at Miami on Dec 1), Tyrese Haliburton is listed out for rest after his 15 minute return, and Atlanta is still without CJ McCollum.",
 'against':"Atlanta plays at the league's second fastest pace (102.0 possessions a game this season) and two of Indiana's last five games went over 230 (245 and 231). Indiana allows 14.5 threes a game, 27th in the league (Pickswise), and 44% of the tickets are on the Over."},
 '2026-12-02_ORL-DAL_total_NBA_TOT_MOVE':{
 'for':"Action Network shows Sharp Action on the Under, and the total has slipped from 220.5 to 219.5 at DraftKings even with 74% of the tickets on the Over. Our model projects Mavericks 110, Magic 108, a 217.7 total against the 220.5 opener, which gives the Under 56% at -106 against 51.5% needed. Three of Orlando's last five games stayed at 212 or lower (212, 190, 207), and Orlando is still without Paolo Banchero (out since Oct 23).",
 'against':"74% of the tickets and 62% of the money are on the Over, and Action Network experts Brandon Kravitz and Buckets Podcast back the Over (218). Four of Dallas's last five games reached 221 or more, and Orlando comes in on two days of rest."},
 '2026-12-02_SAC-PHX_total_NBA_TOT_MOVE':{
 'for':"The total has dropped 4 points from 225.5 to 221.5 at DraftKings with 63% of the money on the Under, and Action Network shows Sharp Action on the Under. Our model projects Suns 118, Kings 102, a 219.7 total against the 225.5 opener, which gives the Under 63% at -110 against 52.4% needed. Phoenix is on the second night of a back-to-back after scoring 94 at home against the Clippers on Dec 1, and Sacramento (2-18) is without Zach LaVine (20.3 points, out since Nov 23).",
 'against':"Sacramento allows 119.9 points per 100 possessions, 30th in the league, and two of its last five games reached 230 or more (230 and 239). 51% of the tickets are on the Over, and CBS Sports' staff pick is Over 221.5."}}
for did,v in S.items():
    p=F+f'sports_nba_picks__{did}.json'; d=json.load(open(p)); x=d.get('data',d); x['summary']=v; json.dump(d,open(p,'w'),indent=1)
    gid='_'.join(did.split('_')[:2]); g=F+f'sports_nba_games__{gid}.json'; d=json.load(open(g)); gg=d.get('data',d)
    sl='total' if '_total_' in did else 'side'
    if gg['picks'][sl].get('doc_id')==did: gg['picks'][sl]['summary']=v
    else: print('not linked', gid)
    json.dump(d,open(g,'w'),indent=1)
print('patched',len(S))
