import sys, runpy
sys.path.insert(0,'/home/claude/cfb-card/odds'); sys.path.insert(0,'/home/claude/cfb-card/season')
import read as R
orig=R.build
def build(sport,day):
    rs=R.load(sport,day); out={}; by={}
    for r in rs: by.setdefault(f"{r['away']} @ {r['home']}",[]).append(r)
    old=R.load
    for k,rr in by.items():
        R.load=lambda s,d,rr=rr: [dict(x,event_id='m') for x in rr]
        try: out.update({k: v for v in orig(sport,day).values()})
        finally: R.load=old
    return out
R.build=build
sys.argv=['season_fill.py']+sys.argv[1:]
runpy.run_path('/home/claude/season/nba/dec06/season_fill.py', run_name='__main__')
