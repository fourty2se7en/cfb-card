import re, json, sys
W='/home/claude/season/nhl/dec07/'
sys.path.insert(0, W)
AN=json.load(open(W+'w/an.json')); DK=json.load(open(W+'w/dk_open.json'))
G=[('CBJ','TBL','5:00 PM','Benchmark International Arena','Greaves','Confirmed','Vasilevskiy','Confirmed'),
   ('NJD','NYR','5:00 PM','Madison Square Garden','Hellebuyck','Confirmed','Korpisalo','Confirmed'),
   ('WSH','VAN','7:00 PM','Rogers Arena','Thompson','Likely','Meriläinen','Confirmed')]
SR={('CBJ','TBL'):55.4,('NJD','NYR'):42.6,('WSH','VAN'):30.1}
NM={'CBJ':'Columbus Blue Jackets','TBL':'Tampa Bay Lightning','NJD':'New Jersey Devils','NYR':'New York Rangers','WSH':'Washington Capitals','VAN':'Vancouver Canucks'}
OUT={'TBL':[('Kucherov',26,33,'out Monday, upper body (ESPN injuries feed Dec 7)'),('Hagel',22,25,'injured reserve, lower body, placed Dec 5 (ESPN injuries feed Dec 7)')],
     'NJD':[('Bratt',28,24,'injured reserve, face, retroactive to Dec 1 (ESPN injuries feed Dec 7)')],
     'WSH':[('Chychrun',24,16,'injured reserve, upper body, placed Nov 30 (ESPN injuries feed Dec 7)')],
     'VAN':[('Pettersson',24,23,'injured reserve, upper body (ESPN injuries feed Dec 7)')]}
s=open(W+'model.py').read()
i=s.index('GAMES = ['); j0=s.index('REPL_PPG')
new=("GAMES = [  # away, home, puck drop Phoenix, venue, away goalie, status, home goalie, status (Daily Faceoff and RotoWire read Mon Dec 7 ~11:55 AM Phoenix (Chrome); stronger status of the two kept)\n"
 + ''.join(f"    {g!r},\n" for g in G) + "]\n"
 + f"T222KEY = {{t:t for t in {sum([[g[0],g[1]] for g in G],[])!r}}}\n"
 + f"NAMES = {NM!r}\n"
 + "# Key absences (confirmed out tonight): team -> [(player, games played, points, note)]. Daily input from injury news.\n"
 + f"OUT = {OUT!r}  # Dec 7: ESPN injuries feed (repo pull Dec 7) plus NHL API last game dates\n")
s=s[:i]+new+s[j0:]
s=re.sub(r"SR = \{.*\n", f"SR = {SR!r}  # Sportradar home win %, read Dec 7 ~11:55 AM Phoenix (Sportradar via sports data tool)\n", s)
open(W+'model.py','w').write(s)
s=open(W+'signals.py').read()
i=s.index('AN = {'); j=s.index('WEIGHTS =')
an="AN = {  # Action Network public betting and sharp report read Mon Dec 7 ~11:50 AM Phoenix (Chrome, PRO): moneyline, puck line and total splits; ml_open = Odds API median of books opener (7:13 AM); tot_now = Odds API median of books 11:47 AM\n"
for k,v in AN.items():
    v=dict(v); v['ml_open']=tuple(v['ml_open']); v.pop('n_bets'); v.pop('an_open_total')
    an+=f" {k!r}: dict({', '.join(f'{a}={b!r}' for a,b in v.items())}),\n"
an+="}\nDK = {  # second source: Odds API median of books opener (7:13 AM Phoenix Dec 7)\n"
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
CONF={'CBJ-TBL':" Greaves Confirmed on Daily Faceoff and RotoWire; Vasilevskiy Likely on Daily Faceoff, Confirmed on RotoWire.",
      'NJD-NYR':" Both Confirmed on Daily Faceoff and RotoWire. Korpisalo starts for New York over Garand.",
      'WSH-VAN':" Thompson Unconfirmed on Daily Faceoff, Expected on RotoWire; Meriläinen Confirmed on both."}
GJ=json.load(open(W+'w/goalies_dec07.json'))['games']
INJ=json.load(open(W+'w/inj.json'))
OUTN={t:' and '.join(x[0] for x in v) for t,v in OUT.items()}
NOTES={}
for a,h,tm,ven,ag,ast,hg,hst in G:
    k=f'{a}-{h}'
    st=f"{ag} {ast}, {hg} {hst} (Daily Faceoff and RotoWire, Dec 7 about 11:55 AM)"
    txt=gdesc(a,ag)+'; '+gdesc(h,hg)+'.'+CONF.get(k,'')
    n=[('Goalie',st,txt)]
    outs=[x for x in INJ.get(k,[]) if x['status'] in ('Out','Injured Reserve','Suspension')]
    dtd=[x for x in INJ.get(k,[]) if x['status']=='Day-To-Day']
    key=[f"{OUTN[t]} ({t})" for t in (a,h) if t in OUTN]
    it=("Out or injured reserve: " + ', '.join(f"{x['player']} ({x['team']})" for x in outs) + '.') if outs else 'No players listed out.'
    if dtd: it+=' Day to day: '+', '.join(f"{x['player']} ({x['team']})" for x in dtd)+'.'
    it+=(' Key absences in the model: '+', '.join(key)+'.') if key else ' No top 4 scorer out, so no model change.'
    n.append(('Injury','ESPN injuries feed, Dec 7 pull',it))
    NOTES[k]=n
NOTES['CBJ-TBL'].append(('Schedule','NHL API','Both teams last played Saturday: Columbus won 2-1 at Nashville, Tampa Bay lost 4-0 at Ottawa. Tampa Bay is without Nikita Kucherov (upper body, out Monday), Brandon Hagel (injured reserve), Anthony Cirelli and Erik Cernak.'))
NOTES['NJD-NYR'].append(('Schedule','NHL API','Both teams last played Saturday: New Jersey won 7-4 at Pittsburgh, New York lost 4-3 to Colorado. New Jersey is without Jesper Bratt (injured reserve) and Brett Pesce (out Monday); Adam Fox is day to day for New York and Pavel Dorofeyev is week to week.'))
NOTES['WSH-VAN'].append(('Schedule','NHL API','Both teams last played Saturday: Washington won 10-3 at Calgary, Vancouver lost 5-2 to Dallas. Vancouver is without Elias Pettersson and Filip Chytil (injured reserve); Washington without Jakob Chychrun and Jordan Kyrou (injured reserve).'))
s=open(W+'render.py').read()
PUB={'CBJ':'88% of moneyline tickets and 80% of the money on Tampa Bay, with Sharp Action on Columbus',
     'NJD':'89% of moneyline tickets and 82% of the money on New Jersey, with PRO Systems on New Jersey',
     'WSH':'93% of moneyline tickets and 93% of the money on Washington'}
new=("PRICED = [  # Dec 7: player props are owned by the 10:35 AM props task\n]\nEXPERTS = {}\n"
 f"PUBLIC = {PUB!r}\n"
 f"NOTES = {NOTES!r}\n\n")
i=s.index('PRICED = ['); j=s.index('def esc(s)')
s=s[:i]+new+s[j:]
s=re.sub(r"READ_TIME = '[^']*'","READ_TIME = '11:50 AM (Dec 7)'",s)
s=s.replace('Sun Dec 6, 2026','Mon Dec 7, 2026').replace('Odds API median of books read 8:09 AM Phoenix Dec 6','Odds API median of books read 11:47 AM Phoenix Dec 7').replace('NHL Slate Card · Dec 6','NHL Slate Card · Dec 7')
s=s.replace("Morning run, about 8:10 to 10:00 AM Phoenix. Lines: Odds API median of books, open 7:13 AM, latest read 8:09 AM Phoenix, with 1st period lines and team totals. Goalies from Daily Faceoff and RotoWire at about 8:25 AM (most still Likely this early); Action Network splits and sharp report read at about 8:20 AM. Player props come from the props task.",
 "Midday run, about 11:50 AM to 1:30 PM Phoenix (COL @ NYI started at 11:00 AM and is skipped). Lines: Odds API median of books, open 7:13 AM, latest read 11:47 AM Phoenix, with 1st period lines and team totals. Goalies from Daily Faceoff and RotoWire at about 11:55 AM; Action Network splits and sharp report read at about 11:50 AM. Player props come from the props task.")
open(W+'render.py','w').write(s)
h=open(W+'hubdocs.py').read()
h=h.replace("D = '2026-12-06'; NOW = '9:00 AM'; DOW = 'Sun'; YD = '2026-12-05'","D = '2026-12-07'; NOW = '12:30 PM'; DOW = 'Mon'; YD = '2026-12-06'")
h=h.replace("(Dec 6)","(Dec 7)").replace('/home/claude/season/nhl/dec06/','/home/claude/season/nhl/dec07/')
h=h.replace("week = [x for x in gs if '2026-11-30' <= x['date'] <= '2026-12-06']","week = [x for x in gs if '2026-12-07' <= x['date'] <= '2026-12-13']")
open(W+'hubdocs.py','w').write(h)
for f in ['hubx.py','extra_nov14.py','stdoc.py','b91_nov14.py','gamefix_nov14.py']:
    t=open(W+f).read().replace("'2026-12-06'","'2026-12-07'").replace('/home/claude/season/nhl/dec06/','/home/claude/season/nhl/dec07/'); open(W+f,'w').write(t)
t=open(W+'ttflag.py').read().replace('2026-12-06_','2026-12-07_'); open(W+'ttflag.py','w').write(t)
print('ok', [x for x in NOTES])
