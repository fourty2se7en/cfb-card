# Dec 11 trade (ESPN transactions): NOP acquired Michael Porter Jr. and Terance Mann from BKN for Trey Murphy III and Jordan Poole.
L=open('lineups13.txt').read().splitlines(); T={}
for i,ln in enumerate(L):
    if '#' in ln: t,r=ln.split('#',1); T[t]=(i,r.split(';'))
def mv(name,src,dst):
    i,a=T[src]; j,b=T[dst]; e=[x for x in a if x.split('~')[0]==name]
    if not e: print('not found',name); return
    a.remove(e[0]); b.append(e[0])
mv('Michael Porter Jr.','BKN','NOP'); mv('Trey Murphy III','NOP','BKN'); mv('Jordan Poole','NOP','BKN')
for t,(i,a) in T.items():
    a.sort(key=lambda x:-float(x.split('~')[1])); L[i]=t+'#'+';'.join(a)
open('lineups13.txt','w').write('\n'.join(L)+'\n'); print('moved')
