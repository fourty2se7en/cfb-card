import re, json, pathlib
D = pathlib.Path('/home/claude/season/nba/nov22')
m = (D/'model.py').read_text()
s = m.index('GAMES = [  # away'); e = m.index('NAMES = None')
blk = '''GAMES = [  # away, home, tip Phoenix, venue
 ('DET', 'ATL', '1:30 PM', 'State Farm Arena'),
 ('OKC', 'MIA', '4:00 PM', 'Kaseya Center'),
 ('DEN', 'CHI', '5:00 PM', 'United Center'),
 ('ORL', 'WAS', '5:00 PM', 'Capital One Arena'),
 ('DAL', 'UTA', '5:00 PM', 'Delta Center'),
 ('IND', 'NYK', '6:00 PM', 'Madison Square Garden'),
 ('BOS', 'GSW', '6:30 PM', 'Chase Center'),
]
# Neutral-site games: a key here gets no home edge.
NEUTRAL = set()
SR = {}   # Sportradar not read Nov 22; the projection uses the model alone
# Starters (or last season's 28+ minute players) ruled OUT. Points of margin lost; star 4 to 6, starter 2 to 3. Shares from repo ESPN box scores.
INJ_ADJ = {'CHI':(4.0, 'Norman Powell (hamstring, 13 starts, 20.8 points, 16% of Bulls points) and Caleb Wilson (hand, 10 starts, 18.9 points, out since Nov 11) out; Tobe Awaka also out'),
 'GSW':(3.0, 'Stephen Curry (abdomen, 10 starts, 27.8 points, out since Nov 11) out; Kristaps Porzingis, Jimmy Butler III, Moses Moody and Brandon Williams also out'),
 'DET':(2.0, 'Duncan Robinson (quadriceps, 12 starts, 17.4 points, out since Nov 14) and Jalen Duren (hamstring) out; Ronald Holland II, Taurean Prince and Ebuka Okorie also out'),
 'ATL':(2.0, 'CJ McCollum (calf, 9 starts, 14.5 points, out since Nov 15) and Kingston Flemings (back, 5 starts) out; Jock Landale, Asa Newell, Mouhamed Gueye and Henri Veesaar also out'),
 'UTA':(1.5, 'Lauri Markkanen (hand, 8 starts, 18.0 points, out since Nov 6) and Jaren Jackson Jr. (knee) out; Jusuf Nurkic also out'),
 'OKC':(1.0, 'Chet Holmgren and Jalen Williams (out since Oct 25) and Alex Caruso (hip, 7.4 points off the bench) out; Cason Wallace, Jaylin Williams, Nikola Topic and Thomas Sorber also out'),
 'ORL':(1.0, 'Paolo Banchero (ankle) out since Oct 23; Jonathan Isaac, Noah Penda and Izaiyah Nelson also out'),
 'IND':(1.0, 'Tyrese Haliburton (hamstring) out since Oct 26 and T.J. McConnell (hamstring, 7.0 points off the bench) out; Ben Sheppard and Johnny Furphy also out'),
}
# Day-to-day starters: game grades LOW until confirmed at warmups.
QUESTIONABLE = {'DET-ATL':'Cade Cunningham (knee) is day-to-day for Detroit (14 starts, 25.6 points, 21% of Pistons points)',
 'OKC-MIA':'Shai Gilgeous-Alexander (back) is day-to-day for Oklahoma City (16 starts, 31.7 points, 28% of Thunder points) and Giannis Antetokounmpo (groin) for Miami (15 starts, 28.2 points, 23% of Heat points)',
 'DEN-CHI':'Jalen Smith (illness) is day-to-day for Chicago (13 starts, 13.4 points)',
 'DAL-UTA':'P.J. Washington (illness) is day-to-day for Dallas (15 starts, 14.0 points, 12% of Mavericks points)',
 'IND-NYK':'Pascal Siakam (hip) is day-to-day for Indiana (15 starts, 23.0 points, 19% of Pacers points); Karl-Anthony Towns (illness, 21.3 points) and OG Anunoby (calf, 16.3 points) are day-to-day for New York',
 'BOS-GSW':'Jayson Tatum (rest, 14 starts, 26.4 points, 20% of Celtics points) and Derrick White (shoulder, 15 starts) are day-to-day for Boston'}
ROSTER = {}
TRAVEL = {
 'DET':'One day off: lost 105-102 at home vs TOR on 11-20; away tonight.',
 'ATL':'One day off: beat CHA 111-97 at home on 11-20; home tonight.',
 'OKC':'One day off: beat NOP 126-120 at home on 11-20; away tonight.',
 'MIA':'Three days off: beat MIL 137-130 at home on 11-18; home tonight.',
 'DEN':'One day off: beat HOU 133-124 at home on 11-20; away tonight.',
 'CHI':'One day off: lost 98-94 at home vs WAS on 11-20; home tonight.',
 'ORL':'One day off: won 113-111 at BKN on 11-20; away tonight.',
 'WAS':'One day off: won 98-94 at CHI on 11-20; home tonight.',
 'DAL':'Back-to-back with travel: beat LAC 110-100 at home on 11-21; away tonight.',
 'UTA':'One day off: lost 111-101 at home vs PHX on 11-20; home tonight.',
 'IND':'One day off: lost 128-119 at CLE on 11-20; away tonight.',
 'NYK':'Back-to-back at home: beat POR 97-96 on 11-21; home tonight.',
 'BOS':'Back-to-back with travel: lost 97-96 at SAC on 11-21; away tonight.',
 'GSW':'Two days off: lost 126-98 at MEM on 11-19; home tonight.',
}
'''
(D/'model.py').write_text(m[:s] + blk + m[e:])
# ---------- signals AN
spl = open('/home/claude/an/splits_nov22.txt').read().split('## nba')[1].split('## nhl')[0]
sh = open('/home/claude/an/sharp_nov22.txt').read().split('## NBA SPREAD')[1].split('## NHL')[0]
sh = '## NBA SPREAD' + sh
def lines(fn):
    L = {}
    for ln in open(fn).read().splitlines()[1:]:
        t, rest = ln.split(':', 1); f = [x.strip() for x in rest.split('|')]
        sp = f[0].split(); ou = f[1].split(); L[t] = dict(sp=float(sp[0]), ml=int(f[2]), tot=float(ou[0][1:]))
    return L
OPEN, NOW = lines(D/'t222.txt'), lines(D/'t222_now.txt')
NM = {'SA': 'Sharp Action', 'BM': 'Big Money', 'PS': 'PRO Systems'}; SIG = {}; MP = {}; mk = None
for ln in sh.strip().splitlines():
    ln = ln.strip()
    if ln.startswith('## NBA'): mk = {'SPREAD': 'spread', 'TOTAL': 'total', 'ML': 'ml'}[ln.split()[2]]; continue
    for chunk in ln.split(';'):
        toks = chunk.strip().split()
        if not toks or '@' not in toks[0]: continue
        k = toks[0].replace('@', '-')
        for tk in toks[1:]:
            mm = re.match(r'^(SA|BM|PS|MP|TE)([01])([01])$', tk)
            if not mm: continue
            code, x, y = mm.groups()
            for j, ch in enumerate((x, y)):
                if ch == '1':
                    side = ('OU' if mk == 'total' else 'AH')[j]
                    if code in NM: SIG.setdefault(k, {}).setdefault(mk, {})[NM[code]] = side
                    elif code == 'MP': MP.setdefault(k, {})[mk] = side
print('SIG', SIG); print('MP', MP)
AN = {}
for ln in spl.strip().splitlines():
    f = ln.split('|'); a, h = f[0], f[1]; k = f'{a}-{h}'
    s = re.match(r'S([+-]?[\d.]+)@([+-]?\d+):(\d+)/(\d+)', f[7]); mm = re.match(r'M([+-]?\d+)/([+-]?\d+):(\d+)/(\d+)', f[8])
    t = re.match(r'T([\d.]+):(\d+)/(\d+)', f[9]); o = re.match(r'O([+-]?[\d.]+),([\d.]+)', f[10])
    sg = SIG.get(k, {})
    AN[k] = dict(ml_open=(OPEN[a]['ml'], OPEN[h]['ml']), bets=100-int(mm.group(3)), money=100-int(mm.group(4)), sp_open=-float(o.group(1)),
                 sp_bets=100-int(s.group(3)), sp_money=100-int(s.group(4)), tot_open=float(o.group(2)), tot_now=f"{NOW[a]['tot']:g}",
                 o_bets=int(t.group(2)), o_money=int(t.group(3)), sig_ml=sg.get('ml', {}), sig_sp=sg.get('spread', {}), sig_tot=sg.get('total', {}), n_bets=int(f[6]))
sg = (D/'signals.py').read_text(); s = sg.index('AN = {'); e = sg.index('# Model Projections')
body = '"""Nov 22: Action Network consensus splits (book 15) and sharp report read about 10:20 AM in Chrome. sp_open and tot_open are the Action Network book 30 open; ml_open the Odds API opening median; tot_now the Odds API latest read (10:12 AM)."""\nAN = {\n' + ''.join(f" {k!r}: dict({', '.join(f'{kk}={vv!r}' for kk, vv in v.items())}),\n" for k, v in AN.items()) + '}\n'
pre = sg[:s]; pre = pre[:pre.rfind('"""', 0, pre.rfind('"""'))] if pre.strip().endswith('"""') else pre
(D/'signals.py').write_text(pre + body + sg[e:])
for k, v in AN.items(): print(k, v)
# ---------- experts
ex = []
txt = open('/home/claude/an/experts_goalies_nov22.txt').read().split('## NBA')[1].split('## NHL')[0]
for ln in txt.strip().splitlines():
    g, rest = ln.split('::'); a, h = g.strip().split('@')
    if rest.strip() == 'none': continue
    for it in rest.split(';'):
        mm = re.match(r'\s*(.+?) \((\w+)\) (.+) ([+-]\d+)\s*$', it)
        nm, plat, pick, price = mm.groups()
        if pick.startswith(('Over', 'Under')):
            market = 'Total'; side = 'O' if pick.startswith('Over') else 'U'; line = pick.split()[1]
        elif ' ML' in pick:
            market = 'Moneyline'; tm = pick.split()[0]; side = 'A' if tm == a else 'H'; line = 'ML'
        else:
            market = 'Spread'; tm, line = pick.rsplit(' ', 1); side = 'A' if tm == a else 'H'
        ex.append(dict(game=f'{a}-{h}', name=nm, platform=f'Action Network ({plat})', pick=pick, market=market, side=side, line=line, price=price,
                       list_url='https://www.actionnetwork.com/nba/picks'))
(D/'experts.json').write_text(json.dumps(ex, indent=1))
print(len(ex), 'experts')
# ---------- render.py date block, NOTES reset
r = (D/'render.py').read_text()
r = re.sub(r"DATE, DATE_S, DATE_L, DOW = .*\n", "DATE, DATE_S, DATE_L, DOW = '2026-11-22', 'Nov 22', 'Sunday, November 22, 2026', 'Sun'\n", r, 1)
r = re.sub(r"READ = '.*'\n", "READ = 'Read Nov 22 about 10:20 AM Phoenix: The Odds API median of all books (opening read 7:13 AM for picks and prices, latest read 10:12 AM for line moves). Action Network splits and sharp report about 10:20 AM (Chrome).'\n", r, 1)
s = r.index('NOTES = {'); e = r.index('\n}\n', s) + 3
notes = '''NOTES = {
 'DET-ATL':[('Cade Cunningham day-to-day','ESPN injury report','Cade Cunningham (knee) is day-to-day for Detroit; Duncan Robinson and Jalen Duren are out. Atlanta is without CJ McCollum and Kingston Flemings.')],
 'OKC-MIA':[('Two stars day-to-day','ESPN injury report','Shai Gilgeous-Alexander (back) is day-to-day for Oklahoma City and Giannis Antetokounmpo (groin) for Miami; Oklahoma City is still without Chet Holmgren, Jalen Williams and Alex Caruso.')],
 'DEN-CHI':[('Chicago short two scorers','ESPN injury report','Norman Powell (hamstring) and Caleb Wilson (hand) are out for Chicago and Jalen Smith (illness) is day-to-day.')],
 'DAL-UTA':[('Dallas on a back-to-back','ESPN schedule','Dallas beat the Clippers at home last night and travels to Utah; P.J. Washington (illness) is day-to-day. Utah is without Lauri Markkanen and Jaren Jackson Jr.')],
 'IND-NYK':[('Three day-to-day starters','ESPN injury report','Pascal Siakam (hip) is day-to-day for Indiana; Karl-Anthony Towns (illness) and OG Anunoby (calf) for New York, which plays the second night of a home back-to-back.')],
 'BOS-GSW':[('Golden State without Curry','ESPN injury report','Stephen Curry, Kristaps Porzingis and Jimmy Butler III are out for Golden State; Boston plays the second night of a back-to-back after a 97-96 loss at Sacramento, with Jayson Tatum (rest) and Derrick White (shoulder) day-to-day.')],
}
'''
r = r[:s] + notes + r[e:]
(D/'render.py').write_text(r)
(D/'locked_picks.json').write_text('{}')
