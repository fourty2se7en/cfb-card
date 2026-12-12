import re, json, sys
W='/home/claude/season/nhl/dec11/'
sys.path.insert(0, W)
AN=json.load(open(W+'w/an.json')); DK=json.load(open(W+'w/dk_open.json'))
G=[('NYI','CAR','5:00 PM','Lenovo Center','Varlamov','Confirmed','Bussi','Likely'),
   ('CGY','PHI','5:00 PM','Xfinity Mobile Arena','Cooley','Confirmed','Woll','Confirmed'),
   ('NYR','DET','5:00 PM','Little Caesars Arena','Korpisalo','Confirmed','Tarasov','Confirmed'),
   ('LAK','SJS','8:00 PM','SAP Center at San Jose','Kuemper','Likely','Nedeljkovic','Likely')]
SR={('NYI','CAR'):78.8,('CGY','PHI'):64.5,('NYR','DET'):53.3,('LAK','SJS'):45.3}
import teams as _T
NM={'NYI':'New York Islanders','CAR':'Carolina Hurricanes','CGY':'Calgary Flames','PHI':'Philadelphia Flyers','NYR':'New York Rangers','DET':'Detroit Red Wings','LAK':'Los Angeles Kings','SJS':'San Jose Sharks'}
OUT={}
s=open(W+'model.py').read()
i=s.index('GAMES = ['); j0=s.index('REPL_PPG')
new=("GAMES = [  # away, home, puck drop Phoenix, venue, away goalie, status, home goalie, status (Daily Faceoff and RotoWire read Fri Dec 11 ~12:50 PM Phoenix (Chrome); stronger status of the two kept)\n"
 + ''.join(f"    {g!r},\n" for g in G) + "]\n"
 + f"T222KEY = {{t:t for t in {sum([[g[0],g[1]] for g in G],[])!r}}}\n"
 + f"NAMES = {NM!r}\n"
 + "# Key absences (confirmed out tonight): team -> [(player, games played, points, note)]. Daily input from injury news.\n"
 + f"OUT = {OUT!r}  # Dec 11: ESPN injuries feed (repo pull Dec 11) plus NHL API last game dates; no top 4 scorer out tonight\n")
s=s[:i]+new+s[j0:]
s=re.sub(r"SR = \{.*\n", f"SR = {SR!r}  # Sportradar home win %, read Dec 11 ~12:55 PM Phoenix (Sportradar via sports data tool)\n", s)
open(W+'model.py','w').write(s)
s=open(W+'signals.py').read()
i=s.index('AN = {'); j=s.index('WEIGHTS =')
an="AN = {  # Action Network public betting and sharp report read Fri Dec 11 ~12:45 PM Phoenix (Chrome, PRO): moneyline, puck line and total splits; ml_open = Odds API median of books opener (7:13 AM); tot_now = Odds API median of books 12:21 PM\n"
for k,v in AN.items():
    v=dict(v); v['ml_open']=tuple(v['ml_open']); v.pop('n_bets'); v.pop('an_open_total')
    an+=f" {k!r}: dict({', '.join(f'{a}={b!r}' for a,b in v.items())}),\n"
an+="}\nDK = {  # second source: Odds API median of books opener (7:13 AM Phoenix Dec 11)\n"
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
CONF={'NYI-CAR':" Varlamov Confirmed on Daily Faceoff and RotoWire (Sorokin rests on the second night of a back to back); Bussi Likely on Daily Faceoff, Expected on RotoWire.",
 'CGY-PHI':" Cooley and Woll both Confirmed on Daily Faceoff and RotoWire.",
 'NYR-DET':" Korpisalo Likely on Daily Faceoff, Confirmed on RotoWire; Tarasov Confirmed on both.",
 'LAK-SJS':" Kuemper Unconfirmed on Daily Faceoff, Expected on RotoWire. San Jose is not settled: Daily Faceoff lists Alex Nedeljkovic (Likely) and RotoWire expects Yaroslav Askarov; neither is confirmed, so the card keeps Nedeljkovic per the Daily Faceoff rule (8:00 PM puck drop)."}
GJ=json.load(open(W+'w/goalies_dec11.json'))['games']
INJ=json.load(open(W+'w/inj.json'))
OUTN={t:' and '.join(x[0] for x in v) for t,v in OUT.items()}
NOTES={}
for a,h,tm,ven,ag,ast,hg,hst in G:
    k=f'{a}-{h}'
    st=f"{ag} {ast}, {hg} {hst} (Daily Faceoff and RotoWire, Dec 11 about 12:50 PM)"
    txt=gdesc(a,ag)+'; '+gdesc(h,hg)+'.'+CONF.get(k,'')
    n=[('Goalie',st,txt)]
    outs=[x for x in INJ.get(k,[]) if x['status'] in ('Out','Injured Reserve','Suspension')]
    dtd=[x for x in INJ.get(k,[]) if x['status']=='Day-To-Day']
    key=[f"{OUTN[t]} ({t})" for t in (a,h) if t in OUTN]
    it=("Out or injured reserve: " + ', '.join(f"{x['player']} ({x['team']})" for x in outs) + '.') if outs else 'No players listed out.'
    if dtd: it+=' Day to day: '+', '.join(f"{x['player']} ({x['team']})" for x in dtd)+'.'
    it+=(' Key absences in the model: '+', '.join(key)+'.') if key else ' No top 4 scorer out, so no model change.'
    n.append(('Injury','ESPN injuries feed, Dec 11 pull',it))
    NOTES[k]=n
SCH={'NYI-CAR':'New York Islanders are on the second night of a back to back (lost 3-2 at home to Calgary Thursday); Carolina last played Tuesday (6-0 over the Rangers).',
     'CGY-PHI':'Calgary is on the second night of a back to back (won 3-2 at the Islanders Thursday), game 2 of a six game road trip; Philadelphia last played Tuesday.',
     'LAK-SJS':'Second meeting in three days: Los Angeles beat San Jose 6-3 at home Wednesday. Both teams last played Wednesday.'}
for k,v in SCH.items(): NOTES[k].append(('Schedule','NHL API',v))
s=open(W+'render.py').read()
PUB={'NYI':'96% of moneyline tickets and 86% of the money on Carolina, with Sharp Action on Carolina','CGY':'79% of moneyline tickets and 63% of the money on Philadelphia',
     'LAK':'80% of moneyline tickets on Los Angeles but only 55% of the money, with Big Money on San Jose','NYR':'72% of the money on the Rangers on 52% of tickets, with Sharp Action on New York'}
new=("PRICED = [  # Dec 11: player props are owned by the props task\n]\nEXPERTS = {}\n"
 f"PUBLIC = {PUB!r}\n"
 f"NOTES = {NOTES!r}\n\n")
i=s.index('PRICED = ['); j=s.index('def esc(s)')
s=s[:i]+new+s[j:]
s=re.sub(r"READ_TIME = '[^']*'","READ_TIME = '12:45 PM (Dec 11)'",s)
s=s.replace('Tue Dec 8, 2026','Fri Dec 11, 2026').replace('Odds API median of books read 9:35 AM Phoenix Dec 8','Odds API median of books read 12:21 PM Phoenix Dec 11').replace('NHL Slate Card · Dec 8','NHL Slate Card · Dec 11')
s=s.replace("Morning run, about 9:40 AM to noon Phoenix. Lines: Odds API median of books, open 7:13 AM, latest read 9:35 AM Phoenix, with 1st period lines and team totals. Goalies from Daily Faceoff and RotoWire at about 9:45 AM; Action Network splits and sharp report read at about 9:50 AM. Player props come from the props task.",
 "Midday run, about 12:30 to 2:30 PM Phoenix. Lines: Odds API median of books, open 7:13 AM, latest read 12:21 PM Phoenix, with 1st period lines and team totals. Goalies from Daily Faceoff and RotoWire at about 12:50 PM; Action Network splits and sharp report read at about 12:45 PM. Player props come from the props task.")
open(W+'render.py','w').write(s)
h=open(W+'hubdocs.py').read()
h=h.replace("D = '2026-12-08'; NOW = '10:30 AM'; DOW = 'Tue'; YD = '2026-12-07'","D = '2026-12-11'; NOW = '1:30 PM'; DOW = 'Fri'; YD = '2026-12-10'")
h=h.replace("(Dec 8)","(Dec 11)").replace('/home/claude/season/nhl/dec08/','/home/claude/season/nhl/dec11/')
open(W+'hubdocs.py','w').write(h)
for f in ['hubx.py','extra_nov14.py','stdoc.py','b91_nov14.py','gamefix_nov14.py']:
    t=open(W+f).read().replace("'2026-12-08'","'2026-12-11'").replace('/home/claude/season/nhl/dec08/','/home/claude/season/nhl/dec11/'); open(W+f,'w').write(t)
t=open(W+'ttflag.py').read().replace('2026-12-08_','2026-12-11_'); open(W+'ttflag.py','w').write(t)
print('ok', [x for x in NOTES])
