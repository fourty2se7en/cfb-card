import re, json, sys
W='/home/claude/season/nhl/dec12/'
sys.path.insert(0, W)
AN=json.load(open(W+'w/an.json')); DK=json.load(open(W+'w/dk_open.json'))
G=[tuple(g) for g in json.load(open(W+'w/G.json'))]
SR={('NJD','BOS'):40.9,('MTL','CBJ'):47.3,('PIT','TBL'):57.0,('WPG','MIN'):64.3,('ANA','BUF'):54.3,('VGK','TOR'):43.4,('EDM','OTT'):56.2,('FLA','DET'):36.8,('UTA','CHI'):35.2,('STL','DAL'):62.0}
NM={'NJD':'New Jersey Devils','BOS':'Boston Bruins','MTL':'Montreal Canadiens','CBJ':'Columbus Blue Jackets','PIT':'Pittsburgh Penguins','TBL':'Tampa Bay Lightning','WPG':'Winnipeg Jets','MIN':'Minnesota Wild','ANA':'Anaheim Ducks','BUF':'Buffalo Sabres','VGK':'Vegas Golden Knights','TOR':'Toronto Maple Leafs','EDM':'Edmonton Oilers','OTT':'Ottawa Senators','FLA':'Florida Panthers','DET':'Detroit Red Wings','UTA':'Utah Mammoth','CHI':'Chicago Blackhawks','STL':'St. Louis Blues','DAL':'Dallas Stars','WSH':'Washington Capitals','COL':'Colorado Avalanche','NSH':'Nashville Predators','SEA':'Seattle Kraken','VAN':'Vancouver Canucks','LAK':'Los Angeles Kings'}
OUT={'NJD':[('Bratt',28,24,'injured reserve (face), ESPN feed')],
 'BOS':[('Pastrnak',27,33,'injured reserve since Dec 9, ESPN feed'),('Lindholm',26,22,'injured reserve (wrist surgery), out about four months')],
 'TBL':[('Kucherov',26,33,'out, ESPN feed Dec 11'),('Hagel',22,25,'injured reserve (lower body)')],
 'UTA':[('Sergachev',28,26,'injured reserve (lower body)')],
 'CHI':[('Kane',22,18,'injured reserve (lower body), not on the road trip')],
 'WSH':[('Chychrun',24,16,'injured reserve (upper body)')],
 'COL':[('MacKinnon',20,30,'injured reserve (lower body), skating without gear')],
 'VAN':[('Pettersson',24,23,'injured reserve (upper body), no timeline')]}
s=open(W+'model.py').read()
i=s.index('GAMES = ['); j0=s.index('REPL_PPG')
new=("GAMES = [  # away, home, puck drop Phoenix, venue, away goalie, status, home goalie, status (Daily Faceoff and RotoWire read Sat Dec 12 ~7:46 AM Phoenix (Chrome); stronger status of the two kept; different goalies and neither confirmed = Daily Faceoff kept)\n"
 + ''.join(f"    {g!r},\n" for g in G) + "]\n"
 + f"T222KEY = {{t:t for t in {sum([[g[0],g[1]] for g in G],[])!r}}}\n"
 + f"NAMES = {NM!r}\n"
 + "# Key absences (confirmed out tonight): team -> [(player, games played, points, note)]. Daily input from injury news.\n"
 + f"OUT = {OUT!r}  # Dec 12: ESPN injuries feed (repo pull Dec 12): top 4 scorers or 0.6+ points per game out\n")
s=s[:i]+new+s[j0:]
s=re.sub(r"SR = \{.*\n", f"SR = {SR!r}  # Sportradar home win %, read Dec 12 ~7:48 AM Phoenix (sports data tool; COL, SEA, LAK games not posted)\n", s)
open(W+'model.py','w').write(s)
s=open(W+'signals.py').read()
i=s.index('AN = {'); j=s.index('WEIGHTS =')
an="AN = {  # Action Network public betting and sharp report read Sat Dec 12 ~7:47 AM Phoenix (Chrome, PRO): moneyline, puck line and total splits (no puck line splits for VAN-LAK, NSH-SEA); ml_open = Odds API median of books opener (7:13 AM); tot_now = Odds API median of books 7:41 AM\n"
for k,v in AN.items():
    v=dict(v); v['ml_open']=tuple(v['ml_open']); v.pop('n_bets'); v.pop('an_open_total')
    an+=f" {k!r}: dict({', '.join(f'{a}={b!r}' for a,b in v.items())}),\n"
an+="}\nDK = {  # second source: Odds API median of books opener (7:13 AM Phoenix Dec 12)\n"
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
    L=GL[t]; me=[x for x in L if x[0]==g]
    best=max(L,key=lambda x:(int(x[1]),SV.sv(t,x[0])))
    if not me: return f"{g} (no starts for {t} this season), a backup start: {t} No. 1 by starts is {best[0]} ({best[1]} starts, {best[4]})"
    me=me[0]
    s=f"{g} ({me[1]} starts, {me[2]}, {me[3]} GAA, {me[4]})"
    s+= f", a backup start: {t} No. 1 by starts is {best[0]} ({best[1]} starts, {best[4]})" if best[0]!=g else f", {t} No. 1"
    return s
GJ=json.load(open(W+'w/goalies_dec12.json'))['games']
CONF={}
for k,v in GJ.items():
    parts=[]
    for s_ in ('away','home'):
        nm,st,src=v[s_]
        if 'expects' in src:
            parts.append(f"{k.split('-')[0 if s_=='away' else 1]} is not settled: Daily Faceoff lists {nm} (Unconfirmed) and RotoWire expects {src.split('expects ')[1]}; neither is confirmed, so the card keeps {nm} per the Daily Faceoff rule")
        else: parts.append(f"{nm}: {src.replace('DFO','Daily Faceoff').replace('RW','RotoWire')}")
    CONF[k]=' '+'. '.join(parts)+'.'
INJ=json.load(open(W+'w/inj.json'))
OUTN={t:' and '.join(x[0] for x in v) for t,v in OUT.items()}
NOTES={}
for a,h,tm,ven,ag,ast,hg,hst in G:
    k=f'{a}-{h}'
    st=f"{ag} {ast}, {hg} {hst} (Daily Faceoff and RotoWire, Dec 12 about 7:46 AM)"
    txt=gdesc(a,ag)+'; '+gdesc(h,hg)+'.'+CONF.get(k,'')
    n=[('Goalie',st,txt)]
    outs=[x for x in INJ.get(k,[]) if x['status'] in ('Out','Injured Reserve','Suspension')]
    dtd=[x for x in INJ.get(k,[]) if x['status']=='Day-To-Day']
    key=[f"{OUTN[t]} ({t})" for t in (a,h) if t in OUTN]
    it=("Out or injured reserve: " + ', '.join(f"{x['player']} ({x['team']})" for x in outs) + '.') if outs else 'No players listed out.'
    if dtd: it+=' Day to day: '+', '.join(f"{x['player']} ({x['team']})" for x in dtd)+'.'
    it+=(' Key absences in the model: '+', '.join(key)+'.') if key else ' No top 4 scorer out, so no model change.'
    n.append(('Injury','ESPN injuries feed, Dec 12 pull',it))
    NOTES[k]=n
SCH={'FLA-DET':'Detroit is on the second night of a back to back (lost 5-4 in overtime to the Rangers Friday); Florida last played Thursday.',
     'VAN-LAK':'Los Angeles is on the second night of a back to back (lost 5-2 at San Jose Friday); Vancouver last played Thursday (5-1 loss to Nashville).',
     'WSH-COL':'Colorado has had three days off (last played Tuesday); Washington won 6-3 at Seattle Thursday.'}
for k,v in SCH.items(): NOTES[k].append(('Schedule','NHL API',v))
s=open(W+'render.py').read()
PUB={'NJD':'85% of moneyline tickets and 94% of the money on New Jersey','FLA':'93% of moneyline tickets and 99% of the money on Florida','VGK':'92% of tickets and 86% of the money on Vegas',
 'UTA':'90% of tickets and 98% of the money on Utah, with Sharp Action on Chicago','VAN':'96% of moneyline tickets on Los Angeles','NSH':'85% of tickets and 94% of the money on Nashville',
 'EDM':'57% of tickets on Ottawa but 88% of the money on Edmonton, with Big Money on the Oilers','PIT':'86% of tickets on Tampa Bay, with Sharp Action on Pittsburgh'}
new=("PRICED = [  # Dec 12: player props are owned by the props task\n]\nEXPERTS = {}\n"
 f"PUBLIC = {PUB!r}\n"
 f"NOTES = {NOTES!r}\n\n")
i=s.index('PRICED = ['); j=s.index('def esc(s)')
s=s[:i]+new+s[j:]
s=re.sub(r"READ_TIME = '[^']*'","READ_TIME = '7:47 AM (Dec 12)'",s)
s=s.replace('Fri Dec 11, 2026','Sat Dec 12, 2026').replace('Odds API median of books read 12:21 PM Phoenix Dec 11','Odds API median of books read 7:41 AM Phoenix Dec 12').replace('NHL Slate Card · Dec 11','NHL Slate Card · Dec 12')
s=s.replace("Midday run, about 12:30 to 2:30 PM Phoenix. Lines: Odds API median of books, open 7:13 AM, latest read 12:21 PM Phoenix, with 1st period lines and team totals. Goalies from Daily Faceoff and RotoWire at about 12:50 PM; Action Network splits and sharp report read at about 12:45 PM. Player props come from the props task.",
 "Morning run, about 7:40 to 8:30 AM Phoenix. Lines: Odds API median of books, open 7:13 AM, latest read 7:41 AM Phoenix, with 1st period lines and team totals. Goalies from Daily Faceoff and RotoWire at about 7:46 AM; Action Network splits and sharp report read at about 7:47 AM. Player props come from the props task.")
open(W+'render.py','w').write(s)
h=open(W+'hubdocs.py').read()
h=h.replace("D = '2026-12-11'; NOW = '1:30 PM'; DOW = 'Fri'; YD = '2026-12-10'","D = '2026-12-12'; NOW = '9:30 AM'; DOW = 'Sat'; YD = '2026-12-11'")
h=h.replace("(Dec 11)","(Dec 12)").replace('/home/claude/season/nhl/dec11/','/home/claude/season/nhl/dec12/')
open(W+'hubdocs.py','w').write(h)
for f in ['hubx.py','extra_nov14.py','stdoc.py','b91_nov14.py','gamefix_nov14.py','autosum.py','fatigue_back.py']:
    t=open(W+f).read().replace("'2026-12-11'","'2026-12-12'").replace('/home/claude/season/nhl/dec11/','/home/claude/season/nhl/dec12/'); open(W+f,'w').write(t)
t=open(W+'ttflag.py').read().replace('2026-12-11_','2026-12-12_'); open(W+'ttflag.py','w').write(t)
print('ok', [x for x in NOTES])
