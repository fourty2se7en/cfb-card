import json,glob
V='/home/claude/season/ncaam/dec11/vhub/sports/ncaam'
R=[('DraftKings open, The Odds API median of books','Odds API median of books (open and now)'),('DraftKings opening total','Odds API median opening total'),('DraftKings total opened','Odds API median total opened'),('both books','the Odds API median of books'),('at DraftKings','at the Odds API median of books')]
n=0
for f in glob.glob(V+'/picks/2026-12-11_*')+glob.glob(V+'/games/2026-12-11_*'):
    s=open(f).read(); t=s
    for a,b in R: t=t.replace(a,b)
    if t!=s: open(f,'w').write(t); n+=1
print('fixed',n)
