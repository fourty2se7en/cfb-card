import gzip,json,glob,collections,re
MAP={'NY':'NYK','SA':'SAS','UTAH':'UTA','NO':'NOP','GS':'GSW','WSH':'WAS'}
tm=collections.defaultdict(lambda: dict(g=0,pts=0)); pl=collections.defaultdict(lambda: dict(gp=0,st=0,pts=0,mn=0,last=None))
for f in sorted(glob.glob('/home/claude/cfb-card/season/data/espn/nba/2026-1*/boxscores.json.gz')):
    d=f.split('/')[-2]
    for e in json.load(gzip.open(f)).values():
        if e.get('status')!='STATUS_FINAL': continue
        for t in e.get('players',[]):
            ab=MAP.get(t['team']['abbreviation'],t['team']['abbreviation'])
            st=t['statistics'][0]; tp=0
            for a in st['athletes']:
                s=a.get('stats') or []
                if not s or s[0] in ('','--'): continue
                try: mn=float(s[0]); p=float(s[1])
                except: continue
                if mn<=0: continue
                n=a['athlete']['displayName']; k=(ab,n); q=pl[k]; q['gp']+=1; q['st']+=1 if a.get('starter') else 0; q['pts']+=p; q['mn']+=mn; q['last']=d; tp+=p
            tm[ab]['g']+=1; tm[ab]['pts']+=tp
txt=open('/home/claude/season/nba/dec02/in01c/injuries_raw.txt').read().splitlines()[1:]
for ln in txt:
    T,rest=ln.split(': ',1)
    for it in rest.split('; '):
        m=re.match(r'(.+?) (Out|Day-To-Day|Doubtful|Questionable|Suspended) \((.*)\)',it)
        if not m: print('??',it); continue
        n,s,inj=m.groups(); q=pl.get((T,n))
        if q: print(f"{T}|{n}|{s}|{inj}|gp {q['gp']} st {q['st']} mpg {q['mn']/q['gp']:.1f} ppg {q['pts']/q['gp']:.1f} share {100*q['pts']/tm[T]['pts']:.0f}% last {q['last']} teamG {tm[T]['g']}")
        else: print(f"{T}|{n}|{s}|{inj}|no games")
