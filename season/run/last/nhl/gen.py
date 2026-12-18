import csv, gzip, json, re, statistics, collections, sys, shutil
sys.path.insert(0,'/home/claude/cfb-card/season'); import t222_nhl as T
CODE=T.CODE; W='/home/claude/season/nhl/nov30/w/'; C='/home/claude/season/nhl/nov30/'
R='/home/claude/cfb-card/season/data/nhl/2026-11-30/'
def dec(a): return a/100+1 if a>0 else 100/(-a)+1
def amer(d): return round((d-1)*100) if d>=2 else round(-100/(d-1))
def med(xs): return amer(statistics.median([dec(x) for x in xs]))
# t222: drop the stale duplicate LAK-MTL (open-only event)
L=open(C+'t222.txt').read().split('\n'); seen=set(); out=[L[0]]
for ln in L[1:]:
    if not ln.strip(): continue
    t=ln.split(':')[0]
    if t in seen: continue
    seen.add(t); out.append(ln)
open(C+'t222.txt','w').write('\n'.join(out)+'\n')
# data files
shutil.copy(R+'teams_raw.txt',C+'teams_raw.txt')
fut=[l for l in open(C+'standings_raw.txt') if l[:4] in('CUP ','WEST','EAST')]
open(C+"standings_raw.txt","w").write(open(R+"standings_raw.txt").read().rstrip("\n")+"\n"+"".join(fut))
OUTP={'NYR':['Dorofeyev'],'CHI':['Kane','Bedard'],'UTA':['Schmaltz']}
sk=[]
for ln in open(R+'skaters_raw.txt'):
    m=re.match(r'(\w+): (.*)',ln.rstrip('\n'))
    if m and '|' in ln and m.group(1) in OUTP:
        ps=[p for p in m.group(2).split(' | ') if p.split()[0] not in OUTP[m.group(1)]]
        ln=f"{m.group(1)}: {' | '.join(ps)}\n"
    sk.append(ln)
open(C+'skaters_raw.txt','w').write(''.join(sk))
rows=list(csv.DictReader(gzip.open('/home/claude/cfb-card/odds/data/nhl/2026-11-30/open_1413.csv.gz','rt')))
E_=collections.defaultdict(lambda: collections.defaultdict(list))
for r in rows:
    a,h=CODE[r['away']],CODE[r['home']]; k=f'{a}-{h}'
    E_[k][(r['market'],CODE.get(r['outcome'],r['outcome']),r['point'])].append(int(float(r['price'])))
DK={}
for k,m in E_.items():
    a,h=k.split('-')
    ml=(med(m[('h2h',a,'')]),med(m[('h2h',h,'')]))
    pts=collections.Counter(p for (mk,o,p) in m if mk=='spreads' and o==a)
    ap=max(pts,key=lambda p:len(m[('spreads',a,p)]))
    hpk=next(p for (mk,o,p) in m if mk=='spreads' and o==h and float(p)==-float(ap))
    pl=(float(ap),med(m[('spreads',a,ap)]),med(m[('spreads',h,hpk)]))
    tl=collections.Counter(p for (mk,o,p) in m if mk=='totals' and o=='Over')
    tp=max(tl,key=lambda p:len(m[('totals','Over',p)]))
    DK[k]={'ml':ml,'pl':pl,'total':(float(tp),med(m[('totals','Over',tp)]),med(m[('totals','Under',tp)]))}
json.dump(DK,open(W+'dk_open.json','w'))
AMAP={'NJ':'NJD','LA':'LAK','SJ':'SJS','TB':'TBL'}
c=lambda x: AMAP.get(x,x)

raw=open(W+'an_raw.txt').read().split('## ')
P={}
for blk in raw[1:]:
    hd,*ls=blk.strip().split('\n'); k0=hd.split()[0]
    for ln in ls:
        f=ln.split('|'); P.setdefault(f'{f[0]}-{f[1]}',{})[k0]=[float(x) for x in f[2:]]
NOW={}
for ln in open(C+'t222.txt').read().split('\n')[1:]:
    mm=re.match(r'(\w+): \S+ \S+ \| ([OU])([\d.]+)',ln)
    if mm: NOW[mm.group(1)]=float(mm.group(3))
NK={'Kings':'LAK','Golden Knights':'VGK','Maple Leafs':'TOR','Oilers':'EDM','Flames':'CGY','Penguins':'PIT','Senators':'OTT','Panthers':'FLA','Devils':'NJD','Blue Jackets':'CBJ','Hurricanes':'CAR','Lightning':'TBL','Jets':'WPG','Bruins':'BOS','Flyers':'PHI','Capitals':'WSH','Rangers':'NYR','Sabres':'BUF','Blues':'STL','Islanders':'NYI','Canucks':'VAN','Red Wings':'DET','Predators':'NSH','Stars':'DAL','Mammoth':'UTA','Wild':'MIN','Canadiens':'MTL','Avalanche':'COL','Blackhawks':'CHI','Kraken':'SEA','Sharks':'SJS','Ducks':'ANA'}
SHARP={m:open(W+'sharp_'+m+'.txt').read() for m in ('ml','spread','total')}
NMS={'SA':'Sharp Action','BM':'Big Money','PS':'PRO Systems'}
SIG={'ml':{},'spread':{},'total':{}}
for mk,txt in SHARP.items():
    for ln in txt.strip().split('\n'):
        if not ln.strip(): continue
        tm,rest=ln.split(' SA',1); a_,h_=tm.split('/'); k=f'{NK[a_]}-{NK[h_]}'
        for p_ in ('SA'+rest).split():
            code,fl=p_[:2],p_[2:]
            if code not in NMS or 'Y' not in fl: continue
            SIG[mk].setdefault(k,{})[NMS[code]]=('O' if fl[0]=='Y' else 'U') if mk=='total' else ('A' if fl[0]=='Y' else 'H')
AN={}
for k in DK:
    a,h=k.split('-'); p=P[k]
    AN[k]=dict(ml_open=tuple(DK[k]['ml']), bets=int(p['ml'][0]), money=int(p['ml'][2]), pl_bets=int(p['spread'][0]), pl_money=int(p['spread'][2]),
       tot_open=DK[k]['total'][0], tot_now=NOW.get(a), o_bets=int(p['total'][0]), o_money=int(p['total'][2]),
       sig_ml=SIG['ml'].get(k,{}), sig_pl=SIG['spread'].get(k,{}), sig_tot=SIG['total'].get(k,{}), n_bets=0, an_open_total=p['total'][4])
json.dump(AN,open(W+'an.json','w'),indent=0)
for k,v in AN.items(): print(k,v)
print(DK)
