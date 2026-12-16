import re, json, pathlib
D = pathlib.Path('/home/claude/season/nba/nov21')
# ---------- model.py daily block
m = (D/'model.py').read_text()
s = m.index('GAMES = [  # away'); e = m.index('NAMES = None')
blk = '''GAMES = [  # away, home, tip Phoenix, venue
 ('MIL', 'PHI', '11:00 AM', 'Xfinity Mobile Arena'),
 ('POR', 'NYK', '5:30 PM', 'Madison Square Garden'),
 ('LAC', 'DAL', '6:00 PM', 'American Airlines Center'),
 ('MEM', 'MIN', '6:00 PM', 'Target Center'),
 ('NOP', 'SAS', '6:00 PM', 'Frost Bank Center'),
 ('BOS', 'SAC', '8:00 PM', 'Golden 1 Center'),
]
# Neutral-site games: a key here gets no home edge.
NEUTRAL = set()
SR = {}   # Sportradar not read Nov 21; the projection uses the model alone
# Starters (or last season's 28+ minute players) ruled OUT. Points of margin lost; star 4 to 6, starter 2 to 3. Shares from repo ESPN box scores.
INJ_ADJ = {'PHI':(3.5, 'Jaylen Brown (hamstring, 14 starts, 22.6 points, 17% of 76ers points) out; Dean Wade (hamstring, 6 starts) and Adem Bona out'),
 'MEM':(4.5, 'Cameron Boozer (ankle, 16 starts, 16.6 points) and Ty Jerome (hip, 11 starts, 25.4 points, out since Nov 13) out; Jerami Grant (10.6 points off the bench), Javon Small, GG Jackson and Scotty Pippen Jr. also out'),
 'SAS':(2.5, 'Dylan Harper (hip, 15 starts, 18.4 points, 15% of Spurs points) out; Tobias Harris and Jayden Quaintance also out'),
 'SAC':(1.5, 'Precious Achiuwa (lower leg, 9 starts, 9.5 points) out; Ben Simmons and Maxime Raynaud also out'),
 'NOP':(1.0, 'Dejounte Murray (ankle, 9 starts, out since Nov 11) and Bennedict Mathurin (foot) out; Trendon Watford and Bryce McGowens also out'),
 'MIN':(0.5, 'Anthony Edwards (knee) out since Oct 26; Donte DiVincenzo and Jaylen Clark out'),
 'POR':(0.5, 'Ja Morant (hamstring) out since Oct 29; Shaedon Sharpe, Vit Krejci and Chris Youngblood out'),
 'NYK':(0.5, 'Jordan Clarkson (foot, 4.9 points off the bench) out'),
}
# Day-to-day starters: game grades LOW until confirmed at warmups.
QUESTIONABLE = {'MIL-PHI':'Tyrese Maxey (foot) is day-to-day for Philadelphia (15 starts, 26.5 points, 22% of 76ers points); he last played Nov 16',
 'POR-NYK':'Deni Avdija (foot) is day-to-day for Portland (13 starts, 24.2 points, 18% of Trail Blazers points) and OG Anunoby (calf) for New York (15 starts, 16.3 points)',
 'LAC-DAL':'P.J. Washington (shoulder) is day-to-day for Dallas (15 starts, 14.0 points, 12% of Mavericks points)',
 'BOS-SAC':'Jayson Tatum (rest, 14 starts, 26.4 points, 22% of Celtics points) and Derrick White (shoulder, 15 starts) are day-to-day for Boston'}
ROSTER = {}
TRAVEL = {
 'MIL':'One day off: lost 124-114 at home vs POR on 11-19; away tonight.',
 'PHI':'Two days off: won 121-116 at ORL on 11-18; home tonight.',
 'POR':'One day off: won 124-114 at MIL on 11-19; away tonight.',
 'NYK':'One day off: won 102-99 at MIN on 11-19; home tonight.',
 'LAC':'One day off: lost 124-112 at SAS on 11-19; away tonight.',
 'DAL':'Two days off: beat GSW 116-94 at home on 11-18; home tonight.',
 'MEM':'One day off: beat GSW 126-98 at home on 11-19; away tonight.',
 'MIN':'One day off: lost 102-99 at home vs NYK on 11-19; home tonight.',
 'NOP':'Back-to-back with travel: lost 126-120 at OKC on 11-20; away tonight.',
 'SAS':'One day off: beat LAC 124-112 at home on 11-19; home tonight.',
 'BOS':'Two days off: lost 105-101 at DEN on 11-18; away tonight.',
 'SAC':'Back-to-back with travel: lost 106-104 at LAL on 11-20; home tonight.',
}
'''
(D/'model.py').write_text(m[:s] + blk + m[e:])
# ---------- signals AN
spl = open('/home/claude/an/splits_nov21.txt').read().split('#NBA')[1].split('#NHL')[0]
sh = open('/home/claude/an/sharp_nov21.txt').read().split('#NBA')[1].split('#NHL')[0]
def lines(fn):
    L = {}
    for ln in open(fn).read().splitlines()[1:]:
        t, rest = ln.split(':', 1); f = [x.strip() for x in rest.split('|')]
        sp = f[0].split(); ou = f[1].split(); L[t] = dict(sp=float(sp[0]), ml=int(f[2]), tot=float(ou[0][1:]))
    return L
OPEN, NOW = lines(D/'t222.txt'), lines(D/'t222_now.txt')
NM = {'SA': 'Sharp Action', 'BM': 'Big Money', 'PS': 'PRO Systems'}; SIG = {}; mk = None
for ln in sh.strip().splitlines():
    ln = ln.strip()
    if ln.startswith('['): mk = ln[1:-1]; continue
    if not ln or ln.startswith('#'): continue
    g, *cols = ln.split(); k = g.replace('/', '-')
    for i in range(0, len(cols), 2):
        code, v = cols[i], cols[i+1]
        if code in NM:
            for j, ch in enumerate(v):
                if ch == 'Y': SIG.setdefault(k, {}).setdefault(mk, {})[NM[code]] = ({'total': 'OU'}.get(mk, 'AH'))[j]
AN = {}
for ln in spl.strip().splitlines():
    f = ln.split('|'); a, h = f[0], f[1]; k = f'{a}-{h}'
    s = re.match(r'S([+-]?[\d.]+)@([+-]?\d+):(\d+)/(\d+)', f[6]); mm = re.match(r'M([+-]?\d+)/([+-]?\d+):(\d+)/(\d+)', f[7])
    t = re.match(r'T([\d.]+):(\d+)/(\d+)', f[8]); o = re.match(r'O([+-]?[\d.]+),([\d.]+)', f[9])
    sg = SIG.get(k, {})
    AN[k] = dict(ml_open=(OPEN[a]['ml'], OPEN[h]['ml']), bets=100-int(mm.group(3)), money=100-int(mm.group(4)), sp_open=-float(o.group(1)),
                 sp_bets=100-int(s.group(3)), sp_money=100-int(s.group(4)), tot_open=float(o.group(2)), tot_now=f"{NOW[a]['tot']:g}",
                 o_bets=int(t.group(2)), o_money=int(t.group(3)), sig_ml=sg.get('ml', {}), sig_sp=sg.get('spread', {}), sig_tot=sg.get('total', {}), n_bets=int(f[5]))
sg = (D/'signals.py').read_text(); s = sg.index('AN = {'); e = sg.index('# Model Projections')
body = '"""Nov 21: Action Network consensus splits (book 15) read 9:05 AM and sharp report 9:15 AM in Chrome. sp_open and tot_open are the Action Network book 30 open; ml_open the Odds API opening median; tot_now the Odds API latest read (8:52 AM)."""\nAN = {\n' + ''.join(f" {k!r}: dict({', '.join(f'{kk}={vv!r}' for kk, vv in v.items())}),\n" for k, v in AN.items()) + '}\n'
pre = sg[:s]; pre = pre[:pre.rfind('"""', 0, pre.rfind('"""'))] if pre.strip().endswith('"""') else pre
(D/'signals.py').write_text(pre + body + sg[e:])
for k, v in AN.items(): print(k, v)
# ---------- experts
ex = []
txt = open('/home/claude/an/experts_goalies_nov21.txt').read().split('#NBA')[1].split('#NHL')[0]
for ln in txt.strip().splitlines():
    g, nm, plat, recd, pick, price, units = ln.split('|'); a, h = g.split('@')
    tm, ln_ = pick.rsplit(' ', 1)
    ex.append(dict(game=f'{a}-{h}', name=nm, platform=f'Action Network ({plat})', pick=pick, market='Spread', side='A' if tm == a else 'H', line=ln_, price=price, units=units, record=recd,
                   list_url='https://www.actionnetwork.com/nba/picks'))
(D/'experts.json').write_text(json.dumps(ex, indent=1))
print(len(ex), 'experts')
