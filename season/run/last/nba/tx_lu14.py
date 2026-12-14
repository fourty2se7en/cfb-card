# Dec 11 trade (ESPN transactions): NOP acquired Michael Porter Jr. and Terance Mann from BKN for Trey Murphy III and Jordan Poole.
# lineups.py already files them with their new teams (one game each, Dec 13), but their last-5 minutes show 7. Use the Dec 13 minutes with the new team.
L=open('w/lineups14.txt').read().splitlines(); T={}
for i,ln in enumerate(L):
    if '#' in ln: t,r=ln.split('#',1); T[t]=(i,r.split(';'))
def setm(team,name,mpg,fallback=None):
    i,a=T[team]; e=[x for x in a if x.split('~')[0]==name]
    if e:
        f=e[0].split('~'); f[1]=str(mpg); a[a.index(e[0])]='~'.join(f)
    elif fallback: a.append(fallback)
    else: print('missing',name)
setm('BKN','Trey Murphy III',34); setm('NOP','Michael Porter Jr.',34)
setm('BKN','Jordan Poole',8,"Jordan Poole~8~59~ST~~")
for t,(i,a) in T.items():
    a.sort(key=lambda x:-float(x.split('~')[1])); L[i]=t+'#'+';'.join(a)
open('w/lineups14.txt','w').write('\n'.join(L)+'\n'); print('adjusted')
