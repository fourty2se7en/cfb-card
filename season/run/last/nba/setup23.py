import re, json, pathlib
D = pathlib.Path('/home/claude/season/nba/nov24')
m = (D/'model.py').read_text()
s = m.index('GAMES = [  # away'); e = m.index('NAMES = None')
blk = open('/home/claude/season/nba/nov24/w/blk23.txt').read()

(D/'model.py').write_text(m[:s] + blk + m[e:])
# ---------- signals AN
spl = open('/home/claude/an/splits_nov23.txt').read().split('## nba')[1].split('## nhl')[0]
sh = open('/home/claude/w_sharp23.txt').read()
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
    s = re.match(r'S([+-]?[\d.]+)@([+-]?\d+):(\d+)/(\d+)', f[4]); mm = re.match(r'M([+-]?\d+)/([+-]?\d+):(\d+)/(\d+)', f[5])
    t = re.match(r'T([\d.]+):(\d+)/(\d+)', f[6]); o = re.match(r'O([+-]?[\d.]+),([\d.]+)', f[7])
    sg = SIG.get(k, {})
    AN[k] = dict(ml_open=(OPEN[a]['ml'], OPEN[h]['ml']), bets=100-int(mm.group(3)), money=100-int(mm.group(4)), sp_open=-float(o.group(1)),
                 sp_bets=100-int(s.group(3)), sp_money=100-int(s.group(4)), tot_open=float(o.group(2)), tot_now=f"{NOW[a]['tot']:g}",
                 o_bets=int(t.group(2)), o_money=int(t.group(3)), sig_ml=sg.get('ml', {}), sig_sp=sg.get('spread', {}), sig_tot=sg.get('total', {}), n_bets=int(f[3]))
sg = (D/'signals.py').read_text(); s = sg.index('AN = {'); e = sg.index('# Model Projections')
body = '"""Nov 23: Action Network consensus splits and sharp report read about 4:20 PM in Chrome. sp_open and tot_open are the Action Network book 30 open; ml_open the ESPN DraftKings opening read; tot_now the ESPN DraftKings latest read (4:07 PM)."""\nAN = {\n' + ''.join(f" {k!r}: dict({', '.join(f'{kk}={vv!r}' for kk, vv in v.items())}),\n" for k, v in AN.items()) + '}\n'
pre = sg[:s]; pre = pre[:pre.rfind('"""', 0, pre.rfind('"""'))] if pre.strip().endswith('"""') else pre
(D/'signals.py').write_text(pre + body + sg[e:])
for k, v in AN.items(): print(k, v)
# ---------- experts
ex = []
txt = open('/home/claude/an/sharp_experts_goalies_nov23.txt').read().split('## NBA\n')[1].split('## NHL')[0]
for ln in txt.strip().splitlines():
    g, rest = ln.split('::')
    if rest.strip() == 'none' or ',' in g: continue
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
r = re.sub(r"DATE, DATE_S, DATE_L, DOW = .*\n", "DATE, DATE_S, DATE_L, DOW = '2026-11-23', 'Nov 23', 'Monday, November 23, 2026', 'Mon'\n", r, 1)
r = re.sub(r"READ = '.*'\n", "READ = 'Read Nov 23 about 4:20 PM Phoenix: credit pause, ESPN DraftKings full game lines (opening read 7:13 AM for picks and prices, latest read 4:07 PM for line moves); no first half lines or team totals. Action Network splits and sharp report about 4:20 PM (Chrome).'\n", r, 1)
s = r.index('NOTES = {'); e = r.index('\n}\n', s) + 3
notes = 'NOTES = {}\n'
r = r[:s] + notes + r[e:]
(D/'render.py').write_text(r)
(D/'locked_picks.json').write_text('{}')
