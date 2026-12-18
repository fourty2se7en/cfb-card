import csv, gzip, json, re, statistics, collections, sys, glob
sys.path.insert(0,'/home/claude/cfb-card/season'); import t222_nhl as T
CODE=T.CODE; W='/home/claude/season/nhl/dec18/w/'; C='/home/claude/season/nhl/dec18/'
P_='/home/claude/season/nhl/dec18/w/pull/'
def dec(a): return a/100+1 if a>0 else 100/(-a)+1
def amer(d): return round((d-1)*100) if d>=2 else round(-100/(d-1))
def med(xs): return amer(statistics.median([dec(x) for x in xs]))
open(C+'teams_raw.txt','w').write(open(P_+'teams_raw_1218.txt').read())
fut=[l for l in open(C+'standings_raw.txt') if l[:4] in('CUP ','WEST','EAST')]
open(C+"standings_raw.txt","w").write(open(P_+"standings_raw_1218.txt").read().rstrip("\n")+"\n"+"".join(fut))
OUTP={'CHI':['Kane'],'MIN':['Kaprizov'],'COL':['MacKinnon']}  # Dec 18: ESPN injuries feed plus Daily Faceoff lines  # Dec 18: ESPN injuries feed plus Daily Faceoff lines (Kucherov and Pastrnak return)
sk=[]
for ln in open(P_+'skaters_raw_1218.txt'):
    m=re.match(r'(\w+): (.*)',ln.rstrip('\n'))
    if m and '|' in ln and m.group(1) in OUTP:
        ps=[p for p in m.group(2).split(' | ') if p.split(' ')[0] not in OUTP[m.group(1)]]
        ln=f"{m.group(1)}: {' | '.join(ps)}\n"
    sk.append(ln)
open(C+'skaters_raw.txt','w').write(''.join(sk))
def load(kind):
    fs=[x for x in glob.glob(f'/home/claude/cfb-card/odds/data/nhl/2026-12-18/{kind}_*.csv.gz') if 'periods' not in x]
    f=max(fs,key=lambda x: next(csv.DictReader(gzip.open(x,'rt')))['snap'])  # newest snap (file names are UTC HHMM and wrap at midnight)
    print('using',f)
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
TODAY=['CHI-OTT','NSH-NYR','DET-PHI','SEA-PIT','MTL-BUF','ANA-MIN','CAR-COL','NYI-VGK']
DK=board(load('open')); NOWB=board(load('now'))
if 'CHI-OTT' not in NOWB: NOWB['CHI-OTT']=board(load('close'))['CHI-OTT']  # started 11 AM before the run: last pregame close read
for k,v in DK.items():   # sign check vs moneyline: favorite must lay -1.5 (pick'em games within 10 cents exempt)
    fav_away=v['ml'][0]<v['ml'][1]
    if abs(abs(v['ml'][0])-abs(v['ml'][1]))>10 or (v['ml'][0]>0)!=(v['ml'][1]>0):
        if (v['pl'][0]<0)!=fav_away: print('SIGN FLIP CHECK',k,v)

DK={k:DK[k] for k in TODAY}; NOWB={k:NOWB[k] for k in TODAY}
json.dump(DK,open(W+'dk_open.json','w')); json.dump(NOWB,open(W+'dk_now.json','w'))
import os
if not os.path.exists(W+'an_raw.txt'):
    for k in TODAY: print(k,'open',DK[k],'now',NOWB[k])
    raise SystemExit('board only: an_raw.txt not read yet (Chrome)')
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
