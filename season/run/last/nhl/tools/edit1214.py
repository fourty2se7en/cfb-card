import re, json, sys
W='/home/claude/season/nhl/dec14/'
sys.path.insert(0, W)
AN=json.load(open(W+'w/an.json')); DK=json.load(open(W+'w/dk_open.json'))
G=[tuple(g) for g in json.load(open(W+'w/G.json'))]
SR={('BUF','OTT'):62.3,('FLA','PHI'):45.2,('EDM','MTL'):50.8,('UTA','COL'):57.2,('VAN','SJS'):65.7}
NM={'BUF':'Buffalo Sabres','OTT':'Ottawa Senators','FLA':'Florida Panthers','PHI':'Philadelphia Flyers','EDM':'Edmonton Oilers','MTL':'Montreal Canadiens','UTA':'Utah Mammoth','COL':'Colorado Avalanche','VAN':'Vancouver Canucks','SJS':'San Jose Sharks'}
OUT={'UTA':[('Sergachev',28,26,'injured reserve (lower body) since Nov 30, ESPN feed')],
 'COL':[('MacKinnon',20,30,'injured reserve (lower body), return date unclear, ESPN feed Dec 14')]}
s=open(W+'model.py').read()
i=s.index('GAMES = ['); j0=s.index('REPL_PPG')
new=("GAMES = [  # away, home, puck drop Phoenix, venue, away goalie, status, home goalie, status (Daily Faceoff and RotoWire read Mon Dec 14 ~8:30 AM Phoenix (Chrome); stronger status of the two kept; different goalies and neither confirmed = Daily Faceoff kept)\n"
 + ''.join(f"    {g!r},\n" for g in G) + "]\n"
 + f"T222KEY = {{t:t for t in {sum([[g[0],g[1]] for g in G],[])!r}}}\n"
 + f"NAMES = {NM!r}\n"
 + "# Key absences (confirmed out tonight): team -> [(player, games played, points, note)]. Daily input from injury news.\n"
 + f"OUT = {OUT!r}  # Dec 14: ESPN injuries feed (repo pull Dec 14): top 4 scorers or 0.6+ points per game out\n")
s=s[:i]+new+s[j0:]
s=re.sub(r"SR = \{.*\n", f"SR = {SR!r}  # Sportradar home win %, read Dec 14 ~8:40 AM Phoenix (sports data tool)\n", s)
open(W+'model.py','w').write(s)
s=open(W+'signals.py').read()
i=s.index('AN = {'); j=s.index('WEIGHTS =')
an="AN = {  # Action Network public betting and sharp report read Mon Dec 14 ~8:55 AM Phoenix (Chrome, PRO): moneyline, puck line and total splits; ml_open = Odds API median of books opener (7:13 AM); tot_now = Odds API median of books 8:23 AM\n"
for k,v in AN.items():
    v=dict(v); v['ml_open']=tuple(v['ml_open']); v.pop('n_bets'); v.pop('an_open_total')
    an+=f" {k!r}: dict({', '.join(f'{a}={b!r}' for a,b in v.items())}),\n"
an+="}\nDK = {  # second source: Odds API median of books opener (7:13 AM Phoenix Dec 14)\n"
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
GJ=json.load(open(W+'w/goalies_dec14.json'))['games']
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
    st=f"{ag} {ast}, {hg} {hst} (Daily Faceoff and RotoWire, Dec 14 about 8:30 AM)"
    txt=gdesc(a,ag)+'; '+gdesc(h,hg)+'.'+CONF.get(k,'')
    n=[('Goalie',st,txt)]
    outs=[x for x in INJ.get(k,[]) if x['status'] in ('Out','Injured Reserve','Suspension')]
    dtd=[x for x in INJ.get(k,[]) if x['status']=='Day-To-Day']
    key=[f"{OUTN[t]} ({t})" for t in (a,h) if t in OUTN]
    it=("Out or injured reserve: " + ', '.join(f"{x['player']} ({x['team']})" for x in outs) + '.') if outs else 'No players listed out.'
    if dtd: it+=' Day to day: '+', '.join(f"{x['player']} ({x['team']})" for x in dtd)+'.'
    it+=(' Key absences in the model: '+', '.join(key)+'.') if key else ' No top 4 scorer out, so no model change.'
    n.append(('Injury','ESPN injuries feed, Dec 14 pull',it))
    NOTES[k]=n
SCH={'BUF-OTT':'Buffalo last played Saturday (3-2 home win over Anaheim); Ottawa last played Saturday (1-0 home loss to Edmonton). Neither team is on a back to back.',
 'FLA-PHI':'Florida last played Saturday (5-4 win at Detroit); Philadelphia last played Friday (4-0 home win over Calgary). Neither team is on a back to back.',
 'EDM-MTL':'Edmonton last played Saturday (1-0 win at Ottawa); Montreal last played Saturday (5-2 win at Columbus). Neither team is on a back to back.',
 'UTA-COL':'Utah last played Saturday (7-1 win at Chicago); Colorado last played Saturday (2-0 home loss to Washington). Neither team is on a back to back.',
 'VAN-SJS':'Vancouver last played Saturday (3-2 win at Los Angeles); San Jose last played Friday (5-2 home win over Los Angeles). Neither team is on a back to back.'}
for k,v in SCH.items(): NOTES[k].append(('Schedule','NHL API',v))
s=open(W+'render.py').read()
PUB={'BUF':'90% of moneyline tickets and 94% of the money on Ottawa, but Sharp Action on Buffalo; 73% of the total money on the Over, with Sharp Action on the Under',
 'FLA':'90% of moneyline tickets and 96% of the money on Florida; 95% of the puck line money on Florida -1.5 (Big Money); 79% of the total money on the Over, with Sharp Action on the Under',
 'EDM':'61% of moneyline tickets and 82% of the money on Edmonton, with Sharp Action on the Oilers; 93% of the puck line money on Edmonton',
 'UTA':'88% of moneyline tickets and 87% of the money on Colorado, but Sharp Action on Utah; 94% of total tickets on the Under but 37% of the money on the Over (Big Money Over)',
 'VAN':'92% of moneyline tickets and 96% of the money on San Jose, but Sharp Action on Vancouver; 87% of the puck line money on San Jose -1.5'}
new=("PRICED = [  # Dec 14: player props are owned by the props task\n]\nEXPERTS = {}\n"
 f"PUBLIC = {PUB!r}\n"
 f"NOTES = {NOTES!r}\n\n")
i=s.index('PRICED = ['); j=s.index('def esc(s)')
s=s[:i]+new+s[j:]
s=re.sub(r"READ_TIME = '[^']*'","READ_TIME = '8:55 AM (Dec 14)'",s)
s=s.replace('Sun Dec 13, 2026','Mon Dec 14, 2026').replace('Odds API median of books read 7:55 AM Phoenix Dec 13','Odds API median of books read 8:23 AM Phoenix Dec 14').replace('NHL Slate Card · Dec 13','NHL Slate Card · Dec 14')
s=s.replace('latest read 7:55 AM Phoenix','latest read 8:23 AM Phoenix').replace('Goalies from Daily Faceoff and RotoWire at about 8:00 AM; Action Network splits and sharp report read at about 7:57 AM','Goalies from Daily Faceoff and RotoWire at about 8:30 AM; Action Network splits and sharp report read at about 8:55 AM').replace('about 7:55 to 9:30 AM Phoenix','about 8:25 to 10:30 AM Phoenix')
open(W+'render.py','w').write(s)
print('ok', [x for x in NOTES])
