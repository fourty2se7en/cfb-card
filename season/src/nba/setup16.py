import re, json, pathlib
D = pathlib.Path('/home/claude/season/nba/dec18')
m = (D/'model.py').read_text()
s = m.index('GAMES = [  # away'); e = m.index('NAMES = None')
blk = open('/home/claude/season/nba/dec18/w/blk18.txt').read()

(D/'model.py').write_text(m[:s] + blk + m[e:])
# ---------- signals AN
spl = open('/home/claude/season/nba/dec18/an18/splits.txt').read().split('## nba')[1].split('## nhl')[0]
def lines(fn):
    L = {}
    for ln in open(fn).read().splitlines()[1:]:
        t, rest = ln.split(':', 1); f = [x.strip() for x in rest.split('|')]
        sp = f[0].split(); ou = f[1].split(); L[t] = dict(sp=float(sp[0]), ml=int(f[2]), tot=float(ou[0][1:]))
    return L
OPEN, NOW = lines(D/'t222.txt'), lines(D/'t222_now.txt')
REAL = {"OKC","NYK","GSW","UTA","ORL","CLE","LAC","HOU","PHX","LAL","SAC","CHI"}
sh = open('/home/claude/season/nba/dec18/an18/sharp.txt').read()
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
    if a not in REAL:
        AN[k] = dict(ml_open=(OPEN[a]['ml'], OPEN[h]['ml']), bets=50, money=50, sp_open=OPEN[a]['sp'], sp_bets=50, sp_money=50, tot_open=OPEN[a]['tot'], tot_now=f"{NOW[a]['tot']:g}",
                     o_bets=50, o_money=50, sig_ml={}, sig_sp={}, sig_tot={}, n_bets=int(f[3]), no_line=True)
        continue
    s = re.match(r'S([+-]?[\d.]+)@([+-]?\d+):(\d+)/(\d+)', f[4]); mm = re.match(r'M([+-]?\d+)/([+-]?\d+):(\d+)/(\d+)', f[5])
    t = re.match(r'T([\d.]+):(\d+)/(\d+)', f[6]); o = re.match(r'O([+-]?[\d.]+),([\d.]+)', f[7])
    # B: orientation guard (Dec 16). S and O are the HOME spread (dec13 format: TOR@OKC S-4.5 = OKC -4.5); the dec14 read had BKN@DET S8.5 = away
    hs = -NOW[a]['sp']  # Dec 16: guard against the CURRENT line (SAS-TOR flipped from SAS -1.5 to +1.5 since the open)
    if abs(hs) >= 1 and (float(s.group(1)) * hs < 0 or float(o.group(1)) * hs < 0 and abs(float(o.group(1)) + OPEN[a]["sp"]) > 3 and k != "LAL-MIN"):
        raise SystemExit(f'ORIENTATION: {k} S{s.group(1)} / O{o.group(1)} vs Odds API home spread {hs:+g}: splits must be home oriented (S = home spread, ticket % for home)')
    sg = SIG.get(k, {})
    AN[k] = dict(ml_open=(OPEN[a]['ml'], OPEN[h]['ml']), bets=100-int(mm.group(3)), money=100-int(mm.group(4)), sp_open=-float(o.group(1)),
                 sp_bets=100-int(s.group(3)), sp_money=100-int(s.group(4)), tot_open=float(o.group(2)), tot_now=f"{NOW[a]['tot']:g}",
                 o_bets=int(t.group(2)), o_money=int(t.group(3)), sig_ml=sg.get('ml', {}), sig_sp=sg.get('spread', {}), sig_tot=sg.get('total', {}), n_bets=int(f[3]))
sg = (D/'signals.py').read_text(); s = sg.index('AN = {'); e = sg.index('# Model Projections')
body = '"""Game day read Fri Dec 18 about 10:35 AM Phoenix: Action Network consensus splits (publicbetting API, book 15) and sharp report (Chrome, own tab, PRO). sp_open and tot_open are the Action Network book 30 open; ml_open and tot_now the Odds API median of books (open_1413 opener, now_1928 latest)."""\nAN = {\n' + ''.join(f" {k!r}: dict({', '.join(f'{kk}={vv!r}' for kk, vv in v.items())}),\n" for k, v in AN.items()) + '}\n'
pre = sg[:s]; pre = pre[:pre.rfind('"""', 0, pre.rfind('"""'))] if pre.strip().endswith('"""') else pre
(D/'signals.py').write_text(pre + body + sg[e:])
for k, v in AN.items(): print(k, v)
# ---------- experts
ex = []
for ln in open('/home/claude/season/nba/dec18/an18/experts.txt').read().strip().splitlines():
    g, rest = ln.split('::'); a, h = g.split('@')
    if rest.strip() == 'none': continue
    for it in rest.split(' ;; '):
        mm = re.match(r'\s*(.+?) \[(\w+)\] (.+?) ([+-]\d+) ([\d.]+)u (\d+-\d+-\d+) ([+-]?[\d.]+)u\s*$', it)
        nm, typ, pick, price, units, rec, un = mm.groups(); nm=' '.join(nm.split())
        if typ in ('away_over','home_over','away_under','home_under'): continue
        if typ in ('over','under'):
            market = 'Total'; side = 'O' if typ == 'over' else 'U'; line = pick.split()[1]
        elif typ.startswith('ml'):
            market = 'Moneyline'; side = 'A' if typ.endswith('away') else 'H'; line = 'ML'; pick = pick.split()[0] + ' ML'
        else:
            market = 'Spread'; side = 'A' if typ.endswith('away') else 'H'; line = pick.split()[1]
        ex.append(dict(game=f'{a}-{h}', name=nm, platform=f'Action Network ({nm})', pick=pick, market=market, side=side, line=line, price=price,
                       list_url='https://www.actionnetwork.com/nba/picks', units=f'{units}u', record=f'{rec} {float(un):+.1f}u last 30 days',
                       url=f'https://www.actionnetwork.com/picks/profile/{nm.replace(" ","")}'))
(D/'experts.json').write_text(json.dumps(ex, indent=1))
print(len(ex), 'experts')
# ---------- render.py date block, NOTES reset
r = (D/'render.py').read_text()
r = re.sub(r"DATE, DATE_S, DATE_L, DOW = .*\n", "DATE, DATE_S, DATE_L, DOW = '2026-12-18', 'Dec 18', 'Friday, December 18, 2026', 'Fri'\n", r, 1)
r = re.sub(r"READ = '.*'\n", lambda m: "READ = 'Fri Dec 18 about 1:30 PM Phoenix: Odds API median of books (opener 7:13 AM for picks and prices, latest 12:28 PM for moves, first half lines and team totals). Action Network splits, sharp report and experts in Chrome about 1:15 PM. ESPN injury report of Dec 18. Sportradar win chances read about 12:45 PM.'\n", r, count=1)
s = r.index('NOTES = {'); e = r.index('\n', s) + 1 if r[s:].startswith('NOTES = {}') else r.index('\n}\n', s) + 3
notes = 'NOTES = {}\n'
r = r[:s] + notes + r[e:]
(D/'render.py').write_text(r)
(D/'locked_picks.json').write_text('{}')
