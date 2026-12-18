import re, json, sys
W='/home/claude/season/nhl/dec01c/'
sys.path.insert(0, W)
AN=json.load(open(W+'w/an.json')); DK=json.load(open(W+'w/dk_open.json'))
G=[('CGY','DET','5:00 PM','Little Caesars Arena','Wolf','Likely','Tarasov','Confirmed'),
   ('FLA','NYI','5:00 PM','UBS Arena','Markstrom','Likely','Sorokin','Confirmed'),
   ('VAN','WSH','5:00 PM','Capital One Arena','Meriläinen','Likely','Thompson','Confirmed'),
   ('SJS','NJD','5:30 PM','Prudential Center','Askarov','Likely','Hellebuyck','Confirmed'),
   ('COL','BOS','6:00 PM','TD Garden','Blackwood','Likely','Swayman','Confirmed'),
   ('BUF','EDM','6:00 PM','Rogers Place','Ellis','Confirmed','Levi','Confirmed'),
   ('DAL','SEA','7:40 PM','Climate Pledge Arena','Oettinger','Likely','Daccord','Likely'),
   ('MIN','ANA','8:00 PM','Honda Center','Wallstedt','Likely','Dostal','Likely'),
   ('VGK','LAK','8:00 PM','Crypto.com Arena','Hill','Unconfirmed','Kuemper','Likely')]
SR={('CGY','DET'):58.1,('FLA','NYI'):44.9,('VAN','WSH'):75.7,('SJS','NJD'):70.9,('COL','BOS'):46.0,('BUF','EDM'):57.3,('DAL','SEA'):38.9,('MIN','ANA'):40.4,('VGK','LAK'):46.1}
import teams as TM
NM={'CGY': 'Calgary Flames', 'DET': 'Detroit Red Wings', 'FLA': 'Florida Panthers', 'NYI': 'New York Islanders', 'VAN': 'Vancouver Canucks', 'WSH': 'Washington Capitals', 'SJS': 'San Jose Sharks', 'NJD': 'New Jersey Devils', 'COL': 'Colorado Avalanche', 'BOS': 'Boston Bruins', 'BUF': 'Buffalo Sabres', 'EDM': 'Edmonton Oilers', 'DAL': 'Dallas Stars', 'SEA': 'Seattle Kraken', 'MIN': 'Minnesota Wild', 'ANA': 'Anaheim Ducks', 'VGK': 'Vegas Golden Knights', 'LAK': 'Los Angeles Kings'}
OUT={'COL':[('MacKinnon',20,30,'injured reserve, lower body (ESPN injuries feed Nov 30; last game Nov 12)')],
     'BOS':[('Pastrnak',25,32,'injured reserve, lower body (placed Nov 30, ESPN)'),('Lindholm',26,22,'injured reserve, hand, long term (Bruins Nov 30, ESPN)')],
     'BUF':[('Benson',25,23,'out (ESPN injuries feed Nov 30; last game Nov 25)')],
     'MIN':[('Hughes',24,34,'injured reserve, upper body (ESPN; last game Nov 19)')],
     'ANA':[('Carlsson',24,29,'injured reserve (ESPN; last game Nov 21)')],
     'SEA':[('Catton',24,19,'injured reserve (placed Nov 30, ESPN)')],
     'WSH':[('Chychrun',24,16,'injured reserve, upper body (placed Nov 30, ESPN)')],
     'VAN':[('Pettersson',24,23,'injured reserve, upper body (placed Nov 28, ESPN; last game Nov 19)')]}
s=open(W+'model.py').read()
i=s.index('GAMES = ['); j0=s.index('REPL_PPG')
new=("GAMES = [  # away, home, puck drop Phoenix, venue, away goalie, status, home goalie, status (CLOSE-OUT: Daily Faceoff and RotoWire read Tue Dec 1 ~9:40 AM Phoenix (Chrome); stronger status of the two kept)\n"
 + ''.join(f"    {g!r},\n" for g in G) + "]\n"
 + f"T222KEY = {{t:t for t in {sum([[g[0],g[1]] for g in G],[])!r}}}\n"
 + f"NAMES = {NM!r}\n"
 + "# Key absences (confirmed out tonight): team -> [(player, games played, points, note)]. Daily input from injury news.\n"
 + f"OUT = {OUT!r}  # Dec 1 close-out: ESPN injuries feed (repo pull Dec 1 morning) plus NHL API last game dates\n")
s=s[:i]+new+s[j0:]
s=re.sub(r"SR = \{.*\n", f"SR = {SR!r}  # Sportradar home win %, read Nov 30 ~9:35 PM Phoenix (carried from preview)\n", s)
open(W+'model.py','w').write(s)
s=open(W+'signals.py').read()
i=s.index('AN = {'); j=s.index('WEIGHTS =')
an="AN = {  # CLOSE-OUT: Action Network public betting and sharp report read Tue Dec 1 ~9:30 AM Phoenix (Chrome, PRO): moneyline, puck line and total splits; ml_open = ESPN DraftKings 7:13 AM opener; tot_now = ESPN DraftKings 9:20 AM (credit pause)\n"
for k,v in AN.items():
    v=dict(v); v['ml_open']=tuple(v['ml_open']); v.pop('n_bets'); v.pop('an_open_total')
    an+=f" {k!r}: dict({', '.join(f'{a}={b!r}' for a,b in v.items())}),\n"
an+="}\nDK = {  # second source: ESPN DraftKings line (ESPN DraftKings opener 7:13 AM Phoenix Dec 1; credit pause, one book)\n"
for k,v in DK.items(): an+=f" {k!r}: {{'ml': {tuple(v['ml'])!r}, 'pl': {tuple(v['pl'])!r}, 'total': {tuple(v['total'])!r}}},\n"
an+="}\n"
s=s[:i]+an+s[j:]
open(W+'signals.py','w').write(s)
# render notes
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
GJ=json.load(open(W+'w/goalies_dec01c.json'))['games']
CONF={'BUF-EDM':' Buffalo starts Colten Ellis (RotoWire Confirmed, Daily Faceoff Likely Dec 1 6:13 AM; CBS Sports: tending twine in Edmonton), not Ukko-Pekka Luukkonen as projected last night.',
      'COL-BOS':" Daily Faceoff and RotoWire both now list Mackenzie Blackwood, the Colorado No. 1, replacing last night's Scott Wedgewood projection.",
      'VGK-LAK':" Daily Faceoff lists Adin Hill (Unconfirmed); RotoWire expects Carter Hart (No. 1 by starts). Neither is confirmed at 9:40 AM, so the card keeps Daily Faceoff's Hill."}
INJ=json.load(open(W+'w/inj.json'))
OUTN={t:' and '.join(x[0] for x in v) for t,v in OUT.items()}
NOTES={}
for a,h,tm,ven,ag,ast,hg,hst in G:
    k=f'{a}-{h}'
    st=f"{ag} {ast}, {hg} {hst} (Daily Faceoff and RotoWire, Dec 1 about 9:40 AM)"
    txt=gdesc(a,ag)+'; '+gdesc(h,hg)+'.'+CONF.get(k,'')
    n=[('Goalie',st,txt)]
    outs=[x for x in INJ.get(k,[]) if x['status'] in ('Out','Injured Reserve','Suspension')]
    dtd=[x for x in INJ.get(k,[]) if x['status']=='Day-To-Day']
    key=[f"{OUTN[t]} ({t})" for t in (a,h) if t in OUTN]
    it=("Out or injured reserve: " + ', '.join(f"{x['player']} ({x['team']})" for x in outs) + '.') if outs else 'No players listed out.'
    if dtd: it+=' Day to day: '+', '.join(f"{x['player']} ({x['team']})" for x in dtd)+'.'
    it+=(' Key absences in the model: '+', '.join(key)+'.') if key else ' No top 4 scorer out, so no model change.'
    n.append(('Injury','ESPN injuries feed, Dec 1 morning pull',it))
    NOTES[k]=n
NOTES['VGK-LAK'].append(('Lineup','NHL API game logs','Mark Stone missed Vegas\'s Nov 28 game and is not on the ESPN injury list; status unknown, left in the model.'))
NOTES['COL-BOS'].append(('Lineup','ESPN injuries feed','Martin Necas (day to day) missed Colorado\'s Nov 28 game; left in the model as questionable.'))
s=open(W+'render.py').read()
PUB={'CGY':'86% of moneyline tickets and 82% of the money on Detroit, with Sharp Action on Calgary','FLA':'82% of moneyline tickets and 83% of the money on Florida, with Sharp Action on the Islanders',
 'VAN':'93% of moneyline tickets and 88% of the money on Washington, with Sharp Action on Washington','SJS':'94% of moneyline tickets and 92% of the money on New Jersey',
 'COL':'75% of moneyline tickets and 79% of the money on Colorado, with Sharp Action on Boston','BUF':'88% of moneyline tickets and 98% of the money on Edmonton, with Sharp Action on Buffalo','DAL':'91% of moneyline tickets and 95% of the money on Dallas, with Sharp Action on Dallas',
 'MIN':'91% of moneyline tickets and 95% of the money on Minnesota (PRO Systems on Minnesota)','VGK':'86% of moneyline tickets and 93% of the money on Vegas (PRO Systems on Vegas; Sharp Action on the Kings and on the Under)'}
new=("PRICED = [  # Dec 1 preview (built Nov 30 ~9:35 PM): player props are owned by the 10:35 AM props task (close-out Dec 1 ~9:45 AM)\n]\nEXPERTS = {}\n"
 f"PUBLIC = {PUB!r}\n"
 f"NOTES = {NOTES!r}\n\n")
i=s.index('PRICED = ['); j=s.index('def esc(s)')
s=s[:i]+new+s[j:]
s=re.sub(r"READ_TIME = '[^']*'","READ_TIME = '9:20 AM (Dec 1, close-out)'",s)
s=s.replace('Mon Nov 30, 2026','Tue Dec 1, 2026').replace('ESPN DraftKings read 9:20 AM Phoenix (credit pause)','ESPN DraftKings read 9:20 AM Phoenix Dec 1 (credit pause)').replace('NHL Slate Card · Nov 30','NHL Slate Card · Dec 1')
open(W+'render.py','w').write(s)
h=open(W+'hubdocs.py').read()
h=h.replace('/nov30/w','/dec01c/w').replace("'2026-11-30' <= x['date'] <= '2026-12-06'","'2026-11-30' <= x['date'] <= '2026-12-06'")
open(W+'hubdocs.py','w').write(h)
for f in ['hubx.py','extra_nov14.py','stdoc.py','b91_nov14.py']:
    t=open(W+f).read().replace("'2026-11-30'","'2026-12-01'").replace('/nov30/w','/dec01c/w'); open(W+f,'w').write(t)
t=open(W+'ttflag.py').read().replace('2026-11-30_','2026-12-01_'); open(W+'ttflag.py','w').write(t)
print('ok', [x for x in NOTES])
