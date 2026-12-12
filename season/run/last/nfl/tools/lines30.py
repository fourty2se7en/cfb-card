"""Nov 28: t222.txt = adapt_football rows (times, rots, names) with every line replaced by the ESPN DraftKings read (dk_today.txt, repo scoreboard_ahead pulled 13:13Z Nov 28)."""
import re, shutil
W='/home/claude/season/nfl/nov30'
shutil.copy('/tmp/nfl30_adapt/t222.txt', W+'/t222_adapt.txt'); shutil.copy('/tmp/nfl28_adapt/odds_props.txt', W+'/odds_props.txt')
NM={'Denver Broncos':'DEN','Pittsburgh Steelers':'PIT','Atlanta Falcons':'ATL','Minnesota Vikings':'MIN','Baltimore Ravens':'BAL','Houston Texans':'HOU','New Orleans Saints':'NO','Cincinnati Bengals':'CIN','New York Giants':'NYG','Indianapolis Colts':'IND','Tennessee Titans':'TEN','Jacksonville Jaguars':'JAX','New York Jets':'NYJ','Miami Dolphins':'MIA','New England Patriots':'NE','Los Angeles Chargers':'LAC','Washington Commanders':'WAS','Arizona Cardinals':'ARI','Seattle Seahawks':'SEA','San Francisco 49ers':'SF','Las Vegas Raiders':'LV','Cleveland Browns':'CLE','Carolina Panthers':'CAR','Tampa Bay Buccaneers':'TB'}
dk={}
for r in open(W+'/dk_today.txt').read().splitlines()[1].split(';'):
    f=r.split(); dk[f[1]]=f
src=open(W+'/t222_adapt.txt').read().splitlines()[1].split(';')
out=[]; pend=None
fm=lambda x: x if str(x).startswith(('+','-')) else '+'+str(x)
for i in range(0,len(src),2):
    A=src[i].split(','); H=src[i+1].split(',')
    a,h=NM[A[3]],NM[H[3]]; f=dk[f'{a}@{h}']
    hs=float(f[3]); tot=f[5]
    sa=fm(f'{-hs:g}'); sh=fm(f'{hs:g}')
    A[4]=f'{sa}{fm(f[10])}'; H[4]=f'{sh}{fm(f[11])}'
    A[5]=f'Ov {tot}{fm(f[12])}'; H[5]=f'Un {tot}{fm(f[13])}'
    A[6]=fm(f[8]); H[6]=fm(f[9])
    out+= [','.join(A), ','.join(H)]
open(W+'/t222.txt','w').write('# ESPN DraftKings line (credit pause, one book): repo ESPN scoreboard and scoreboard_ahead DraftKings season data pull 16:20Z Nov 30 (9:20 AM Phoenix, odds/data/nfl/2026-11-30/now_1620); times and rotations from season/adapt_football.py (t222_adapt.txt)\n'+';'.join(out)+'\n')
print(';'.join(out)[:700])
