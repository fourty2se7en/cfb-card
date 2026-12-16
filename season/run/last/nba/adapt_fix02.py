# Nov 24: NBA now rows carry Odds API event ids while open rows carry espn_ ids; read.build keys by "away @ home" so one overwrote the other. Merge by key.
import sys; sys.path.insert(0,'/home/claude/season/nba/dec02/repo/odds'); sys.path.insert(0,'/home/claude/season/nba/dec02/repo/season')
import read as R
orig=R.build
def build(sport,day):
    rs=R.load(sport,day); out={}
    for eid,g in R.group(rs,lambda r:r['event_id']).items():
        pass
    # rebuild per key using rows grouped by away@home
    by={}
    for r in rs: by.setdefault(f"{r['away']} @ {r['home']}",[]).append(r)
    old=R.load
    for k,rr in by.items():
        R.load=lambda s,d,rr=rr: [dict(x,event_id='m') for x in rr]
        out.update(orig(sport,day))
    R.load=old
    return out
R.build=build
import adapt_nba
adapt_nba.R=R
adapt_nba.main(sys.argv[1],sys.argv[2])
