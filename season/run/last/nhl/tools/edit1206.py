import re, json, sys
W='/home/claude/season/nhl/dec06/'
sys.path.insert(0, W)
AN=json.load(open(W+'w/an.json')); DK=json.load(open(W+'w/dk_open.json'))
G=[('SJS','PIT','1:00 PM','PPG Paints Arena','Askarov','Likely','Murashov','Likely'),
   ('NSH','STL','3:00 PM','Enterprise Center','Annunen','Likely','Hofer','Likely'),
   ('OTT','MTL','5:00 PM','Centre Bell','Ersson','Likely','Dobes','Likely'),
   ('EDM','CHI','5:00 PM','United Center','Levi','Likely','Knight','Likely'),
   ('WPG','ANA','6:00 PM','Honda Center','Skinner','Confirmed','Dostal','Likely'),
   ('BUF','SEA','6:00 PM','Climate Pledge Arena','Luukkonen','Likely','Daccord','Likely')]
SR={('SJS','PIT'):55.5,('NSH','STL'):57.9,('OTT','MTL'):50.6,('EDM','CHI'):34.6,('WPG','ANA'):57.4,('BUF','SEA'):40.9}
NM={'SJS':'San Jose Sharks','PIT':'Pittsburgh Penguins','NSH':'Nashville Predators','STL':'St. Louis Blues','OTT':'Ottawa Senators','MTL':'Montreal Canadiens','EDM':'Edmonton Oilers','CHI':'Chicago Blackhawks','WPG':'Winnipeg Jets','ANA':'Anaheim Ducks','BUF':'Buffalo Sabres','SEA':'Seattle Kraken'}
OUT={'CHI':[('Kane',22,18,'injured reserve, foot (placed Nov 27, ESPN injuries feed Dec 6)'),('Bedard',15,18,'injured reserve, shoulder surgery (ESPN injuries feed Dec 6)')],
     'SEA':[('Catton',24,19,'injured reserve, fractured patella surgery Dec 2 (ESPN injuries feed Dec 6)')]}
s=open(W+'model.py').read()
i=s.index('GAMES = ['); j0=s.index('REPL_PPG')
new=("GAMES = [  # away, home, puck drop Phoenix, venue, away goalie, status, home goalie, status (Daily Faceoff and RotoWire read Sun Dec 6 ~8:25 AM Phoenix (Chrome); stronger status of the two kept)\n"
 + ''.join(f"    {g!r},\n" for g in G) + "]\n"
 + f"T222KEY = {{t:t for t in {sum([[g[0],g[1]] for g in G],[])!r}}}\n"
 + f"NAMES = {NM!r}\n"
 + "# Key absences (confirmed out tonight): team -> [(player, games played, points, note)]. Daily input from injury news.\n"
 + f"OUT = {OUT!r}  # Dec 6: ESPN injuries feed (repo pull Dec 6) plus NHL API last game dates\n")
s=s[:i]+new+s[j0:]
s=re.sub(r"SR = \{.*\n", f"SR = {SR!r}  # Sportradar home win %, read Dec 6 ~8:30 AM Phoenix (Sportradar via sports data tool)\n", s)
open(W+'model.py','w').write(s)
s=open(W+'signals.py').read()
i=s.index('AN = {'); j=s.index('WEIGHTS =')
an="AN = {  # Action Network public betting and sharp report read Sun Dec 6 ~8:20 AM Phoenix (Chrome, PRO): moneyline, puck line and total splits; ml_open = Odds API median of books opener (7:13 AM); tot_now = Odds API median of books 8:09 AM\n"
for k,v in AN.items():
    v=dict(v); v['ml_open']=tuple(v['ml_open']); v.pop('n_bets'); v.pop('an_open_total')
    an+=f" {k!r}: dict({', '.join(f'{a}={b!r}' for a,b in v.items())}),\n"
an+="}\nDK = {  # second source: Odds API median of books opener (7:13 AM Phoenix Dec 6)\n"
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
CONF={'SJS-PIT':" Both Expected on RotoWire, Unconfirmed on Daily Faceoff at 8:25 AM. Pittsburgh is on the second night of a back to back: Silovs started Saturday's 7-4 loss to New Jersey, so Murashov is in line.",
      'NSH-STL':" Both Expected on RotoWire, Unconfirmed on Daily Faceoff. Nashville is on the second night of a back to back: Saros started Saturday's 2-1 loss to Columbus, so Annunen is in line.",
      'OTT-MTL':" Both Expected on RotoWire, Unconfirmed on Daily Faceoff. Both teams played Saturday: Ullmark (4-0 shutout of Tampa Bay) and Fowler (4-2 over Florida) started, so the backups Ersson and Dobes are in line.",
      'EDM-CHI':" Both Expected on RotoWire, Unconfirmed on Daily Faceoff.",
      'WPG-ANA':" Skinner confirmed by RotoWire (Unconfirmed on Daily Faceoff): Daws started Saturday's 3-2 loss at Vegas, so Skinner starts the second night of the back to back. Dostal Expected.",
      'BUF-SEA':" Both Expected on RotoWire, Unconfirmed on Daily Faceoff. Daccord starts with Grubauer on injured reserve."}
GJ=json.load(open(W+'w/goalies_dec06.json'))['games']
INJ=json.load(open(W+'w/inj.json'))
OUTN={t:' and '.join(x[0] for x in v) for t,v in OUT.items()}
NOTES={}
for a,h,tm,ven,ag,ast,hg,hst in G:
    k=f'{a}-{h}'
    st=f"{ag} {ast}, {hg} {hst} (Daily Faceoff and RotoWire, Dec 6 about 8:25 AM)"
    txt=gdesc(a,ag)+'; '+gdesc(h,hg)+'.'+CONF.get(k,'')
    n=[('Goalie',st,txt)]
    outs=[x for x in INJ.get(k,[]) if x['status'] in ('Out','Injured Reserve','Suspension')]
    dtd=[x for x in INJ.get(k,[]) if x['status']=='Day-To-Day']
    key=[f"{OUTN[t]} ({t})" for t in (a,h) if t in OUTN]
    it=("Out or injured reserve: " + ', '.join(f"{x['player']} ({x['team']})" for x in outs) + '.') if outs else 'No players listed out.'
    if dtd: it+=' Day to day: '+', '.join(f"{x['player']} ({x['team']})" for x in dtd)+'.'
    it+=(' Key absences in the model: '+', '.join(key)+'.') if key else ' No top 4 scorer out, so no model change.'
    n.append(('Injury','ESPN injuries feed, Dec 6 pull',it))
    NOTES[k]=n
NOTES['SJS-PIT'].append(('Schedule','NHL API','Pittsburgh is on the second night of a back to back after a 7-4 home loss to New Jersey Saturday. San Jose last played Friday (3-2 win at the Islanders).'))
NOTES['NSH-STL'].append(('Schedule','NHL API','Nashville is on the second night of a back to back after a 2-1 home loss to Columbus Saturday. St. Louis last played Friday (3-0 over Chicago). Pavel Buchnevich is day to day for St. Louis.'))
NOTES['OTT-MTL'].append(('Schedule','NHL API','Both teams are on the second night of a back to back: Ottawa beat Tampa Bay 4-0 and Montreal beat Florida 4-2 Saturday. Ottawa is without William Eklund and Warren Foegele; Montreal without Mike Matheson, Kaiden Guhle, Zack Bolduc and Chris Kreider.'))
NOTES['EDM-CHI'].append(('Schedule','NHL API','Edmonton last played Thursday, Chicago Friday (3-0 loss at St. Louis). Chicago is without Connor Bedard and Patrick Kane (injured reserve) and lost Kevin Korchinski Friday; Edmonton placed Zach Hyman on injured reserve Saturday.'))
NOTES['WPG-ANA'].append(('Schedule','NHL API','Winnipeg is on the second night of a back to back after a 3-2 loss at Vegas Saturday. Anaheim last played Friday (7-4 over Seattle).'))
NOTES['BUF-SEA'].append(('Schedule','NHL API','Buffalo last played Friday (6-4 at Vancouver), Seattle Friday (7-4 loss at Anaheim). Seattle is without Berkly Catton, Bobby McMann, Jared McCann and goalie Philipp Grubauer; Buffalo placed Mattias Samuelsson on injured reserve Saturday.'))
s=open(W+'render.py').read()
PUB={'SJS':'72% of moneyline tickets on Pittsburgh but 46% of the money on San Jose, with Sharp Action on San Jose',
     'NSH':'77% of moneyline tickets and 70% of the money on St. Louis, with Sharp Action on Nashville',
     'OTT':'61% of moneyline tickets and 68% of the money on Montreal',
     'EDM':'95% of moneyline tickets and 98% of the money on Edmonton, with PRO Systems on Edmonton',
     'WPG':'76% of moneyline tickets and 88% of the money on Anaheim, with Sharp Action on Anaheim',
     'BUF':'88% of moneyline tickets and 86% of the money on Buffalo'}
new=("PRICED = [  # Dec 6: player props are owned by the 10:35 AM props task\n]\nEXPERTS = {}\n"
 f"PUBLIC = {PUB!r}\n"
 f"NOTES = {NOTES!r}\n\n")
i=s.index('PRICED = ['); j=s.index('def esc(s)')
s=s[:i]+new+s[j:]
s=re.sub(r"READ_TIME = '[^']*'","READ_TIME = '8:10 AM (Dec 6)'",s)
s=s.replace('Sat Dec 5, 2026','Sun Dec 6, 2026').replace('Odds API median of books read 1:30 PM Phoenix Dec 5','Odds API median of books read 8:09 AM Phoenix Dec 6').replace('NHL Slate Card · Dec 5','NHL Slate Card · Dec 6').replace('NHL API 1:00 PM pull','NHL API 6:30 AM pull')
s=s.replace("Afternoon run, about 1:30 to 3:00 PM Phoenix (games that started before 1:30 PM are skipped). Lines: Odds API median of books, open 7:13 AM, latest read 1:30 PM Phoenix, with 1st period lines and team totals. Goalies from Daily Faceoff and RotoWire at about 1:40 PM; Action Network splits and sharp report read at about 1:35 PM. Player props come from the props task.",
 "Morning run, about 8:10 to 10:00 AM Phoenix. Lines: Odds API median of books, open 7:13 AM, latest read 8:09 AM Phoenix, with 1st period lines and team totals. Goalies from Daily Faceoff and RotoWire at about 8:25 AM (most still Likely this early); Action Network splits and sharp report read at about 8:20 AM. Player props come from the props task.")
open(W+'render.py','w').write(s)
h=open(W+'hubdocs.py').read()
h=h.replace("D = '2026-12-05'; NOW = '2:15 PM'; DOW = 'Sat'; YD = '2026-12-04'","D = '2026-12-06'; NOW = '9:00 AM'; DOW = 'Sun'; YD = '2026-12-05'")
h=h.replace("(Dec 5)","(Dec 6)").replace('/home/claude/season/nhl/dec05/','/home/claude/season/nhl/dec06/')
open(W+'hubdocs.py','w').write(h)
for f in ['hubx.py','extra_nov14.py','stdoc.py','b91_nov14.py']:
    t=open(W+f).read().replace("'2026-12-05'","'2026-12-06'").replace('/home/claude/season/nhl/dec05/','/home/claude/season/nhl/dec06/'); open(W+f,'w').write(t)
t=open(W+'ttflag.py').read().replace('2026-12-05_','2026-12-06_'); open(W+'ttflag.py','w').write(t)
print('ok', [x for x in NOTES])
