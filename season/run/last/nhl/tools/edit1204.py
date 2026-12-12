import re, json, sys
W='/home/claude/season/nhl/dec04/'
sys.path.insert(0, W)
AN=json.load(open(W+'w/an.json')); DK=json.load(open(W+'w/dk_open.json'))
G=[('SJS','NYI','5:00 PM','UBS Arena','Askarov','Likely','Varlamov','Confirmed'),
   ('CHI','STL','6:00 PM','Enterprise Center','Commesso','Likely','Hofer','Confirmed'),
   ('BUF','VAN','7:00 PM','Rogers Arena','Lyon','Likely','Meriläinen','Likely'),
   ('SEA','ANA','8:00 PM','Honda Center','Daccord','Likely','Dostal','Likely')]
SR={('SJS','NYI'):59.6,('CHI','STL'):72.9,('BUF','VAN'):35.0,('SEA','ANA'):63.9}
NM={'SJS':'San Jose Sharks','NYI':'New York Islanders','CHI':'Chicago Blackhawks','STL':'St. Louis Blues','BUF':'Buffalo Sabres','VAN':'Vancouver Canucks','SEA':'Seattle Kraken','ANA':'Anaheim Ducks'}
OUT={'CHI':[('Kane',22,18,'injured reserve, foot (placed Nov 27, ESPN injuries feed Dec 4)'),('Bedard',15,18,'injured reserve, shoulder surgery (ESPN injuries feed Dec 4)')],
     'VAN':[('Pettersson',24,23,'injured reserve, upper body, misses at least the next two games (ESPN injuries feed Dec 3)')],
     'SEA':[('Catton',24,19,'injured reserve, fractured patella, surgery Dec 2 (ESPN injuries feed Dec 4)')]}
s=open(W+'model.py').read()
i=s.index('GAMES = ['); j0=s.index('REPL_PPG')
new=("GAMES = [  # away, home, puck drop Phoenix, venue, away goalie, status, home goalie, status (Daily Faceoff and RotoWire read Fri Dec 4 ~11:50 AM Phoenix (Chrome); stronger status of the two kept)\n"
 + ''.join(f"    {g!r},\n" for g in G) + "]\n"
 + f"T222KEY = {{t:t for t in {sum([[g[0],g[1]] for g in G],[])!r}}}\n"
 + f"NAMES = {NM!r}\n"
 + "# Key absences (confirmed out tonight): team -> [(player, games played, points, note)]. Daily input from injury news.\n"
 + f"OUT = {OUT!r}  # Dec 4: ESPN injuries feed (repo pull Dec 4 morning) plus NHL API last game dates\n")
s=s[:i]+new+s[j0:]
s=re.sub(r"SR = \{.*\n", f"SR = {SR!r}  # Sportradar home win %, read Dec 4 ~11:55 AM Phoenix (Sportradar via sports data tool)\n", s)
open(W+'model.py','w').write(s)
s=open(W+'signals.py').read()
i=s.index('AN = {'); j=s.index('WEIGHTS =')
an="AN = {  # Action Network public betting and sharp report read Fri Dec 4 ~11:40 AM Phoenix (Chrome, PRO): moneyline, puck line and total splits; ml_open = Odds API median of books opener (7:13 AM); tot_now = Odds API median of books 11:31 AM\n"
for k,v in AN.items():
    v=dict(v); v['ml_open']=tuple(v['ml_open']); v.pop('n_bets'); v.pop('an_open_total')
    an+=f" {k!r}: dict({', '.join(f'{a}={b!r}' for a,b in v.items())}),\n"
an+="}\nDK = {  # second source: Odds API median of books opener (7:13 AM Phoenix Dec 4)\n"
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
CONF={'SJS-NYI':" Last night's preview had a conflict (Daily Faceoff Nedeljkovic, RotoWire Askarov); Nedeljkovic started Thursday in the 10-3 loss at the Rangers, and both sources now list Askarov. Varlamov confirmed (Daily Faceoff Dec 3, RotoWire): Sorokin started Thursday at Philadelphia, so the Islanders use their backup on the second night.",
      'CHI-STL':" Hofer confirmed (Daily Faceoff 9:38 AM Phoenix, RotoWire). Knight started Thursday in the 6-0 loss at Nashville, so Chicago goes to Commesso (2 starts, 2-0) on the second night.",
      'BUF-VAN':" Last night's preview had conflicts on both goalies (Daily Faceoff Luukkonen and Lankinen, RotoWire Lyon and Meriläinen). Luukkonen started Thursday (4-0 shutout at Calgary); both sources now list Lyon and Meriläinen.",
      'SEA-ANA':" Daccord rested Thursday (Kokko started the 4-3 win over Dallas); Grubauer is on injured reserve. Dostal is Anaheim's starter by starts."}
GJ=json.load(open(W+'w/goalies_dec04.json'))['games']
INJ=json.load(open(W+'w/inj.json'))
OUTN={t:' and '.join(x[0] for x in v) for t,v in OUT.items()}
NOTES={}
for a,h,tm,ven,ag,ast,hg,hst in G:
    k=f'{a}-{h}'
    st=f"{ag} {ast}, {hg} {hst} (Daily Faceoff and RotoWire, Dec 4 about 11:50 AM)"
    txt=gdesc(a,ag)+'; '+gdesc(h,hg)+'.'+CONF.get(k,'')
    n=[('Goalie',st,txt)]
    outs=[x for x in INJ.get(k,[]) if x['status'] in ('Out','Injured Reserve','Suspension')]
    dtd=[x for x in INJ.get(k,[]) if x['status']=='Day-To-Day']
    key=[f"{OUTN[t]} ({t})" for t in (a,h) if t in OUTN]
    it=("Out or injured reserve: " + ', '.join(f"{x['player']} ({x['team']})" for x in outs) + '.') if outs else 'No players listed out.'
    if dtd: it+=' Day to day: '+', '.join(f"{x['player']} ({x['team']})" for x in dtd)+'.'
    it+=(' Key absences in the model: '+', '.join(key)+'.') if key else ' No top 4 scorer out, so no model change.'
    n.append(('Injury','ESPN injuries feed, Dec 4 morning pull',it))
    NOTES[k]=n
NOTES['SJS-NYI'].append(('Schedule','NHL API','Both teams are on the second night of a back to back: San Jose lost 10-3 at the Rangers Thursday, the Islanders won 3-2 at Philadelphia. The model applies the back to back cut to both, so it cancels out.'))
NOTES['CHI-STL'].append(('Schedule','NHL API','Chicago is on the second night of a back to back after a 6-0 loss at Nashville Thursday and is without Kane and Bedard (both injured reserve). St. Louis last played Wednesday (rested).'))
NOTES['BUF-VAN'].append(('Schedule','NHL API','Buffalo is on the second night of a back to back after a 4-0 win at Calgary Thursday. Vancouver is without Elias Pettersson (upper body, next two games) and Filip Chytil (out indefinitely); defenseman Zeev Buium is out and Elias N. Pettersson is day to day.'))
NOTES['SEA-ANA'].append(('Schedule','NHL API','Seattle is on the second night of a back to back after a 4-3 home win over Dallas Thursday and lost Berkly Catton (fractured patella) and Bobby McMann to injured reserve this week. Anaheim last played Tuesday. Leo Carlsson (upper body, injured reserve) is nearing a return but is not activated.'))
s=open(W+'render.py').read()
PUB={'SJS':'89% of moneyline tickets and 76% of the money on the Islanders, with Sharp Action on San Jose',
     'CHI':'88% of moneyline tickets and 81% of the money on St. Louis, with Sharp Action on St. Louis',
     'BUF':'93% of moneyline tickets and 74% of the money on Buffalo, with Sharp Action on Buffalo',
     'SEA':'83% of moneyline tickets and 82% of the money on Anaheim; Big Money on the Anaheim puck line'}
new=("PRICED = [  # Dec 4: player props are owned by the 10:35 AM props task\n]\nEXPERTS = {}\n"
 f"PUBLIC = {PUB!r}\n"
 f"NOTES = {NOTES!r}\n\n")
i=s.index('PRICED = ['); j=s.index('def esc(s)')
s=s[:i]+new+s[j:]
s=re.sub(r"READ_TIME = '[^']*'","READ_TIME = '11:31 AM (Dec 4)'",s)
s=s.replace('Wed Dec 2, 2026','Fri Dec 4, 2026').replace('ESPN DraftKings read 9:58 AM Phoenix Dec 2 (credit pause)','Odds API median of books read 11:31 AM Phoenix Dec 4').replace('NHL Slate Card · Dec 2','NHL Slate Card · Dec 4')
s=s.replace("Morning run, about 10:00 AM Phoenix. Lines: ESPN DraftKings, one book (credit pause), open 7:13 AM, latest read 9:35 AM Phoenix; no 1st period lines or team totals during the credit pause. Goalies from Daily Faceoff and RotoWire at about 7 AM; Action Network splits and sharp report read at 6:55 AM. No player props yet (posted after 10 AM; the 10:35 AM task adds them).",
 "Midday run, about 11:30 AM to 12:30 PM Phoenix. Lines: Odds API median of books, open 7:13 AM, latest read 11:31 AM Phoenix, with 1st period lines and team totals. Goalies from Daily Faceoff and RotoWire at about 11:50 AM; Action Network splits and sharp report read at about 11:40 AM. Player props come from the 10:35 AM props task.")
open(W+'render.py','w').write(s)
h=open(W+'hubdocs.py').read()
h=h.replace('/dec02/w','/dec04/w').replace("D = '2026-12-02'; NOW = '10:30 AM'; DOW = 'Wed'; YD = '2026-12-01'","D = '2026-12-04'; NOW = '12:15 PM'; DOW = 'Fri'; YD = '2026-12-03'")
h=h.replace("# Action Network expert picks: no named game picks posted for Dec 2, props only (read Dec 2 ~10:15 AM)","# experts come from season/experts/experts.py (Dec 4)")
open(W+'hubdocs.py','w').write(h)
for f in ['hubx.py','extra_nov14.py','stdoc.py','b91_nov14.py']:
    t=open(W+f).read().replace("'2026-12-02'","'2026-12-04'").replace('/dec02/w','/dec04/w'); open(W+f,'w').write(t)
t=open(W+'ttflag.py').read().replace('2026-12-02_','2026-12-04_'); open(W+'ttflag.py','w').write(t)
print('ok', [x for x in NOTES])
