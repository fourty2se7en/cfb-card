import re, json, sys
W='/home/claude/season/nhl/nov30/'
sys.path.insert(0, W)
GL={}
for ln in open(W+'skaters_raw.txt').read().split('GOALIES')[1].split('\n')[1:]:
    m=re.match(r'(\w+) (.*)',ln)
    if m: GL[m.group(1)]=[x.strip().split() for x in m.group(2).split(';')]
NAME={'Meriläinen':'Merilainen'}
SRC={}
G=[('OTT', 'NSH', 'Ullmark', 'Likely', 'Saros', 'Likely'), ('CAR', 'NYR', 'Bussi', 'Likely', 'Korpisalo', 'Confirmed'), ('CBJ', 'PIT', 'Talbot', 'Confirmed', 'Murashov', 'Confirmed'), ('PHI', 'TOR', 'Woll', 'Unconfirmed', 'Stolarz', 'Likely'), ('CHI', 'WPG', 'Commesso', 'Likely', 'Skinner', 'Confirmed'), ('MTL', 'UTA', 'Fowler', 'Confirmed', 'Vejmelka', 'Likely')]
import saves as SV
def gdesc(t,g):
    L=GL[t]; me=[x for x in L if x[0]==g][0]
    best=max(L,key=lambda x:(int(x[1]),SV.sv(t,x[0])))
    s=f"{g} ({me[1]} starts, {me[2]}, {me[3]} GAA, {me[4]})"
    if best[0]!=g: s+=f", a backup start: {t} No. 1 by starts is {best[0]} ({best[1]} starts, {best[4]})"
    else: s+=f", {t} No. 1"
    return s
INJ=json.load(open('/home/claude/season/nhl/nov30/w/inj.json'))
OUTN={'CHI':'Kane and Bedard','UTA':'Schmaltz'}
NOTES={}
CONF={'PHI-TOR':' Daily Faceoff lists Joseph Woll (Unconfirmed) for Philadelphia; RotoWire expects Dan Vladar. Neither is confirmed, so the card keeps Woll.'}
for a,h,ag,ast,hg,hst in G:
    k=f'{a}-{h}'
    st=f"{ag} {ast}, {hg} {hst} (Daily Faceoff and RotoWire, about 9:45 AM)"
    txt=gdesc(a,ag)+'; '+gdesc(h,hg)+'.'
    txt+=CONF.get(k,'')
    n=[('Goalie',st,txt)]
    outs=[x for x in INJ.get(k,[]) if x['status'] in ('Out','Injured Reserve','Suspension')]
    dtd=[x for x in INJ.get(k,[]) if x['status']=='Day-To-Day']
    key=[f"{OUTN[t]} ({t})" for t in (a,h) if t in OUTN]
    it=f"Out or injured reserve: " + ', '.join(f"{x['player']} ({x['team']})" for x in outs) + '.' if outs else 'No players listed out.'
    if dtd: it+=' Day to day: '+', '.join(f"{x['player']} ({x['team']})" for x in dtd)+'.'
    it+=(' Key absences in the model: '+', '.join(key)+'.') if key else ' No top 4 scorer out, so no model change.'
    n.append(('Injury','ESPN injuries feed, Nov 30',it))
    NOTES[k]=n
s=open(W+'render.py').read()
PUB={'OTT': '75% of moneyline tickets and 57% of the money on Ottawa, with Sharp Action on Ottawa', 'CAR': '92% of moneyline tickets and 95% of the money on Carolina', 'CBJ': '71% of moneyline tickets and 69% of the money on Pittsburgh, with Sharp Action on Pittsburgh', 'PHI': '73% of moneyline tickets and 85% of the money on Toronto, yet Sharp Action is lit on Philadelphia', 'CHI': '88% of moneyline tickets and 89% of the money on Winnipeg, yet Sharp Action is lit on Chicago', 'MTL': '59% of moneyline tickets but 90% of the money on Montreal (Big Money on Montreal)'}
new=("PRICED = [  # Nov 30 run (~9:55 AM): player props are owned by the props tasks\n]\nEXPERTS = {}\n"
 f"PUBLIC = {PUB!r}\n"
 f"NOTES = {NOTES!r}\n\n")
i=s.index('PRICED = ['); j=s.index('def esc(s)')
s=s[:i]+new+s[j:]
s=re.sub(r"READ_TIME = '[^']*'","READ_TIME = '9:55 AM'",s)
s=s.replace('Sat Nov 28, 2026','Mon Nov 30, 2026').replace('ESPN DraftKings read 7:40 AM Phoenix (credit pause)','ESPN DraftKings read 9:20 AM Phoenix (credit pause)').replace('NHL Slate Card · Nov 28','NHL Slate Card · Nov 30')
open(W+'render.py','w').write(s)
h=open(W+'hubdocs.py').read()
h=re.sub(r"D = '2026-11-28'; NOW = '[^']*'; DOW = 'Sat'; YD = '2026-11-27'","D = '2026-11-30'; NOW = '9:55 AM'; DOW = 'Mon'; YD = '2026-11-29'",h)
h=h.replace('/nov28/w','/nov30/w').replace("'2026-11-23' <= x['date']","'2026-11-23' <= x['date']")
AP='https://www.actionnetwork.com/picks/profile/'
def e(n,u,pick,mk,side,line,price,units,rec): return dict(name=n,platform='Action Network',pick=pick,market=mk,side=side,line=line,price=price,units=units,record=rec,url=AP+u)
EXP={'OTT-NSH': [{'name': 'Wags Wins', 'platform': 'Action Network', 'pick': 'OTT -129', 'market': 'Moneyline', 'side': 'OTT', 'line': None, 'price': -129, 'units': '1.61u', 'record': '28-28-1 -5.0u last 30 days', 'url': 'https://www.actionnetwork.com/picks/profile/wagsischasing'}], 'CAR-NYR': [{'name': 'tonysartori99', 'platform': 'Action Network', 'pick': 'CAR -1.5 +132', 'market': 'Puck line', 'side': 'CAR', 'line': -1.5, 'price': 132, 'units': '1u', 'record': '9-8-0 +3.7u last 30 days', 'list_url': 'https://www.actionnetwork.com/nhl/picks'}]}
h=re.sub(r"\nEXP = \{.*?\}  # Action Network expert picks[^\n]*\n", "\nEXP = "+repr(EXP)+"  # Action Network expert picks, read Nov 30 ~9:40 AM Phoenix (this run, Chrome)\n", h, flags=re.S)
h=re.sub(r"e\['pulled_at'\] = f'\{D\} ~[^']*'","e['pulled_at'] = f'{D} ~9:40 AM Phoenix'",h)
open(W+'hubdocs.py','w').write(h)
for f in ['hubx.py','extra_nov14.py','stdoc.py','b91_nov14.py']:
    t=open(W+f).read().replace("'2026-11-28'","'2026-11-30'"); open(W+f,'w').write(t)
t=open(W+'ttflag.py').read().replace('2026-11-28_','2026-11-30_'); open(W+'ttflag.py','w').write(t)
print('ok')
