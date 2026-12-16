import gzip,json,datetime
MAP={'NY':'NYK','SA':'SAS','UTAH':'UTA','NO':'NOP','GS':'GSW','WSH':'WAS'}
B='/home/claude/cfb-card/season/data/espn/nba/'
last={}
for day in ['2026-11-25','2026-11-26','2026-11-27','2026-11-28','2026-11-29','2026-11-30','2026-12-01','2026-12-02','2026-12-03','2026-12-04','2026-12-05','2026-12-06','2026-12-07','2026-12-08','2026-12-09','2026-12-10','2026-12-11','2026-12-12','2026-12-13','2026-12-14','2026-12-15']:
    for fn in ('scoreboard_final.json.gz','scoreboard.json.gz'):
        try: d=json.load(gzip.open(B+day+'/'+fn)); break
        except Exception: d=None
    if not d: continue
    for e in d['events']:
        c=e['competitions'][0]
        if not c['status']['type'].get('completed'): continue
        t={x['homeAway']:x for x in c['competitors']}
        h=MAP.get(t['home']['team']['abbreviation'],t['home']['team']['abbreviation']); a=MAP.get(t['away']['team']['abbreviation'],t['away']['team']['abbreviation'])
        hs,as_=int(t['home']['score']),int(t['away']['score'])
        last[h]=(day,'home',a,hs,as_); last[a]=(day,'away',h,as_,hs)
G=[('WAS','BOS'),('LAC','CHA'),('PHX','DET'),('GSW','IND'),('CLE','ORL'),('DAL','BKN'),('SAS','TOR'),('UTA','CHI'),('MIA','MEM'),('NYK','NOP'),('SAC','OKC'),('MIL','HOU'),('LAL','MIN')]
today=datetime.date(2026,12,16)
for a,h in G:
    for tm,where in ((a,'away'),(h,'home')):
        L=last.get(tm)
        if not L: print(f" '{tm}':'Rest unknown; {where} tonight.',"); continue
        day,ha,opp,us,them=L; dd=(today-datetime.date.fromisoformat(day)).days-1
        res=('beat' if us>them else 'lost')
        sc=f"{max(us,them)}-{min(us,them)}"
        loc= f"at home vs {opp}" if ha=='home' else f"at {opp}"
        if res=='beat' and ha=='home': txt=f"beat {opp} {sc} at home"
        elif res=='beat': txt=f"won {sc} at {opp}"
        elif ha=='home': txt=f"lost {sc} at home vs {opp}"
        else: txt=f"lost {sc} at {opp}"
        if dd==0:
            pre='Back-to-back at home' if (ha=='home' and where=='home') else 'Back-to-back with travel'
        else: pre={1:'One day off',2:'Two days off',3:'Three days off',4:'Four days off'}.get(dd,f'{dd} days off')
        print(f" '{tm}':'{pre}: {txt} on {day[5:]}; {where} tonight.',")
