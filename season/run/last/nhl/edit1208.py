import re, json, sys
W='/home/claude/season/nhl/dec08/'
sys.path.insert(0, W)
AN=json.load(open(W+'w/an.json')); DK=json.load(open(W+'w/dk_open.json'))
G=[('VGK','MTL','5:00 PM','Centre Bell','Hill','Likely','Fowler','Confirmed'),
   ('ANA','OTT','5:00 PM','Canadian Tire Centre','Dostal','Likely','Ullmark','Confirmed'),
   ('BOS','FLA','5:00 PM','Amerant Bank Arena','Swayman','Likely','Markstrom','Confirmed'),
   ('NYR','CAR','5:00 PM','Lenovo Center','Garand','Confirmed','Kochetkov','Likely'),
   ('PHI','WPG','5:00 PM','Canada Life Centre','Woll','Confirmed','Daws','Confirmed'),
   ('CHI','PIT','5:30 PM','PPG Paints Arena','Knight','Likely','Murashov','Confirmed'),
   ('COL','STL','6:00 PM','Enterprise Center','Wedgewood','Likely','Hofer','Likely'),
   ('NSH','CGY','6:00 PM','Scotiabank Saddledome','Saros','Likely','Cooley','Unconfirmed'),
   ('EDM','MIN','6:00 PM','Grand Casino Arena','Levi','Likely','Wallstedt','Likely'),
   ('SEA','SJS','8:00 PM','SAP Center at San Jose','Kokko','Likely','Askarov','Likely')]
SR={('VGK','MTL'):49.5,('ANA','OTT'):62.8,('BOS','FLA'):57.3,('NYR','CAR'):75.0,('PHI','WPG'):53.8,('CHI','PIT'):66.2,('COL','STL'):48.7,('NSH','CGY'):42.6,('EDM','MIN'):58.4,('SEA','SJS'):55.5}
import teams as _T
NM={'VGK':'Vegas Golden Knights','MTL':'Montreal Canadiens','ANA':'Anaheim Ducks','OTT':'Ottawa Senators','BOS':'Boston Bruins','FLA':'Florida Panthers','NYR':'New York Rangers','CAR':'Carolina Hurricanes','PHI':'Philadelphia Flyers','WPG':'Winnipeg Jets','CHI':'Chicago Blackhawks','PIT':'Pittsburgh Penguins','COL':'Colorado Avalanche','STL':'St. Louis Blues','NSH':'Nashville Predators','CGY':'Calgary Flames','EDM':'Edmonton Oilers','MIN':'Minnesota Wild','SEA':'Seattle Kraken','SJS':'San Jose Sharks'}
OUT={'COL':[('MacKinnon',20,30,'injured reserve, lower body, placed Nov 28 (ESPN injuries feed Dec 8)')],
     'CHI':[('Kane',22,18,'injured reserve, lower body, not on the road trip (ESPN injuries feed Dec 8)'),('Bedard',15,18,'injured reserve, shoulder surgery (ESPN injuries feed Dec 8)')],
     'SEA':[('Catton',24,19,'injured reserve, fractured patella, surgery Dec 2 (ESPN injuries feed Dec 8)')],
     'BOS':[('Lindholm',26,22,'injured reserve, wrist surgery, about four months (ESPN injuries feed Dec 8)')]}
s=open(W+'model.py').read()
i=s.index('GAMES = ['); j0=s.index('REPL_PPG')
new=("GAMES = [  # away, home, puck drop Phoenix, venue, away goalie, status, home goalie, status (Daily Faceoff and RotoWire read Tue Dec 8 ~9:45 AM Phoenix (Chrome); stronger status of the two kept)\n"
 + ''.join(f"    {g!r},\n" for g in G) + "]\n"
 + f"T222KEY = {{t:t for t in {sum([[g[0],g[1]] for g in G],[])!r}}}\n"
 + f"NAMES = {NM!r}\n"
 + "# Key absences (confirmed out tonight): team -> [(player, games played, points, note)]. Daily input from injury news.\n"
 + f"OUT = {OUT!r}  # Dec 8: ESPN injuries feed (repo pull Dec 8) plus NHL API last game dates\n")
s=s[:i]+new+s[j0:]
s=re.sub(r"SR = \{.*\n", f"SR = {SR!r}  # Sportradar home win %, read Dec 8 ~9:55 AM Phoenix (Sportradar via sports data tool)\n", s)
open(W+'model.py','w').write(s)
s=open(W+'signals.py').read()
i=s.index('AN = {'); j=s.index('WEIGHTS =')
an="AN = {  # Action Network public betting and sharp report read Tue Dec 8 ~9:50 AM Phoenix (Chrome, PRO): moneyline, puck line and total splits; ml_open = Odds API median of books opener (7:13 AM); tot_now = Odds API median of books 9:35 AM\n"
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
CONF={'VGK-MTL':" Fowler Confirmed on Daily Faceoff and RotoWire; Hill Unconfirmed on Daily Faceoff, Expected on RotoWire.",
 'ANA-OTT':" Ullmark Confirmed on both; Dostal Unconfirmed on Daily Faceoff, Expected on RotoWire.",
 'BOS-FLA':" Markstrom Confirmed on both; Swayman Unconfirmed on Daily Faceoff, Expected on RotoWire.",
 'NYR-CAR':" Garand Confirmed on both; Kochetkov Unconfirmed on Daily Faceoff, Expected on RotoWire.",
 'PHI-WPG':" Woll Confirmed on both; Daws Likely on Daily Faceoff, Confirmed on RotoWire.",
 'CHI-PIT':" Murashov Confirmed on both; Knight Likely on Daily Faceoff, Expected on RotoWire.",
 'COL-STL':" Wedgewood Likely on Daily Faceoff, Expected on RotoWire (Blackwood out, ankle; Nabokov started Monday); Hofer Unconfirmed on Daily Faceoff, Expected on RotoWire.",
 'NSH-CGY':" Saros Unconfirmed on Daily Faceoff, Expected on RotoWire. Calgary is not settled: Daily Faceoff lists Devin Cooley (Unconfirmed) and RotoWire expects Dustin Wolf; neither is confirmed, so the card keeps Cooley per the Daily Faceoff rule.",
 'EDM-MIN':" Levi and Wallstedt both Unconfirmed on Daily Faceoff, Expected on RotoWire.",
 'SEA-SJS':" Kokko and Askarov both Unconfirmed on Daily Faceoff, Expected on RotoWire (8:00 PM puck drop)."}
GJ=json.load(open(W+'w/goalies_dec08.json'))['games']
INJ=json.load(open(W+'w/inj.json'))
OUTN={t:' and '.join(x[0] for x in v) for t,v in OUT.items()}
NOTES={}
for a,h,tm,ven,ag,ast,hg,hst in G:
    k=f'{a}-{h}'
    st=f"{ag} {ast}, {hg} {hst} (Daily Faceoff and RotoWire, Dec 8 about 9:45 AM)"
    txt=gdesc(a,ag)+'; '+gdesc(h,hg)+'.'+CONF.get(k,'')
    n=[('Goalie',st,txt)]
    outs=[x for x in INJ.get(k,[]) if x['status'] in ('Out','Injured Reserve','Suspension')]
    dtd=[x for x in INJ.get(k,[]) if x['status']=='Day-To-Day']
    key=[f"{OUTN[t]} ({t})" for t in (a,h) if t in OUTN]
    it=("Out or injured reserve: " + ', '.join(f"{x['player']} ({x['team']})" for x in outs) + '.') if outs else 'No players listed out.'
    if dtd: it+=' Day to day: '+', '.join(f"{x['player']} ({x['team']})" for x in dtd)+'.'
    it+=(' Key absences in the model: '+', '.join(key)+'.') if key else ' No top 4 scorer out, so no model change.'
    n.append(('Injury','ESPN injuries feed, Dec 8 pull',it))
    NOTES[k]=n
SCH={'NYR-CAR':'New York is on the second night of a back to back (lost 9-2 at home to New Jersey Monday); Carolina last played Saturday.',
     'COL-STL':'Colorado is on the second night of a back to back (won 2-1 in a shootout at the Islanders Monday) and is without Nathan MacKinnon and Mackenzie Blackwood; St. Louis last played Sunday.'}
for k,v in SCH.items(): NOTES[k].append(('Schedule','NHL API',v))
s=open(W+'render.py').read()
PUB={'NYR':'94% of moneyline tickets and 97% of the money on Carolina','NSH':'89% of moneyline tickets and 98% of the money on Nashville',
     'ANA':'87% of moneyline tickets and 91% of the money on Ottawa','PHI':'84% of moneyline tickets and 90% of the money on Winnipeg, with Sharp Action on Philadelphia',
     'BOS':'82% of moneyline tickets and money on Florida, with Sharp Action on Boston','CHI':'86% of moneyline tickets and 87% of the money on Pittsburgh'}
new=("PRICED = [  # Dec 8: player props are owned by the props task\n]\nEXPERTS = {}\n"
 f"PUBLIC = {PUB!r}\n"
 f"NOTES = {NOTES!r}\n\n")
i=s.index('PRICED = ['); j=s.index('def esc(s)')
s=s[:i]+new+s[j:]
s=re.sub(r"READ_TIME = '[^']*'","READ_TIME = '9:50 AM (Dec 8)'",s)
s=s.replace('Mon Dec 7, 2026','Tue Dec 8, 2026').replace('Odds API median of books read 11:47 AM Phoenix Dec 7','Odds API median of books read 9:35 AM Phoenix Dec 8').replace('NHL Slate Card · Dec 7','NHL Slate Card · Dec 8')
s=s.replace("Midday run, about 11:50 AM to 1:30 PM Phoenix (COL @ NYI started at 11:00 AM and is skipped). Lines: Odds API median of books, open 7:13 AM, latest read 11:47 AM Phoenix, with 1st period lines and team totals. Goalies from Daily Faceoff and RotoWire at about 11:55 AM; Action Network splits and sharp report read at about 11:50 AM. Player props come from the props task.",
 "Morning run, about 9:40 AM to noon Phoenix. Lines: Odds API median of books, open 7:13 AM, latest read 9:35 AM Phoenix, with 1st period lines and team totals. Goalies from Daily Faceoff and RotoWire at about 9:45 AM; Action Network splits and sharp report read at about 9:50 AM. Player props come from the props task.")
open(W+'render.py','w').write(s)
h=open(W+'hubdocs.py').read()
h=h.replace("D = '2026-12-07'; NOW = '12:30 PM'; DOW = 'Mon'; YD = '2026-12-06'","D = '2026-12-08'; NOW = '10:30 AM'; DOW = 'Tue'; YD = '2026-12-07'")
h=h.replace("(Dec 7)","(Dec 8)").replace('/home/claude/season/nhl/dec07/','/home/claude/season/nhl/dec08/').replace("'/home/claude/season/nhl/dec07/w'","'/home/claude/season/nhl/dec08/w'")
open(W+'hubdocs.py','w').write(h)
for f in ['hubx.py','extra_nov14.py','stdoc.py','b91_nov14.py','gamefix_nov14.py']:
    t=open(W+f).read().replace("'2026-12-07'","'2026-12-08'").replace('/home/claude/season/nhl/dec07/','/home/claude/season/nhl/dec08/'); open(W+f,'w').write(t)
t=open(W+'ttflag.py').read().replace('2026-12-07_','2026-12-08_'); open(W+'ttflag.py','w').write(t)
print('ok', [x for x in NOTES])
