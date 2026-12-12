import csv, gzip, json, re, statistics, collections, sys, glob
sys.path.insert(0,'/home/claude/cfb-card/season'); import t222_nhl as T
CODE=T.CODE; W='/home/claude/season/nhl/dec12/w/'; C='/home/claude/season/nhl/dec12/'
P_='/home/claude/season/nhl/dec12/w/pull/'
def dec(a): return a/100+1 if a>0 else 100/(-a)+1
def amer(d): return round((d-1)*100) if d>=2 else round(-100/(d-1))
def med(xs): return amer(statistics.median([dec(x) for x in xs]))
open(C+'teams_raw.txt','w').write(open(P_+'teams_raw_1212.txt').read())
fut=[l for l in open(C+'standings_raw.txt') if l[:4] in('CUP ','WEST','EAST')]
open(C+"standings_raw.txt","w").write(open(P_+"standings_raw_1212.txt").read().rstrip("\n")+"\n"+"".join(fut))
OUTP={'NJD':['Bratt'],'BOS':['Pastrnak','Lindholm'],'TBL':['Kucherov','Hagel'],'UTA':['Sergachev'],'CHI':['Kane'],'WSH':['Chychrun'],'COL':['MacKinnon'],'VAN':['Pettersson']}
sk=[]
for ln in open(P_+'skaters_raw_1212.txt'):
    m=re.match(r'(\w+): (.*)',ln.rstrip('\n'))
    if m and '|' in ln and m.group(1) in OUTP:
        ps=[p for p in m.group(2).split(' | ') if p.split(' ')[0] not in OUTP[m.group(1)]]
        ln=f"{m.group(1)}: {' | '.join(ps)}\n"
    sk.append(ln)
open(C+'skaters_raw.txt','w').write(''.join(sk))
def load(kind):
    f=sorted(x for x in glob.glob(f'/home/claude/cfb-card/odds/data/nhl/2026-12-12/{kind}_*.csv.gz') if 'periods' not in x)[-1]
    return list(csv.DictReader(gzip.open(f,'rt')))
def board(rows):
    E_=collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        a,h=CODE[r['away']],CODE[r['home']]; k=f'{a}-{h}'
        E_[k][(r['market'],CODE.get(r['outcome'],r['outcome']),r['point'])].append(int(float(r['price'])))
    DK={}
    for k,m in E_.items():
        a,h=k.split('-')
        ml=(med(m[('h2h',a,'')]),med(m[('h2h',h,'')]))
        ap=next(p for (mk,o,p) in m if mk=='spreads' and o==a)
        hpk=next(p for (mk,o,p) in m if mk=='spreads' and o==h)
        pl=(float(ap),med(m[('spreads',a,ap)]),med(m[('spreads',h,hpk)]))
        tp=max((p for (mk,o,p) in m if mk=='totals' and o=='Over'), key=lambda p: len(m[('totals','Over',p)]))
        DK[k]={'ml':ml,'pl':pl,'total':(float(tp),med(m[('totals','Over',tp)]),med(m[('totals','Under',tp)]))}
    return DK
DK=board(load('open')); NOWB=board(load('now'))
for k,v in DK.items():   # sign check vs moneyline: favorite must lay -1.5
    fav_away=v['ml'][0]<v['ml'][1]
    assert (v['pl'][0]<0)==fav_away, ('flip',k,v)

raw=open(W+'an_raw.txt').read().split('## ')
P={}
for blk in raw[1:]:
    hd,*ls=blk.strip().split('\n'); k0=hd.split()[0]
    for ln in ls:
        if not ln.strip(): continue
        f=ln.split('|'); P.setdefault(f'{f[0]}-{f[1]}',{})[k0]=[float(x) for x in f[2:]]
NOW={}
for ln in open(C+'t222.txt').read().split('\n')[1:]:
    mm=re.match(r'(\w+): \S+ \S+ \| ([OU])([\d.]+)',ln)
    if mm: NOW[mm.group(1)]=float(mm.group(3))
NK={'Kings':'LAK','Golden Knights':'VGK','Maple Leafs':'TOR','Oilers':'EDM','Flames':'CGY','Penguins':'PIT','Senators':'OTT','Panthers':'FLA','Devils':'NJD','Blue Jackets':'CBJ','Hurricanes':'CAR','Lightning':'TBL','Jets':'WPG','Bruins':'BOS','Flyers':'PHI','Capitals':'WSH','Rangers':'NYR','Sabres':'BUF','Blues':'STL','Islanders':'NYI','Canucks':'VAN','Red Wings':'DET','Predators':'NSH','Stars':'DAL','Mammoth':'UTA','Wild':'MIN','Canadiens':'MTL','Avalanche':'COL','Blackhawks':'CHI','Kraken':'SEA','Sharks':'SJS','Ducks':'ANA'}
NMS={'SA':'Sharp Action','BM':'Big Money','PS':'PRO Systems'}
SIG={'ml':{},'spread':{},'total':{}}
for mk in ('ml','spread','total'):
    for ln in open(W+'sharp_'+mk+'.txt').read().strip().split('\n'):
        if not ln.strip(): continue
        tm,rest=ln.split(' SA',1); a_,h_=tm.split('/'); k=f'{NK[a_]}-{NK[h_]}'
        for p_ in ('SA'+rest).split():
            code,fl=p_[:2],p_[2:]
            if code not in NMS or 'Y' not in fl: continue
            SIG[mk].setdefault(k,{})[NMS[code]]=('O' if fl[0]=='Y' else 'U') if mk=='total' else ('A' if fl[0]=='Y' else 'H')
AN={}
TODAY=['NJD-BOS','MTL-CBJ','PIT-TBL','WPG-MIN','ANA-BUF','VGK-TOR','EDM-OTT','FLA-DET','UTA-CHI','STL-DAL','WSH-COL','NSH-SEA','VAN-LAK']
DK={k:DK[k] for k in TODAY}; NOWB={k:NOWB[k] for k in TODAY}
for k in DK:
    a,h=k.split('-'); p=P.get(k,{})
    ml=p['ml']; sp=p['spread']; to=p['total']
    AN[k]=dict(ml_open=tuple(DK[k]['ml']), bets=int(ml[0]), money=int(ml[2]),
       pl_bets=int(sp[0]) if sp else 50, pl_money=int(sp[2]) if sp else 50,
       tot_open=DK[k]['total'][0], tot_now=NOW.get(a), o_bets=int(to[0]) if to else 50, o_money=int(to[2]) if to else 50,
       sig_ml=SIG['ml'].get(k,{}), sig_pl=SIG['spread'].get(k,{}), sig_tot=SIG['total'].get(k,{}), n_bets=0, an_open_total=DK[k]['total'][0])
json.dump(DK,open(W+'dk_open.json','w')); json.dump(NOWB,open(W+'dk_now.json','w'))
json.dump(AN,open(W+'an.json','w'),indent=0)
for k,v in AN.items(): print(k,v)
