import re
MAP={}
def rd(fn):
    out={}
    s=open(fn).read().split('## nba')[1].split('## ')[0]
    for ln in s.strip().splitlines():
        f=ln.split('|')
        if len(f)<8: continue
        a,h=MAP.get(f[0],f[0]),MAP.get(f[1],f[1])
        S=re.search(r':(\d+)/(\d+)',f[4]); M=re.search(r':(\d+)/(\d+)',f[5]); T=re.search(r':(\d+)/(\d+)',f[6])
        if not(S and M and T): continue
        out[(a,h)]=f"S{S.group(1)}/{S.group(2)};M{M.group(1)}/{M.group(2)};O{T.group(1)}/{T.group(2)};N{f[3]}"
    return out
SRC={'2026-11-30':rd('/home/claude/season/nba/nov30/an/splits.txt'),'2026-12-01':rd('/home/claude/season/nba/dec02/an/splits.txt')}
L=open('season/an_odds.txt').read().splitlines(); n=0
for i,ln in enumerate(L):
    f=ln.split('|')
    if f[0] in SRC and f[6].endswith('N0'):
        v=SRC[f[0]].get((f[1],f[2]))
        if v: f[6]=v; L[i]='|'.join(f); n+=1
        else: print('miss',f[:3])
open('season/an_odds.txt','w').write('\n'.join(L)+'\n'); print('filled',n)
