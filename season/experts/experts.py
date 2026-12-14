#!/usr/bin/env python3
"""Expert picks from several sources, every sport (Trina, Dec 1: VSiN, CBS, ESPN, Action Network, Covers and more).

Runs read each source in Chrome with the snippets in season/experts/SOURCES.md and save the output as text files in a raw
folder (one file per source: an.txt, cbs.txt, covers.txt, espn.txt, vsin.txt, rotowire.txt, ...). This script turns those
files into expert docs, a per game consensus, and the FG Expert Consensus rule picks.

  python3 season/experts/experts.py build <sport> <date> <rawdir> <hubdir> <outdir>
      hubdir is an unpacked ledger (/tmp/hub). Writes:
        <outdir>/experts/<id>.json         one doc per expert pick (collection sports/<sport>/experts)
        <outdir>/consensus.json            per game, per market: sides, counts, sources, names
        <outdir>/picks/<id>.json           FG Expert Consensus picks (collection sports/<sport>/picks), card or would-be by tier
        <outdir>/game_patch.json           {game_id: {experts, experts_consensus}} to merge into game docs
        <outdir>/pick_patch.json           {pick_id: {experts_add, reasons_add | against_add}} for today's other picks

Expert consensus rule (FG Expert Consensus, key EXPERT_CONSENSUS): a side or total where named experts from at least two
different sources agree. Net = experts on the side minus experts on the other side (one vote per expert per market).
Tier: Strong net 5+, Solid net 3 to 4, Lean net 2. Like every new rule it starts off and logs would-be picks until its
tier has the sport minimum of graded picks with green units (A58). It never changes another rule's pick; on other picks it
adds an Experts line to Why (agree) or Against (disagree).
"""
import glob, gzip, json, os, re, sys, collections

MKT = {'SPREAD': 'Spread', 'POINT SPREAD': 'Spread', 'PUCK LINE': 'Spread', 'RUN LINE': 'Spread', 'ATS': 'Spread',
       'MONEYLINE': 'Moneyline', 'ML': 'Moneyline', 'TOTAL': 'Total', 'GAME TOTAL': 'Total', 'OVER/UNDER': 'Total', 'O/U': 'Total'}
ALIAS = {  # source abbreviations to our game codes, by sport
    'nba': {'PHO': 'PHX', 'GS': 'GSW', 'NY': 'NYK', 'NO': 'NOP', 'SA': 'SAS', 'UTAH': 'UTA', 'WSH': 'WAS', 'BKN': 'BKN', 'BRK': 'BKN', 'CHA': 'CHA', 'CHO': 'CHA'},
    'nhl': {'LV': 'VGK', 'NYIS': 'NYI', 'NJ': 'NJD', 'TB': 'TBL', 'LA': 'LAK', 'SJ': 'SJS', 'MON': 'MTL', 'WAS': 'WSH', 'CLB': 'CBJ', 'NAS': 'NSH', 'VEG': 'VGK', 'UTAH': 'UTA', 'ARI': 'UTA'},
    'nfl': {'WSH': 'WAS', 'JAC': 'JAX', 'LA': 'LAR', 'KAN': 'KC', 'GNB': 'GB', 'NWE': 'NE', 'NOR': 'NO', 'SFO': 'SF', 'TAM': 'TB'},
}
SRCNAME = {'COVERS': 'Covers', 'VSIN': 'VSiN', 'ESPN': 'ESPN', 'CBS': 'CBS Sports', 'PICKSWISE': 'Pickswise', 'ROTOWIRE': 'RotoWire', 'DIMERS': 'Dimers', 'FOX': 'FOX Sports', 'SI': 'SI Betting'}
MIN = {'nba': 20, 'nhl': 20, 'ncaam': 20, 'nfl': 10, 'fbs': 10}


def norm(s): return re.sub(r'[^a-z0-9 ]', '', str(s or '').lower().replace('&', 'and').replace('st.', 'state')).strip()


def load_games(sport, date, hub):
    G = {}
    for f in glob.glob(f'{hub}/sports/{sport}/games/{date}_*.json'):
        g = json.load(open(f)); gid = os.path.basename(f)[:-5]; G[gid] = g
    return G


def team_index(sport, G):
    """token -> (game_id, 'away'|'home', code). Tokens: code, alias codes, full name, school or city, nickname."""
    ix = {}
    al = {v: [] for v in ALIAS.get(sport, {}).values()}
    for k, v in ALIAS.get(sport, {}).items(): al.setdefault(v, []).append(k)
    for gid, g in G.items():
        for side in ('away', 'home'):
            t = g.get(side) or {}
            if not isinstance(t, dict): t = {'code': t}
            code = str(t.get('code') or '')
            name = t.get('name') or ''
            toks = {norm(code), norm(name), norm(t.get('short') or '')}
            toks |= {norm(a) for a in al.get(code, [])}
            w = name.split()
            if len(w) >= 2:
                toks.add(norm(w[-1]))                      # nickname (Jazz, Wildcats: ambiguous in college, checked below)
                toks.add(norm(' '.join(w[:-1])))           # school or city (Utah, Wake Forest)
                if len(w) >= 3: toks.add(norm(' '.join(w[-2:]))); toks.add(norm(' '.join(w[:-2])))   # Trail Blazers, Red Wings
            for tk in toks:
                if tk: ix.setdefault(tk, set()).add((gid, side, code))
    return ix


ABBR = {'n': 'north', 'no': 'north', 's': 'south', 'so': 'south', 'se': 'southeastern', 'sw': 'southwestern', 'w': 'western', 'e': 'eastern',
        'wash': 'washington', 'colo': 'colorado', 'tenn': 'tennessee', 'jax': 'jacksonville', 'va': 'virginia', 'chr': 'christian',
        'sf': 'stephen f', 'u': '', 'the': '', 'miss': 'mississippi', 'ark': 'arkansas', 'fla': 'florida', 'ga': 'georgia', 'cal': 'california',
        'mich': 'michigan', 'ill': 'illinois', 'ind': 'indiana', 'ky': 'kentucky', 'la': 'louisiana', 'okla': 'oklahoma', 'pa': 'pennsylvania'}


def expand(t):
    return ' '.join(ABBR.get(w, w) for w in norm(t).split()).strip()


def sim(a, b):
    import difflib
    a, b = expand(a), expand(b)
    if not a or not b: return 0
    if a == b: return 1.0
    r = difflib.SequenceMatcher(None, a, b).ratio()
    aw, bw = set(a.split()), set(b.split())
    if aw and aw <= bw: r = max(r, 0.85)
    return r


def team_names(g, side):
    t = g.get(side) or {}
    if not isinstance(t, dict): t = {'code': t}
    w = (t.get('name') or '').split()
    c = [t.get('code'), t.get('short'), t.get('name'), ' '.join(w[:-1]), ' '.join(w[:-2]) if len(w) > 2 else None]
    return [x for x in c if x]


def match_game(G, away_text, home_text):
    best, bs = None, 0
    for gid, g in G.items():
        sa = max(sim(away_text, n) for n in team_names(g, 'away')); sh = max(sim(home_text, n) for n in team_names(g, 'home'))
        sc = min(sa, sh)
        if sc > bs: best, bs = gid, sc
    return best if bs >= 0.6 else None


def find_team(ix, text):
    """Longest token in text that names exactly one team today."""
    tx = ' ' + norm(text) + ' '
    best = None
    for tk, hits in ix.items():
        if len(hits) == 1 and (' ' + tk + ' ') in tx and (best is None or len(tk) > len(best[0])): best = (tk, next(iter(hits)))
    return best[1] if best else None


def parse_pick(sport, ix, market_hint, pick_text, game_hint=None, G=None, LN=None):
    """-> dict(game_id, market, side ('away'|'home'|'over'|'under'), team, line, price) or None."""
    t = pick_text.strip()
    price = None
    m = re.search(r'\(([+-]\d{3,4}|EVEN|even)\)', t)
    if m: price = 100 if m.group(1).lower() == 'even' else int(m.group(1)); t = t[:m.start()].strip()
    mt = MKT.get((market_hint or '').upper().strip())
    ou = re.match(r'^(?:(.*?)\s+)?(over|under|o|u)\s*(\d+(?:\.\d)?)\b', t, re.I)
    if (mt in (None, 'Total')) and ou and (mt == 'Total' or ou.group(2).lower() in ('over', 'under')):
        side = 'over' if ou.group(2).lower().startswith('o') else 'under'
        g = find_team(ix, ou.group(1) or '') if ou.group(1) else None
        gid = game_hint or (g[0] if g else None)
        if not gid: return None
        return dict(game_id=gid, market='Total', side=side, team=None, line=float(ou.group(3)), price=price)
    if mt not in (None, 'Spread', 'Moneyline'): return None   # props and other markets are not game picks
    sp = re.match(r'^(.*?)\s*([+-]\d+(?:\.\d)?|pk|PK|pick)?\s*$', t)
    name, line = (sp.group(1), sp.group(2)) if sp else (t, None)
    name = re.sub(r'\b(ML|moneyline|to win|spread|ATS)\b', '', name, flags=re.I).strip()
    g = find_team(ix, name)
    if g and game_hint and g[0] != game_hint: g = None
    if not g and game_hint and G:   # college abbreviations (NCGRN, CLMB): the side whose line or name fits
        gg = G[game_hint]; cand = []
        for sd in ('away', 'home'):
            score = max(sim(name, n) for n in team_names(gg, sd))
            ln_ = (LN or {}).get(game_hint, {}).get('spread_' + sd)
            if line not in (None, '') and line.lower() not in ('pk', 'pick') and ln_ is not None and abs(float(line)) < 100 and abs(ln_ - float(line)) <= 1.5 and (ln_ > 0) == (float(line) > 0): score += 0.5
            cand.append((score, sd))
        cand.sort(reverse=True)
        if cand[0][0] >= 0.5 and cand[0][0] - cand[1][0] >= 0.2:
            sd = cand[0][1]; t = gg.get(sd) or {}; g = (game_hint, sd, t.get('code') if isinstance(t, dict) else t)
    if not g: return None
    gid, side, code = g
    if line and line.lower() in ('pk', 'pick'): line = '0'
    if line and line.lower() not in ('pk', 'pick') and abs(float(line)) >= 100: price, line, mt = int(float(line)), None, 'Moneyline'   # CBS NHL: team and price
    mk = mt or ('Spread' if line not in (None, '') else 'Moneyline')
    if mk == 'Moneyline': line = None
    return dict(game_id=gid, market=mk, side=side, team=code, line=float(line) if line not in (None, '') else None, price=price)


# ---------------- source parsers: each yields dict(source, name, market_hint, pick, game_hint, url, record) ----------------
def src_lines(path, source):
    """Generic line format written by the Chrome snippets: SOURCE|game text|MARKET|PICK|NAME|URL|RECORD (extra fields optional)."""
    for ln in open(path, encoding='utf-8', errors='ignore'):
        p = [x.strip() for x in ln.rstrip('\n').split('|')]
        if len(p) < 5 or p[0].upper() != source.upper(): continue
        yield dict(source=SRCNAME.get(p[0].upper(), p[0]), game_text=p[1], market_hint=p[2], pick=p[3], name=p[4] or p[0],
                   url=p[5] if len(p) > 5 else '', record=p[6] if len(p) > 6 else '')


def src_cbs(path):
    """CBS Sports expert-picks page text (main element innerText). Each game: AWAY, HOME, time, status, [N EXPERT PICKS],
    odds line, spread pick, total pick. The staff pick is free; SportsLine expert picks behind it are subscriber only."""
    L = [x.strip() for x in open(path, encoding='utf-8').read().split('\n') if x.strip()]
    i = 0
    while i < len(L):
        if re.match(r'^\d{1,2}:\d{2}\s*[ap]m$', L[i], re.I) and i >= 2:
            away, home = L[i - 2], L[i - 1]; j = i + 1; picks = []
            while j < len(L) and len(picks) < 2 and not re.match(r'^\d{1,2}:\d{2}\s*[ap]m$', L[j], re.I):
                s = L[j]
                if re.match(r'^[A-Z][A-Z.&\' ]{1,20} ([+-]\d+(\.\d)?|PK)$', s) or re.match(r'^[ou] ?\d+(\.\d)?$', s, re.I): picks.append(s)
                j += 1
            for s in picks:
                if re.match(r'^[ou] ?\d', s, re.I):
                    yield dict(source='CBS Sports', game_text=f'{away} @ {home}', market_hint='Total',
                               pick=('Over ' if s[0].lower() == 'o' else 'Under ') + re.sub(r'^[ou] ?', '', s, flags=re.I), name='CBS Sports staff', url='', record='')
                else:
                    yield dict(source='CBS Sports', game_text=f'{away} @ {home}', market_hint='Spread', pick=s, name='CBS Sports staff', url='', record='')
            i = j
        else: i += 1


def src_article(path, source):
    """Best bets articles (VSiN, RotoWire, ESPN, CBS, Pickswise...). File: first line 'AUTHOR: name', 'URL: ...', then the
    article text. Picks are lines like 'Best Bet: Pacers +7.5 (-118)', 'Pick: Under 145.5', 'Pacers +7.5 (-118 - 1.5 units)'."""
    txt = open(path, encoding='utf-8', errors='ignore').read()
    au = re.search(r'^AUTHOR:\s*(.+)$', txt, re.M); url = re.search(r'^URL:\s*(\S+)', txt, re.M)
    pat = re.compile(r'(?:best bet|pick|prediction|play|bet)\s*[:\-]\s*([A-Za-z.&\' ]+?\s(?:[+-]\d+(?:\.\d)?|ML|moneyline)|(?:over|under)\s\d+(?:\.\d)?)'
                     r'|^([A-Z][A-Za-z.&\' ]{2,30}\s[+-]\d+(?:\.\d)?)\s*\((?:[+-]\d{3}|EVEN)', re.I | re.M)
    seen = set()
    for m in pat.finditer(txt):
        p = (m.group(1) or m.group(2) or '').strip()
        if p.lower() in seen: continue
        seen.add(p.lower())
        pm = re.search(re.escape(p) + r'\s*\(([+-]\d{3})', txt)
        yield dict(source=source, game_text='', market_hint='', pick=p + (f' ({pm.group(1)})' if pm else ''),
                   name=(au.group(1).strip() if au else source), url=url.group(1) if url else '', record='')


def src_an(sport, date, hub):
    """Action Network picks already logged by the run (sports/<sport>/experts)."""
    for f in glob.glob(f'{hub}/sports/{sport}/experts/{date}_*.json'):
        e = json.load(open(f))
        yield dict(source='Action Network', game_text=e.get('game', ''), market_hint=e.get('market', ''), pick=e.get('pick', ''),
                   name=e.get('name', ''), url=e.get('url', ''), record=e.get('record', ''), _doc=os.path.basename(f)[:-5])


def gather(sport, date, raw, hub):
    out = list(src_an(sport, date, hub))
    for f in sorted(glob.glob(f'{raw}/*.txt')):
        b = os.path.basename(f)[:-4].lower()
        if b == 'cbs': out += list(src_cbs(f))
        elif b.startswith('lines'):
            for src in ('COVERS', 'ESPN', 'VSIN', 'CBS', 'PICKSWISE', 'ROTOWIRE', 'DIMERS', 'FOX', 'SI'): out += list(src_lines(f, src))
        elif b in ('vsin', 'rotowire', 'espn', 'pickswise', 'dimers', 'fox', 'oddsshark', 'athletic') or b.startswith(('vsin_', 'rotowire_', 'espn_', 'pickswise_', 'article_')):
            name = {'vsin': 'VSiN', 'rotowire': 'RotoWire', 'espn': 'ESPN', 'pickswise': 'Pickswise', 'dimers': 'Dimers', 'fox': 'FOX Sports',
                    'oddsshark': 'OddsShark', 'athletic': 'The Athletic'}.get(b.split('_')[0], b.split('_')[0])
            out += list(src_article(f, name))
    return out


def build(sport, date, raw, hub, outdir):
    G = load_games(sport, date, hub); ix = team_index(sport, G)
    os.makedirs(f'{outdir}/experts', exist_ok=True); os.makedirs(f'{outdir}/picks', exist_ok=True)
    LN = load_lines(sport, date, G, ix)
    rows = gather(sport, date, raw, hub); docs = {}; skipped = []
    for r in rows:
        gh = None
        if r.get('game_text'):
            parts = re.split(r'\s+(?:@|at|vs\.?|v)\s+', r['game_text'], flags=re.I)
            if len(parts) == 2:
                a, h = find_team(ix, parts[0]), find_team(ix, parts[1])
                if a and h and a[0] == h[0]: gh = a[0]
                else: gh = match_game(G, parts[0], parts[1])
        p = parse_pick(sport, ix, r.get('market_hint'), r.get('pick', ''), gh, G, LN)
        if not p: skipped.append(f"{r['source']}: {r.get('game_text','')} {r.get('pick','')}"); continue
        nm = re.sub(r'[^A-Za-z0-9]', '', r['name'] or r['source'])
        did = f"{p['game_id']}_{re.sub(r'[^A-Za-z0-9]', '', r['source'])}_{nm}_{p['market']}"
        g = G[p['game_id']]
        team = p['team'] if p['side'] in ('away', 'home') else None
        doc = dict(date=date, sport=sport, game_id=p['game_id'], game=p['game_id'].split('_', 1)[1].replace('-', ' @ '),
                   platform=r['source'], source=r['source'], name=r['name'], market=p['market'], side=p['side'], team=team,
                   line=p['line'], price=p['price'], pick=r['pick'], url=r.get('url') or '', record=r.get('record') or '',
                   result='pending', pulled_at=os.environ.get('READ_AT', date))
        if r.get('_doc'): doc['an_doc'] = r['_doc']
        docs[did] = doc   # one vote per expert per market per game (a later read replaces an earlier one)
    for did, d in docs.items(): json.dump(d, open(f'{outdir}/experts/{did}.json', 'w'))
    # consensus
    C = collections.defaultdict(lambda: collections.defaultdict(list))
    for d in docs.values(): C[d['game_id']][(d['market'], d['side'])].append(d)
    cons = {}
    for gid, sides in C.items():
        cg = {}
        for mk in ('Spread', 'Moneyline', 'Total'):
            pair = ('away', 'home') if mk != 'Total' else ('over', 'under')
            a, b = sides.get((mk, pair[0]), []), sides.get((mk, pair[1]), [])
            if not a and not b: continue
            fav = pair[0] if len(a) >= len(b) else pair[1]; F, A = (a, b) if fav == pair[0] else (b, a)
            cg[mk] = dict(side=fav, n_for=len(F), n_against=len(A), net=len(F) - len(A),
                          sources=sorted({x['source'] for x in F}), against_sources=sorted({x['source'] for x in A}),
                          names=[f"{x['name']} ({x['source']})" for x in F], against_names=[f"{x['name']} ({x['source']})" for x in A])
        # side markets: spread and moneyline votes for the same team count together for the side consensus
        sv = {s: len(sides.get(('Spread', s), [])) + len(sides.get(('Moneyline', s), [])) for s in ('away', 'home')}
        if sum(sv.values()):
            fav = 'away' if sv['away'] >= sv['home'] else 'home'; oth = 'home' if fav == 'away' else 'away'
            F = sides.get(('Spread', fav), []) + sides.get(('Moneyline', fav), [])
            cg['Side'] = dict(side=fav, n_for=sv[fav], n_against=sv[oth], net=sv[fav] - sv[oth], sources=sorted({x['source'] for x in F}))
        cons[gid] = cg
    json.dump(cons, open(f'{outdir}/consensus.json', 'w'), indent=1)
    # rule picks and patches
    meta = json.load(open(f'{hub}/meta/{sport}.json')) if os.path.exists(f'{hub}/meta/{sport}.json') else {}
    rule = next((r for r in meta.get('rules', []) if r.get('key') == 'EXPERT_CONSENSUS'), None)
    tiers = (rule or {}).get('tiers') or {}
    lines = load_lines(sport, date, G, ix)
    gpatch, ppatch, npick = {}, {}, 0
    for gid, cg in cons.items():
        g = G[gid]
        gpatch[gid] = dict(experts=[{k: v for k, v in d.items() if k in ('platform', 'name', 'market', 'pick', 'line', 'price', 'url', 'record', 'side')}
                                    for d in docs.values() if d['game_id'] == gid], experts_consensus=cg)
        for mk in ('Spread', 'Total'):
            c = cg.get(mk) if mk == 'Total' else cg.get('Side')
            if not c or c['net'] < 2 or len(c['sources']) < 2: continue
            tier = 'Strong' if c['net'] >= 5 else ('Solid' if c['net'] >= 3 else 'Lean')
            ln = lines.get(gid, {})
            if mk == 'Spread':
                code = (g.get(c['side']) or {}).get('code') if isinstance(g.get(c['side']), dict) else g.get(c['side'])
                sp = ln.get('spread_' + c['side']); pr = ln.get('spread_price_' + c['side'])
                if sp is None: continue
                pick = f"{code} {sp:+g}" if sp else f"{code} PK"
            else:
                tot = ln.get('total'); pr = ln.get('total_price_' + c['side'])
                if tot is None: continue
                pick = f"{c['side'].title()} {tot:g}"
            on = bool((tiers.get(tier) or {}).get('on'))
            pid = f"{gid}_{'side' if mk == 'Spread' else 'total'}_EXPERT_CONSENSUS"
            doc = dict(date=date, game_id=gid, away=gid.split('_')[1].split('-')[0], home=gid.split('_')[1].split('-')[1],
                       game=gid.split('_', 1)[1].replace('-', ' @ '), market=mk, pick=pick, line=sp if mk == 'Spread' else tot,
                       price=pr if pr is not None else -110, rule='EXPERT_CONSENSUS', rule_key='EXPERT_CONSENSUS', rule_label='FG Expert Consensus',
                       tier=tier, tier_basis='expert net agreement: Strong 5+, Solid 3 to 4, Lean 2 (two or more sources)',
                       shadow=not on, result='pending', side=c['side'].title() if mk == 'Total' else code,
                       experts_consensus=c, logged_at=os.environ.get('READ_AT', ''),
                       experts=[x for x in gpatch[gid]['experts'] if (x['market'] == 'Total') == (mk == 'Total')],
                       summary={'for': f"{c['n_for']} named experts from {len(c['sources'])} sources ({', '.join(c['sources'])}) back this side; {c.get('n_against', 0)} take the other side.",
                                'against': 'Expert consensus is a crowd signal; the rule has no graded record yet.' if not on else ''},
                       reasons=[{'label': 'Expert consensus', 'detail': f"{c['n_for']} for, {c.get('n_against', 0)} against: " + '; '.join(c.get('names', [])[:8]), 'market': mk, 'points': c['net'], 'source': ', '.join(c['sources'])}],
                       against=[{'label': 'Experts on the other side', 'detail': '; '.join(c.get('against_names', [])[:8]), 'market': mk, 'points': None, 'source': ', '.join(c.get('against_sources', []))}] if c.get('n_against') else [])
            if not on:
                doc['conflict'] = f'FG Expert Consensus {tier} tier is off'
                doc['note'] = f'Would-be pick: new rule (Dec 1); its {tier} tier needs {MIN[sport]} graded picks with green units to turn on (A58).'
            json.dump(doc, open(f'{outdir}/picks/{pid}.json', 'w')); npick += 1
    # Experts line on today's other picks (Why when experts agree, Against when they disagree)
    for f in glob.glob(f'{hub}/sports/{sport}/picks/{date}_*.json'):
        p = json.load(open(f)); gid = p.get('game_id') or '_'.join(os.path.basename(f).split('_')[:2])
        cg = cons.get(gid); mk = p.get('market')
        if not cg or mk not in ('Spread', 'Moneyline', 'Total') or p.get('rule') == 'EXPERT_CONSENSUS': continue
        c = cg.get('Total') if mk == 'Total' else cg.get('Side')
        if not c: continue
        ps = side_of(p, gid)
        if ps is None: continue
        agree = c['side'] == ps
        n_for = c['n_for'] if agree else c.get('n_against', 0); n_ag = c.get('n_against', 0) if agree else c['n_for']
        item = {'label': 'Experts', 'detail': f"{n_for} named experts on this pick, {n_ag} on the other side ({', '.join(c['sources'])}).", 'market': mk, 'points': None, 'source': 'Expert consensus'}
        ppatch[os.path.basename(f)[:-5]] = {'reasons_add' if n_for > n_ag else 'against_add': item,
                                             'experts': [x for x in gpatch[gid]['experts'] if x['market'] == mk or (mk != 'Total' and x['market'] in ('Spread', 'Moneyline'))]}
    json.dump(gpatch, open(f'{outdir}/game_patch.json', 'w')); json.dump(ppatch, open(f'{outdir}/pick_patch.json', 'w'))
    print(f'{sport} {date}: {len(rows)} raw, {len(docs)} expert picks on {len(cons)} games, {npick} consensus picks, '
          f'{len(ppatch)} picks get an Experts line, {len(skipped)} not matched')
    by = collections.Counter(d['source'] for d in docs.values()); print(' by source:', dict(by))
    if skipped: print(' not matched (first 12):', skipped[:12])


def side_of(p, gid):
    if p.get('market') == 'Total':
        t = str(p.get('pick', '')).lower()
        return 'over' if t.startswith('o') else ('under' if t.startswith('u') else None)
    a, h = gid.split('_', 1)[1].split('-', 1)
    t = str(p.get('pick', '')).split(' ')[0].upper()
    if t == a.upper(): return 'away'
    if t == h.upper(): return 'home'
    s = str(p.get('side', '')).lower()
    return {'a': 'away', 'away': 'away', 'h': 'home', 'home': 'home'}.get(s)


def load_lines(sport, date, G=None, ix=None):
    """Latest now file for the date (ESPN DraftKings during the credit pause, else the Odds API median): per game id the
    spread and price for each side and the total with Over and Under prices. Rows carry full team names; match them to the
    game docs by name."""
    root = os.environ.get('REPO', '/home/claude/cfb-card')
    fs = sorted(f for f in glob.glob(f'{root}/odds/data/{sport}/{date}/now_*.csv.gz') if '_periods_' not in f) or sorted(glob.glob(f'{root}/odds/data/{sport}/{date}/open_*.csv.gz'))  # Dec 4: skip now_periods files (full game lines only)
    out = {}
    if not fs or not G: return out
    import csv
    byname = {}
    for gid, g in G.items():
        a, h = (g.get('away') or {}), (g.get('home') or {})
        byname[(norm(a.get('name') if isinstance(a, dict) else a), norm(h.get('name') if isinstance(h, dict) else h))] = gid
    hname = {gid: norm((g.get('home') or {}).get('name') if isinstance(g.get('home'), dict) else g.get('home')) for gid, g in G.items()}
    # Dec 14 fix (NBA run): the now file has one row per book; the old loop kept the LAST book's row (for example TOR @ CHA
    # read CHA PK from one book while the median of books was CHA +1.5). Use the line most books post, with the median price there.
    from collections import Counter, defaultdict
    from statistics import median
    acc = defaultdict(list)
    for r in csv.DictReader(gzip.open(fs[-1], 'rt')):
        key = (norm(r.get('away')), norm(r.get('home'))); gid = byname.get(key)
        if not gid and ix:
            fa, fh = find_team(ix, r.get('away', '')), find_team(ix, r.get('home', ''))
            if fa and fh and fa[0] == fh[0]: gid = fa[0]
        if not gid: continue
        try:
            mk = r.get('market'); oc = norm(r.get('outcome'))
            if mk == 'spreads':
                hn = hname.get(gid) or norm(r.get('home'))   # B281 (Dec 12): side from the game doc's home team, not the feed's (Army-Navy listed both ways)
                side = 'home' if (oc == hn or (oc and hn and (oc.startswith(hn) or hn.startswith(oc)))) else 'away'
                acc[(gid, 'spread', side)].append((float(r['point']), int(float(r['price']))))
            elif mk == 'totals':
                side = 'over' if oc.startswith('over') else 'under'
                acc[(gid, 'total', side)].append((float(r['point']), int(float(r['price']))))
        except (KeyError, ValueError, TypeError): pass
    def dec(p): return 1 + (p / 100 if p > 0 else 100 / -p)
    def amer(d): return int(round((d - 1) * 100)) if d >= 2 else int(round(-100 / (d - 1)))
    for (gid, mk, side), rows in acc.items():
        pt = Counter(p for p, _ in rows).most_common(1)[0][0]
        pr = amer(median(dec(q) for p, q in rows if p == pt))
        o = out.setdefault(gid, {})
        if mk == 'spread': o['spread_' + side] = pt; o['spread_price_' + side] = pr
        else: o['total'] = pt; o['total_price_' + side] = pr
    return out


if __name__ == '__main__':
    if len(sys.argv) >= 7 and sys.argv[1] == 'build': build(*sys.argv[2:7])
    else: print(__doc__)
