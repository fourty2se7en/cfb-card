import re, json, pathlib
D = pathlib.Path('/home/claude/season/nba/nov24')
m = (D/'model.py').read_text()
s = m.index('GAMES = [  # away'); e = m.index('NAMES = None')
blk = open('/home/claude/season/nba/nov24/w/blk24.txt').read()

(D/'model.py').write_text(m[:s] + blk + m[e:])
# ---------- signals AN
spl = open('/home/claude/an/splits_nov24.txt').read().split('## nba')[1].split('## nhl')[0]
def lines(fn):
    L = {}
    for ln in open(fn).read().splitlines()[1:]:
        t, rest = ln.split(':', 1); f = [x.strip() for x in rest.split('|')]
        sp = f[0].split(); ou = f[1].split(); L[t] = dict(sp=float(sp[0]), ml=int(f[2]), tot=float(ou[0][1:]))
    return L
OPEN, NOW = lines(D/'t222.txt'), lines(D/'t222_now.txt')
SIG = {k: {'spread': {'Sharp Action': 'A'}, 'total': {'Sharp Action': 'U'}} for k in ('DET-ORL', 'BOS-WAS', 'DAL-DEN')}; MP = {}  # Nov 24 sharp report (main chat ~10:30 AM): Sharp Action on every road spread and every Under; no moneyline signals
print('SIG', SIG); print('MP', MP)
AN = {}
for ln in spl.strip().splitlines():
    f = ln.split('|'); a, h = f[0], f[1]; k = f'{a}-{h}'
    s = re.match(r'S([+-]?[\d.]+)@([+-]?\d+):(\d+)/(\d+)', f[4]); mm = re.match(r'M([+-]?\d+)/([+-]?\d+):(\d+)/(\d+)', f[5])
    t = re.match(r'T([\d.]+):(\d+)/(\d+)', f[6]); o = re.match(r'O([+-]?[\d.]+),([\d.]+)', f[7])
    sg = SIG.get(k, {})
    AN[k] = dict(ml_open=(OPEN[a]['ml'], OPEN[h]['ml']), bets=100-int(mm.group(3)), money=100-int(mm.group(4)), sp_open=-float(o.group(1)),
                 sp_bets=100-int(s.group(3)), sp_money=100-int(s.group(4)), tot_open=float(o.group(2)), tot_now=f"{NOW[a]['tot']:g}",
                 o_bets=int(t.group(2)), o_money=int(t.group(3)), sig_ml=sg.get('ml', {}), sig_sp=sg.get('spread', {}), sig_tot=sg.get('total', {}), n_bets=int(f[3]))
sg = (D/'signals.py').read_text(); s = sg.index('AN = {'); e = sg.index('# Model Projections')
body = '"""Nov 24: Action Network consensus splits and sharp report read about 10:30 AM (main chat). sp_open and tot_open are the Action Network book 30 open; ml_open the ESPN DraftKings opening read (7:13 AM); tot_now the ESPN DraftKings latest read (10:23 AM)."""\nAN = {\n' + ''.join(f" {k!r}: dict({', '.join(f'{kk}={vv!r}' for kk, vv in v.items())}),\n" for k, v in AN.items()) + '}\n'
pre = sg[:s]; pre = pre[:pre.rfind('"""', 0, pre.rfind('"""'))] if pre.strip().endswith('"""') else pre
(D/'signals.py').write_text(pre + body + sg[e:])
for k, v in AN.items(): print(k, v)
# ---------- experts
ex = []
txt = open('/home/claude/an/sharp_experts_goalies_nov24.txt').read().split('# Experts')[1].split('## NBA\n')[1].split('## NHL')[0]
for ln in txt.strip().splitlines():
    g, rest = ln.split('::')
    if rest.strip() == 'none' or ',' in g: continue
    rest = ';'.join(x for x in rest.split(';') if ' alt ' not in x)
    a, h = g.strip().split('@')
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
r = re.sub(r"DATE, DATE_S, DATE_L, DOW = .*\n", "DATE, DATE_S, DATE_L, DOW = '2026-11-24', 'Nov 24', 'Tuesday, November 24, 2026', 'Tue'\n", r, 1)
r = re.sub(r"READ = '.*'\n", "READ = 'Read Nov 24 about 10:45 AM Phoenix: credit pause, ESPN DraftKings full game lines (opening read 7:13 AM for picks and prices, latest read 10:23 AM for line moves); no first half lines or team totals. Action Network splits and sharp report about 10:30 AM (main chat).'\n", r, 1)
s = r.index('NOTES = {'); e = r.index('\n}\n', s) + 3
notes = 'NOTES = {}\n'
r = r[:s] + notes + r[e:]
(D/'render.py').write_text(r)
(D/'locked_picks.json').write_text('{}')
