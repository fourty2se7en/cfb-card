import re, json, sys
W='/home/claude/season/nhl/dec02/'
sys.path.insert(0, W)
AN=json.load(open(W+'w/an.json')); DK=json.load(open(W+'w/dk_open.json'))
G=[('TBL','MTL','5:30 PM','Bell Centre','Vasilevskiy','Likely','Fowler','Confirmed'),
   ('PIT','STL','6:00 PM','Enterprise Center','Silovs','Likely','Hofer','Likely'),
   ('WPG','UTA','7:30 PM','Delta Center','Daws','Unconfirmed','Vejmelka','Likely')]
SR={('TBL','MTL'):55.2,('PIT','STL'):55.1,('WPG','UTA'):54.4}
import teams as TM
NM={'TBL':'Tampa Bay Lightning','MTL':'Montreal Canadiens','PIT':'Pittsburgh Penguins','STL':'St. Louis Blues','WPG':'Winnipeg Jets','UTA':'Utah Mammoth'}
OUT={'TBL':[('Kucherov',26,33,'out, undisclosed (ESPN injuries feed Dec 1; expected back about Dec 5)'),('Hagel',22,25,'out, lower body (ESPN injuries feed Dec 1; expected back about Dec 5)')],
     'UTA':[('Sergachev',28,26,'injured reserve, lower body (placed Nov 30, NHL Media Site via ESPN)'),('Schmaltz',19,20,'injured reserve (ESPN injuries feed; last game Nov 15)')]}
s=open(W+'model.py').read()
i=s.index('GAMES = ['); j0=s.index('REPL_PPG')
new=("GAMES = [  # away, home, puck drop Phoenix, venue, away goalie, status, home goalie, status (CLOSE-OUT: Daily Faceoff and RotoWire read Wed Dec 2 ~10:10 AM Phoenix (Chrome); stronger status of the two kept)\n"
 + ''.join(f"    {g!r},\n" for g in G) + "]\n"
 + f"T222KEY = {{t:t for t in {sum([[g[0],g[1]] for g in G],[])!r}}}\n"
 + f"NAMES = {NM!r}\n"
 + "# Key absences (confirmed out tonight): team -> [(player, games played, points, note)]. Daily input from injury news.\n"
 + f"OUT = {OUT!r}  # Dec 2: ESPN injuries feed (repo pull Dec 2 morning) plus NHL API last game dates\n")
s=s[:i]+new+s[j0:]
s=re.sub(r"SR = \{.*\n", f"SR = {SR!r}  # Sportradar home win %, read Dec 2 ~10:20 AM Phoenix (Sportradar via sports data tool)\n", s)
open(W+'model.py','w').write(s)
s=open(W+'signals.py').read()
i=s.index('AN = {'); j=s.index('WEIGHTS =')
an="AN = {  # CLOSE-OUT: Action Network public betting and sharp report read Wed Dec 2 ~10:05 AM Phoenix (Chrome, PRO): moneyline, puck line and total splits; ml_open = ESPN DraftKings 7:13 AM opener; tot_now = ESPN DraftKings 9:58 AM (credit pause)\n"
for k,v in AN.items():
    v=dict(v); v['ml_open']=tuple(v['ml_open']); v.pop('n_bets'); v.pop('an_open_total')
    an+=f" {k!r}: dict({', '.join(f'{a}={b!r}' for a,b in v.items())}),\n"
an+="}\nDK = {  # second source: ESPN DraftKings line (ESPN DraftKings opener 7:13 AM Phoenix Dec 2; credit pause, one book)\n"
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
GJ=json.load(open(W+'w/goalies_dec02.json'))['games']
CONF={'WPG-UTA':" Daily Faceoff lists Nico Daws (Unconfirmed); RotoWire expects Stuart Skinner (Expected, WPG No. 1 by starts, 20 starts, .889). Neither is confirmed at 10:10 AM, so the card keeps Daily Faceoff's Daws (5 starts, .912).",
      'TBL-MTL':" Jacob Fowler confirmed by Daily Faceoff (9:04 AM) and RotoWire."}
INJ=json.load(open(W+'w/inj.json'))
OUTN={t:' and '.join(x[0] for x in v) for t,v in OUT.items()}
NOTES={}
for a,h,tm,ven,ag,ast,hg,hst in G:
    k=f'{a}-{h}'
    st=f"{ag} {ast}, {hg} {hst} (Daily Faceoff and RotoWire, Dec 2 about 10:10 AM)"
    txt=gdesc(a,ag)+'; '+gdesc(h,hg)+'.'+CONF.get(k,'')
    n=[('Goalie',st,txt)]
    outs=[x for x in INJ.get(k,[]) if x['status'] in ('Out','Injured Reserve','Suspension')]
    dtd=[x for x in INJ.get(k,[]) if x['status']=='Day-To-Day']
    key=[f"{OUTN[t]} ({t})" for t in (a,h) if t in OUTN]
    it=("Out or injured reserve: " + ', '.join(f"{x['player']} ({x['team']})" for x in outs) + '.') if outs else 'No players listed out.'
    if dtd: it+=' Day to day: '+', '.join(f"{x['player']} ({x['team']})" for x in dtd)+'.'
    it+=(' Key absences in the model: '+', '.join(key)+'.') if key else ' No top 4 scorer out, so no model change.'
    n.append(('Injury','ESPN injuries feed, Dec 2 morning pull',it))
    NOTES[k]=n
NOTES['TBL-MTL'].append(('Lineup','ESPN injuries feed Dec 1','Tampa Bay lists Nikita Kucherov (undisclosed), Brandon Hagel (lower body), Victor Hedman (undisclosed) and Erik Cernak (illness) out, all expected back about Dec 5. Kucherov and Hagel are two of the top 3 Lightning scorers and are removed in the model; Hedman and Cernak are not in the pulled top skaters, so they are notes only. ESPN DraftKings moved Montreal from -125 to -135 and the total from 6.5 to 5.5 since the 7:13 AM open.'))
NOTES['PIT-STL'].append(('Lineup','ESPN injuries feed Dec 2','Jimmy Snuggerud (St. Louis, upper body, 14 goals in 24 games) is a game time decision and needs to come off injured reserve; left in the model as questionable.'))
NOTES['WPG-UTA'].append(('Lineup','ESPN injuries feed Dec 2','Logan Cooley (Utah, 31 points, day to day) is questionable and left in the model; Mikhail Sergachev and Nick Schmaltz are on injured reserve and removed.'))
s=open(W+'render.py').read()
PUB={'TBL':'63% of moneyline tickets and 75% of the money on Montreal, with Sharp Action on Montreal','PIT':'82% of moneyline tickets and 86% of the money on St. Louis, with Sharp Action on Pittsburgh',
 'WPG':'72% of moneyline tickets but only 54% of the money on Utah, with Sharp Action on Winnipeg'}
new=("PRICED = [  # Dec 2 (built ~10:25 AM): player props are owned by the 10:35 AM props task\n]\nEXPERTS = {}\n"
 f"PUBLIC = {PUB!r}\n"
 f"NOTES = {NOTES!r}\n\n")
i=s.index('PRICED = ['); j=s.index('def esc(s)')
s=s[:i]+new+s[j:]
s=re.sub(r"READ_TIME = '[^']*'","READ_TIME = '9:58 AM (Dec 2)'",s)
s=s.replace('Tue Dec 1, 2026','Wed Dec 2, 2026').replace('ESPN DraftKings read 9:20 AM Phoenix Dec 1 (credit pause)','ESPN DraftKings read 9:58 AM Phoenix Dec 2 (credit pause)').replace('NHL Slate Card · Dec 1','NHL Slate Card · Dec 2')
open(W+'render.py','w').write(s)
h=open(W+'hubdocs.py').read()
h=h.replace('/nov30/w','/dec02/w').replace("'2026-11-30' <= x['date'] <= '2026-12-06'","'2026-11-30' <= x['date'] <= '2026-12-06'")
open(W+'hubdocs.py','w').write(h)
for f in ['hubx.py','extra_nov14.py','stdoc.py','b91_nov14.py']:
    t=open(W+f).read().replace("'2026-11-30'","'2026-12-01'").replace('/nov30/w','/dec02/w'); open(W+f,'w').write(t)
t=open(W+'ttflag.py').read().replace('2026-12-01_','2026-12-02_'); open(W+'ttflag.py','w').write(t)
print('ok', [x for x in NOTES])
