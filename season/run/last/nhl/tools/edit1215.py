import re, json, sys
W='/home/claude/season/nhl/dec15/'
RT=json.load(open(W+'w/read_at.json'))  # {'an':'9:10 AM','goalies':'9:05 AM','odds':'9:00 AM','odds_utc':'1600','open':'7:13 AM'}
sys.path.insert(0, W)
AN=json.load(open(W+'w/an.json')); DK=json.load(open(W+'w/dk_open.json'))
G=[tuple(g) for g in json.load(open(W+'w/G.json'))]
SR={('FLA','BOS'):49.6,('CGY','BUF'):58.6,('NYR','NJD'):68.2,('TBL','PIT'):45.7,('CAR','CBJ'):30.3,('LAK','DET'):49.2,('WPG','STL'):54.4,('SEA','NSH'):65.5,('TOR','MIN'):63.5,('NYI','UTA'):52.9}  # WSH-DAL: no Sportradar win % posted at 7:30 AM
NM={'FLA':'Florida Panthers','BOS':'Boston Bruins','CGY':'Calgary Flames','BUF':'Buffalo Sabres','NYR':'New York Rangers','NJD':'New Jersey Devils','TBL':'Tampa Bay Lightning','PIT':'Pittsburgh Penguins','CAR':'Carolina Hurricanes','CBJ':'Columbus Blue Jackets','LAK':'Los Angeles Kings','DET':'Detroit Red Wings','WPG':'Winnipeg Jets','STL':'St. Louis Blues','SEA':'Seattle Kraken','NSH':'Nashville Predators','TOR':'Toronto Maple Leafs','MIN':'Minnesota Wild','NYI':'New York Islanders','UTA':'Utah Mammoth','WSH':'Washington Capitals','DAL':'Dallas Stars'}
OUT={'FLA':[('Tkachuk',33,40,"out (upper body), will not play Monday at Philadelphia or Tuesday at Boston per the Panthers site; ESPN feed Dec 15")],
 'BOS':[('Pastrnak',27,33,'injured reserve since Dec 9, ESPN feed'),('Lindholm',26,22,'injured reserve (wrist surgery), out about four months')],
 'BUF':[('Ostlund',25,15,'injured reserve (undisclosed) since late November, ESPN feed')],
 'NJD':[('Bratt',28,24,'injured reserve (face), retroactive to Dec 1, ESPN feed')],
 'TBL':[('Kucherov',26,33,'day to day (upper body), has missed every game since Nov 28; ESPN feed lists return Dec 15, PROVISIONAL until lineup news'),('Cirelli',24,16,'day to day (lower body), has missed every game since Nov 28; PROVISIONAL until lineup news'),('Hagel',22,25,'injured reserve (lower body)')],
 'SEA':[('Samoskevich',28,19,'injured reserve since Dec 10, ESPN feed'),('Catton',24,19,'injured reserve (fractured patella, surgery)'),('McCann',11,8,'injured reserve (lower body), about 10 weeks')],
 'MIN':[('Kaprizov',34,52,'injured reserve (lower body), expected out 7 to 14 days from Dec 12')],
 'UTA':[('Sergachev',28,26,'injured reserve (lower body) since Nov 30, ESPN feed')],
 'WSH':[('Chychrun',24,16,'injured reserve (upper body)'),('Kyrou',21,14,'injured reserve (upper body) since Nov 27')]}
s=open(W+'model.py').read()
i=s.index('GAMES = ['); j0=s.index('REPL_PPG')
new=(f"GAMES = [  # away, home, puck drop Phoenix, venue, away goalie, status, home goalie, status (Daily Faceoff and RotoWire read Tue Dec 15 ~{RT['goalies']} Phoenix (Chrome); stronger status of the two kept; different goalies and neither confirmed = Daily Faceoff kept)\n"
 + ''.join(f"    {g!r},\n" for g in G) + "]\n"
 + f"T222KEY = {{t:t for t in {sum([[g[0],g[1]] for g in G],[])!r}}}\n"
 + f"NAMES = {NM!r}\n"
 + "# Key absences (confirmed out tonight): team -> [(player, games played, points, note)]. Daily input from injury news.\n"
 + f"OUT = {OUT!r}  # Dec 15: ESPN injuries feed (repo pull Dec 15): top 4 scorers or 0.6+ points per game out\n")
s=s[:i]+new+s[j0:]
s=re.sub(r"SR = \{.*\n", f"SR = {SR!r}  # Sportradar home win %, read Dec 15 ~7:30 AM Phoenix (sports data tool)\n", s)
open(W+'model.py','w').write(s)
s=open(W+'signals.py').read()
i=s.index('AN = {'); j=s.index('WEIGHTS =')
an=f"AN = {{  # Action Network public betting and sharp report read Tue Dec 15 ~{RT['an']} Phoenix (Chrome, PRO): moneyline, puck line and total splits; ml_open = Odds API median of books opener ({RT['open']}); tot_now = Odds API median of books {RT['odds']}\n"
for k,v in AN.items():
    v=dict(v); v['ml_open']=tuple(v['ml_open']); v.pop('n_bets'); v.pop('an_open_total')
    an+=f" {k!r}: dict({', '.join(f'{a}={b!r}' for a,b in v.items())}),\n"
an+=f"}}\nDK = {{  # second source: Odds API median of books opener ({RT['open']} Phoenix Dec 15)\n"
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
GJ=json.load(open(W+'w/goalies_dec15.json'))['games']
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
    st=f"{ag} {ast}, {hg} {hst} (Daily Faceoff and RotoWire, Dec 15 about {RT['goalies']})"
    txt=gdesc(a,ag)+'; '+gdesc(h,hg)+'.'+CONF.get(k,'')
    n=[('Goalie',st,txt)]
    outs=[x for x in INJ.get(k,[]) if x['status'] in ('Out','Injured Reserve','Suspension')]
    dtd=[x for x in INJ.get(k,[]) if x['status']=='Day-To-Day']
    key=[f"{OUTN[t]} ({t})" for t in (a,h) if t in OUTN]
    it=("Out or injured reserve: " + ', '.join(f"{x['player']} ({x['team']})" for x in outs) + '.') if outs else 'No players listed out.'
    if dtd: it+=' Day to day: '+', '.join(f"{x['player']} ({x['team']})" for x in dtd)+'.'
    it+=(' Key absences in the model: '+', '.join(key)+'.') if key else ' No top 4 scorer out, so no model change.'
    n.append(('Injury','ESPN injuries feed, Dec 15 pull',it))
    NOTES[k]=n
SCH=json.load(open(W+'w/sch.json'))
for k,v in SCH.items():
    if k in NOTES: NOTES[k].append(('Schedule','NHL API',v))
s=open(W+'render.py').read()
NMN={k:v.split()[-1] if not v.endswith(('Wings','Leafs','Jackets','Knights')) else ' '.join(v.split()[-2:]) for k,v in NM.items()}
PUB={}
for k,v in AN.items():
    a,h=k.split('-'); fa,fh=NMN[a],NMN[h]
    mt=a if v['money']>=50 else h; tk=v['bets'] if mt==a else 100-v['bets']; mo=v['money'] if mt==a else 100-v['money']
    t=f"{tk}% of moneyline tickets and {mo}% of the money on {NMN[mt]}"
    sa=v['sig_ml'].get('Sharp Action')
    if sa: t+=f", {'with' if (a if sa=='A' else h)==mt else 'but'} Sharp Action on {fa if sa=='A' else fh}"
    om=v['o_money']; side='Over' if om>=50 else 'Under'; t+=f"; {om if om>=50 else 100-om}% of the total money on the {side}"
    st=v['sig_tot'].get('Sharp Action')
    if st: t+=f", Sharp Action on the {'Over' if st=='O' else 'Under'}"
    PUB[a]=t
new=("PRICED = [  # Dec 15: player props are owned by the props task\n]\nEXPERTS = {}\n"
 f"PUBLIC = {PUB!r}\n"
 f"NOTES = {NOTES!r}\n\n")
i=s.index('PRICED = ['); j=s.index('def esc(s)')
s=s[:i]+new+s[j:]
s=re.sub(r"READ_TIME = '[^']*'",f"READ_TIME = '{RT['an']} (Dec 15)'",s)
s=s.replace('Mon Dec 14, 2026','Tue Dec 15, 2026').replace('Odds API median of books read 8:23 AM Phoenix Dec 14',f"Odds API median of books read {RT['odds']} Phoenix Dec 15").replace('NHL Slate Card · Dec 14','NHL Slate Card · Dec 15')
s=s.replace('latest read 8:23 AM Phoenix',f"latest read {RT['odds']} Phoenix").replace('Goalies from Daily Faceoff and RotoWire at about 8:30 AM; Action Network splits and sharp report read at about 8:55 AM',f"Goalies from Daily Faceoff and RotoWire at about {RT['goalies']}; Action Network splits and sharp report read at about {RT['an']}").replace('about 8:25 to 10:30 AM Phoenix',f"about 7:20 AM to {RT.get('end','noon')} Phoenix")
open(W+'render.py','w').write(s)
print('ok', [x for x in NOTES])
