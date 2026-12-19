import csv,collections,sys
DN={'A':'Atlantic','M':'Metropolitan','C':'Central','P':'Pacific'}
div={r['team']:DN[r['div']] for r in csv.DictReader(open('w/pull/standings_raw_1219.txt'))}
upto=sys.argv[1]; out=sys.argv[2]
S=collections.defaultdict(lambda:[0,0,0,0,0])
for l in open('review/ng.txt'):
    f=l.strip().split('|')
    if len(f)<7 or f[1]>upto: continue
    a,h,ag,hg,lp=f[2],f[3],int(f[4]),int(f[5]),f[6]
    da,dh=div[a],div[h]
    if da==dh: continue
    for me,op,gf,ga in ((da,dh,ag,hg),(dh,da,hg,ag)):
        for k in (f'{me}>ALL',f'{me}>{op}'):
            s=S[k]; 
            if gf>ga: s[0]+=1
            elif lp=='REG': s[1]+=1
            else: s[2]+=1
            s[3]+=gf; s[4]+=ga
lines=[f"{k} {' '.join(map(str,v))}" for k,v in sorted(S.items())]
open(out,'w').write(f"# Out-of-division results this season (rebuilt Dec 19 from review/ng.txt through {upto}). Format: DIV>OPP W L OTL GF GA\n"+'\n'.join(lines)+'\n')
