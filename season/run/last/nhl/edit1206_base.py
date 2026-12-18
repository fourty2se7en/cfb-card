import re, json, sys
W='/home/claude/season/nhl/dec06/'
sys.path.insert(0, W)
AN=json.load(open(W+'w/an.json')); DK=json.load(open(W+'w/dk_open.json'))
G=[('COL','NYR','5:00 PM','Madison Square Garden','Wedgewood','Unconfirmed','Garand','Unconfirmed'),
   ('TOR','CAR','5:00 PM','Lenovo Center','Stolarz','Confirmed','Bussi','Confirmed'),
   ('TBL','OTT','5:00 PM','Canadian Tire Centre','Vasilevskiy','Likely','Ullmark','Confirmed'),
   ('WPG','VGK','5:00 PM','T-Mobile Arena','Skinner','Likely','Hart','Likely'),
   ('PHI','MIN','6:00 PM','Grand Casino Arena','Woll','Confirmed','Gustavsson','Likely'),
   ('UTA','LAK','8:00 PM','Crypto.com Arena','Vejmelka','Confirmed','Forsberg','Confirmed'),
   ('DAL','VAN','8:00 PM','Rogers Arena','Oettinger','Confirmed','Lankinen','Likely')]
SR={('COL','NYR'):42.4,('TOR','CAR'):71.2,('TBL','OTT'):58.0,('WPG','VGK'):59.1,('PHI','MIN'):64.2,('UTA','LAK'):49.7,('DAL','VAN'):22.6}
NM={'COL':'Colorado Avalanche','NYR':'New York Rangers','TOR':'Toronto Maple Leafs','CAR':'Carolina Hurricanes','TBL':'Tampa Bay Lightning','OTT':'Ottawa Senators','WPG':'Winnipeg Jets','VGK':'Vegas Golden Knights','PHI':'Philadelphia Flyers','MIN':'Minnesota Wild','UTA':'Utah Mammoth','LAK':'Los Angeles Kings','DAL':'Dallas Stars','VAN':'Vancouver Canucks'}
OUT={'COL':[('MacKinnon',20,30,'injured reserve, lower body (placed Nov 28, ESPN injuries feed Dec 5)'),('Necas',24,29,'out (ESPN injuries feed Dec 5)')],
     'CAR':[('Svechnikov',27,24,'out Saturday vs Toronto (ESPN injuries feed Dec 5)')],
     'TBL':[('Kucherov',26,33,'out (ESPN injuries feed Dec 5)'),('Hagel',22,25,'injured reserve, lower body, placed Saturday (ESPN injuries feed Dec 5)')],
     'VGK':[('Stone',27,23,'out (ESPN injuries feed Dec 4)')],
     'UTA':[('Sergachev',28,26,'injured reserve, lower body (placed Nov 30, ESPN injuries feed)')],
     'VAN':[('Pettersson',24,23,'injured reserve, upper body, misses at least two games (ESPN injuries feed Dec 3)')]}
s=open(W+'model.py').read()
i=s.index('GAMES = ['); j0=s.index('REPL_PPG')
new=("GAMES = [  # away, home, puck drop Phoenix, venue, away goalie, status, home goalie, status (Daily Faceoff and RotoWire read Sat Dec 5 ~1:40 PM Phoenix (Chrome); stronger status of the two kept)\n"
 + ''.join(f"    {g!r},\n" for g in G) + "]\n"
 + f"T222KEY = {{t:t for t in {sum([[g[0],g[1]] for g in G],[])!r}}}\n"
 + f"NAMES = {NM!r}\n"
 + "# Key absences (confirmed out tonight): team -> [(player, games played, points, note)]. Daily input from injury news.\n"
 + f"OUT = {OUT!r}  # Dec 5: ESPN injuries feed (repo pull Dec 5) plus NHL API last game dates\n")
s=s[:i]+new+s[j0:]
s=re.sub(r"SR = \{.*\n", f"SR = {SR!r}  # Sportradar home win %, read Dec 5 ~1:45 PM Phoenix (Sportradar via sports data tool)\n", s)
open(W+'model.py','w').write(s)
s=open(W+'signals.py').read()
i=s.index('AN = {'); j=s.index('WEIGHTS =')
an="AN = {  # Action Network public betting and sharp report read Sat Dec 5 ~1:35 PM Phoenix (Chrome, PRO): moneyline, puck line and total splits; ml_open = Odds API median of books opener (7:13 AM); tot_now = Odds API median of books 1:30 PM\n"
for k,v in AN.items():
    v=dict(v); v['ml_open']=tuple(v['ml_open']); v.pop('n_bets'); v.pop('an_open_total')
    an+=f" {k!r}: dict({', '.join(f'{a}={b!r}' for a,b in v.items())}),\n"
an+="}\nDK = {  # second source: Odds API median of books opener (7:13 AM Phoenix Dec 5)\n"
for k,v in DK.items(): an+=f" {k!r}: {{'ml': {tuple(v['ml'])!r}, 'pl': {tuple(v['pl'])!r}, 'total': {tuple(v['total'])!r}}},\n"
an+="}\n"
s=s[:i]+an+s[j:]
open(W+'signals.py','w').write(s)
GL={}
for ln in open(W+'skaters_raw.txt').read().split('GOALIES')[1].split('\n')[1:]:
    m=re.match(r'(\w+) (.*)',ln)
    if m: GL[m.group(1)]=[x.strip().split() for x in m.group(2).split(';')]
import saves as SV
def gdesc(t,g):
    L=GL[t]; me=[x for x in L if x[0]==g][0]
    best=max(L,key=lambda x:(int(x[1]),SV.sv(t,x[0])))
    s=f"{g} ({me[1]} starts, {me[2]}, {me[3]} GAA, {me[4]})"
    s+= f", a backup start: {t} No. 1 by starts is {best[0]} ({best[1]} starts, {best[4]})" if best[0]!=g else f", {t} No. 1"
    return s
CONF={'COL-NYR':" Neither goalie is confirmed: Daily Faceoff lists Wedgewood and Garand, RotoWire expects Blackwood and Korpisalo. Daily Faceoff kept by the card rule; both teams last played Thursday.",
      'TOR-CAR':" Stolarz confirmed (Daily Faceoff, RotoWire). Bussi Likely on Daily Faceoff and Confirmed on RotoWire, so Confirmed; Kochetkov is Carolina's No. 1 by starts.",
      'TBL-OTT':" Ullmark confirmed (Daily Faceoff, RotoWire). Vasilevskiy Expected on RotoWire, Unconfirmed on Daily Faceoff.",
      'WPG-VGK':" Both Expected on RotoWire, Unconfirmed on Daily Faceoff.",
      'PHI-MIN':" Woll confirmed. Gustavsson Likely (Daily Faceoff) and Expected (RotoWire): a backup start with only 2 starts this season; Wallstedt is Minnesota's No. 1 (26 starts, .915).",
      'UTA-LAK':" Vejmelka confirmed by RotoWire. Forsberg confirmed by both: a backup start, Kuemper is the Kings' No. 1 by starts.",
      'DAL-VAN':" Oettinger confirmed. Lankinen Likely on the second night of Vancouver's back to back (Meriläinen started Friday's 6-4 loss to Buffalo); Lankinen is 1-9-0 with a .825 save % in 9 starts."}
GJ=json.load(open(W+'w/goalies_dec06.json'))['games']
INJ=json.load(open(W+'w/inj.json'))
OUTN={t:' and '.join(x[0] for x in v) for t,v in OUT.items()}
NOTES={}
for a,h,tm,ven,ag,ast,hg,hst in G:
    k=f'{a}-{h}'
    st=f"{ag} {ast}, {hg} {hst} (Daily Faceoff and RotoWire, Dec 5 about 1:40 PM)"
    txt=gdesc(a,ag)+'; '+gdesc(h,hg)+'.'+CONF.get(k,'')
    n=[('Goalie',st,txt)]
    outs=[x for x in INJ.get(k,[]) if x['status'] in ('Out','Injured Reserve','Suspension')]
    dtd=[x for x in INJ.get(k,[]) if x['status']=='Day-To-Day']
    key=[f"{OUTN[t]} ({t})" for t in (a,h) if t in OUTN]
    it=("Out or injured reserve: " + ', '.join(f"{x['player']} ({x['team']})" for x in outs) + '.') if outs else 'No players listed out.'
    if dtd: it+=' Day to day: '+', '.join(f"{x['player']} ({x['team']})" for x in dtd)+'.'
    it+=(' Key absences in the model: '+', '.join(key)+'.') if key else ' No top 4 scorer out, so no model change.'
    n.append(('Injury','ESPN injuries feed, Dec 5 pull',it))
    NOTES[k]=n
NOTES['COL-NYR'].append(('Schedule','NHL API','Both teams last played Thursday (Colorado won 4-0 at Detroit, the Rangers beat San Jose 10-3). Colorado is without Nathan MacKinnon (injured reserve) and Martin Necas (out). Adam Fox (upper body, missed Friday practice) is day to day for the Rangers.'))
NOTES['TOR-CAR'].append(('Schedule','NHL API','Both last played Thursday (Toronto lost 2-1 to Florida, Carolina lost 3-2 to Columbus). Carolina is without Andrei Svechnikov and Nikolaj Ehlers; Toronto is without Chris Tanev.'))
NOTES['TBL-OTT'].append(('Schedule','NHL API','Tampa Bay is without Kucherov, Hagel (injured reserve Saturday), Hedman and Cirelli tonight (ESPN injuries feed, Dec 5), plus Cernak. Ottawa lost 5-1 to New Jersey Thursday and is without William Eklund.'))
NOTES['WPG-VGK'].append(('Schedule','NHL API','Winnipeg last played Wednesday (6-5 loss at Utah), Vegas Thursday (6-1 over Utah). Vegas is without Mark Stone; Isak Rosen is a game-time decision for Winnipeg.'))
NOTES['PHI-MIN'].append(('Schedule','NHL API','Both last played Thursday (Philadelphia lost 3-2 to the Islanders, Minnesota won 5-3 at Los Angeles).'))
NOTES['UTA-LAK'].append(('Schedule','NHL API','Both last played Thursday (Utah lost 6-1 at Vegas; the Kings lost 5-3 to Minnesota). Utah is without Sergachev, Schmaltz and Marino.'))
NOTES['DAL-VAN'].append(('Schedule','NHL API','Vancouver is on the second night of a back to back after a 6-4 home loss to Buffalo Friday and is without Elias Pettersson and Filip Chytil. Dallas last played Thursday (4-3 loss at Seattle).'))
s=open(W+'render.py').read()
PUB={'COL':'88% of moneyline tickets and 90% of the money on Colorado, with Sharp Action on Colorado',
     'TOR':'95% of moneyline tickets on Carolina but 96% of the money on Toronto (Big Money on Toronto)',
     'TBL':'69% of moneyline tickets and 66% of the money on Ottawa',
     'WPG':'89% of moneyline tickets and 89% of the money on Vegas',
     'PHI':'95% of moneyline tickets and 92% of the money on Minnesota, with Sharp Action on Philadelphia',
     'UTA':'54% of moneyline tickets on Utah, money split 50/50',
     'DAL':'97% of moneyline tickets and 95% of the money on Dallas, with Sharp Action and PRO Systems on Dallas'}
new=("PRICED = [  # Dec 5: player props are owned by the 10:35 AM props task\n]\nEXPERTS = {}\n"
 f"PUBLIC = {PUB!r}\n"
 f"NOTES = {NOTES!r}\n\n")
i=s.index('PRICED = ['); j=s.index('def esc(s)')
s=s[:i]+new+s[j:]
s=re.sub(r"READ_TIME = '[^']*'","READ_TIME = '1:30 PM (Dec 5)'",s)
s=s.replace('Fri Dec 4, 2026','Sat Dec 5, 2026').replace('Odds API median of books read 11:31 AM Phoenix Dec 4','Odds API median of books read 1:30 PM Phoenix Dec 5').replace('NHL Slate Card · Dec 4','NHL Slate Card · Dec 5').replace('NHL API 6:30 AM pull','NHL API 1:00 PM pull')
s=s.replace("Midday run, about 11:30 AM to 12:30 PM Phoenix. Lines: Odds API median of books, open 7:13 AM, latest read 11:31 AM Phoenix, with 1st period lines and team totals. Goalies from Daily Faceoff and RotoWire at about 11:50 AM; Action Network splits and sharp report read at about 11:40 AM. Player props come from the 10:35 AM props task.",
 "Afternoon run, about 1:30 to 3:00 PM Phoenix (games that started before 1:30 PM are skipped). Lines: Odds API median of books, open 7:13 AM, latest read 1:30 PM Phoenix, with 1st period lines and team totals. Goalies from Daily Faceoff and RotoWire at about 1:40 PM; Action Network splits and sharp report read at about 1:35 PM. Player props come from the props task.")
open(W+'render.py','w').write(s)
h=open(W+'hubdocs.py').read()
h=h.replace("D = '2026-12-04'; NOW = '12:15 PM'; DOW = 'Fri'; YD = '2026-12-03'","D = '2026-12-05'; NOW = '2:15 PM'; DOW = 'Sat'; YD = '2026-12-04'")
h=h.replace("(Dec 4)","(Dec 5)")
open(W+'hubdocs.py','w').write(h)
for f in ['hubx.py','extra_nov14.py','stdoc.py','b91_nov14.py']:
    t=open(W+f).read().replace("'2026-12-04'","'2026-12-05'"); open(W+f,'w').write(t)
t=open(W+'ttflag.py').read().replace('2026-12-04_','2026-12-05_'); open(W+'ttflag.py','w').write(t)
print('ok', [x for x in NOTES])
