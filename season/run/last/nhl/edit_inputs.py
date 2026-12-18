import re, json
W='/home/claude/season/nhl/nov30/'
AN=json.load(open('/home/claude/season/nhl/nov30/w/an.json')); DK=json.load(open('/home/claude/season/nhl/nov30/w/dk_open.json'))
G=[('OTT', 'NSH', '11:00 AM', 'Bridgestone Arena', 'Ullmark', 'Likely', 'Saros', 'Likely'), ('CAR', 'NYR', '5:00 PM', 'Madison Square Garden', 'Bussi', 'Likely', 'Korpisalo', 'Confirmed'), ('CBJ', 'PIT', '5:00 PM', 'PPG Paints Arena', 'Talbot', 'Confirmed', 'Murashov', 'Confirmed'), ('PHI', 'TOR', '5:30 PM', 'Scotiabank Arena', 'Woll', 'Unconfirmed', 'Stolarz', 'Likely'), ('CHI', 'WPG', '5:30 PM', 'Canada Life Centre', 'Commesso', 'Likely', 'Skinner', 'Confirmed'), ('MTL', 'UTA', '7:30 PM', 'Delta Center', 'Fowler', 'Confirmed', 'Vejmelka', 'Likely')]
SR={('OTT', 'NSH'): 44.1, ('CAR', 'NYR'): 35.2, ('CBJ', 'PIT'): 51.7, ('CHI', 'WPG'): 71.1, ('PHI', 'TOR'): 54.6, ('MTL', 'UTA'): 49.2}
NM={'OTT': 'Ottawa Senators', 'NSH': 'Nashville Predators', 'CAR': 'Carolina Hurricanes', 'NYR': 'New York Rangers', 'CBJ': 'Columbus Blue Jackets', 'PIT': 'Pittsburgh Penguins', 'PHI': 'Philadelphia Flyers', 'TOR': 'Toronto Maple Leafs', 'CHI': 'Chicago Blackhawks', 'WPG': 'Winnipeg Jets', 'MTL': 'Montreal Canadiens', 'UTA': 'Utah Mammoth'}
OUT={'CHI': [('Kane', 22, 18, 'injured reserve, foot (ESPN injuries feed Nov 30)'), ('Bedard', 15, 18, 'injured reserve, shoulder surgery (ESPN injuries feed Nov 30)')], 'UTA': [('Schmaltz', 19, 20, 'injured reserve (ESPN injuries feed Nov 30)')]}
s=open(W+'model.py').read()
i=s.index('GAMES = ['); j=s.index('def absence_loss')
j0=s.index('REPL_PPG')
new=("GAMES = [  # away, home, puck drop Phoenix, venue, away goalie, status, home goalie, status (Daily Faceoff and RotoWire read Nov 30 ~9:45 AM Phoenix (this run, Chrome); stronger status of the two kept)\n"
 + ''.join(f"    {g!r},\n" for g in G) + "]\n"
 + f"T222KEY = {{t:t for t in {sum([[g[0],g[1]] for g in G],[])!r}}}\n"
 + f"NAMES = {NM!r}\n"
 + "# Key absences (confirmed out tonight): team -> [(player, games played, points, note)]. Daily input from injury news.\n"
 + f"OUT = {OUT!r}  # Nov 30: ESPN injuries feed (repo pull, morning)\n")
s=s[:i]+new+s[j0:]
s=re.sub(r"SR = \{.*\n", f"SR = {SR!r}  # Sportradar home win %, read Nov 30 ~9:50 AM Phoenix\n", s)
open(W+'model.py','w').write(s)
s=open(W+'signals.py').read()
i=s.index('AN = {'); j=s.index('WEIGHTS =')
def tup(x): return tuple(x)
an="AN = {  # Action Network public betting (consensus) read Nov 30 ~9:35 AM Phoenix (this run, Chrome); ml_open and tot_open = ESPN DraftKings open (7:13 AM, credit pause); tot_now = ESPN DraftKings 9:20 AM\n"
for k,v in AN.items():
    v=dict(v); v['ml_open']=tuple(v['ml_open']); v.pop('n_bets'); v.pop('an_open_total')
    an+=f" {k!r}: dict({', '.join(f'{a}={b!r}' for a,b in v.items())}),\n"
an+="}\nDK = {  # second source: ESPN DraftKings opening line (7:13 AM Phoenix open pull, Nov 30; credit pause, one book)\n"
for k,v in DK.items(): an+=f" {k!r}: {{'ml': {tuple(v['ml'])!r}, 'pl': {tuple(v['pl'])!r}, 'total': {tuple(v['total'])!r}}},\n"
an+="}\n"
s=s[:i]+an+s[j:]
open(W+'signals.py','w').write(s)
