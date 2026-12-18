# Dec 18: returning players per Daily Faceoff projected lines (Kucherov TBL line 1, Pastrnak BOS line 1, activated Dec 16)
import json,sys
sys.argv=['x']; exec(open('tools/lu1218.py').read().split("GJ=json.load")[0])
SW={('CGY-TBL','home'):('Scott Sabourin','Nikita Kucherov','TBL','Kucherov','Daily Faceoff projected line 1 and PP1 Dec 18; returns after missing every game since Nov 28'),
    ('STL-BOS','home'):('Alex Steeves','David Pastrnak','BOS','Pastrnak','activated from injured reserve Dec 16; Daily Faceoff projected line 1 Dec 18 (Scott McLaughlin)')}
for (k,s),(out_,in_,t,last,note) in SW.items():
    o=f'out/sports__nhl__games__2026-12-18_{k}.json'; g=json.load(open(o)); L=g['lineups'][s]
    if any(p['player']==in_ for p in L): continue
    c=[c for c in SKL[t] if c['last']==last][0]
    for p in L:
        if p['player']==out_: p['starter']=False; p['status']='Scratch (projected)'; p['note']=f'not on the Daily Faceoff projected lines Dec 18; {in_} returns'
    L.append({'player':in_,'pos':'RW','starter':True,'status':'Expected','rating':_rate(c),'strengths':['scoring'],'note':f"{note}; rating = league percentile of points and shots per 60 (repo skater logs), {c['season']['gp']} GP"})
    json.dump(g,open(o,'w'),indent=1); print(k,in_,_rate(c))
