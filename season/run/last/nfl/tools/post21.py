"""Nov 21 NFL preview post step: restore hub QB blocks (with Nov 21 QB news), fix expert pulled_at and units, dedupe conflict text,
write change entries vs the as_of 2026-11-20 preview docs (hub ledger, r2 final state)."""
import json, glob, os, re
W = '/home/claude/season/nfl/nov21'; OUT = W + '/hub_out'; HP = '/tmp/hub_nfl/sports/nfl/preview'; HG = '/tmp/hub_nfl/sports/nfl/games'
AS, PREV = '2026-11-21', '2026-11-20'
SRC = 'Action Network splits and sharp report (Nov 21 9:05 AM), The Odds API now read (Nov 21 8:52 AM), DraftKings via ESPN, Action Network experts (Nov 20 12:10 PM)'
T = ['Lean', 'Solid', 'Strong']
UNITS = json.load(open(W + '/tools/expert_units.json'))
def ld(p): x = json.load(open(p)); return x.get('data', x)
def dd(s):
    if isinstance(s, str):
        for a in ('so this is a would-be pick only', 'so this would be a would-be pick only'):
            while f', {a}, {a}' in s: s = s.replace(f', {a}, {a}', f', {a}')
        return s
    if isinstance(s, dict): return {k: dd(v) for k, v in s.items()}
    if isinstance(s, list): return [dd(v) for v in s]
    return s
def fixexp(lst):
    for e in lst or []:
        e['pulled_at'] = '2026-11-20 ~12:10 PM Phoenix'
        u = UNITS.get(f"{e['name']}|{e['pick']}")
        if u: e['units'] = u
    return lst
old = {os.path.basename(f)[:-5]: ld(f) for f in glob.glob(HP + f'/{PREV}_*.json')}
new = {os.path.basename(f)[:-5]: ld(f) for f in glob.glob(OUT + f'/preview/{AS}_*.json')}
for d in new.values(): fixexp(d.get('experts'))
def head(p): return re.sub(r'\s[+-]?\d.*$|\sPK$', '', p['pick']).replace(' ML', '')
def mk(m): return 'Total' if m == 'Total' else 'Side'
def tside(d, team_side):  # signals in a doc toward a side
    return d
def sigs(docs, m):
    """scored signals in the game for this market group: {(toward, label, market, pts)}"""
    s = set()
    for d in docs:
        if mk(d['market']) != m: continue
        me = head(d)
        if m == 'Total': other = 'Under' if me == 'Over' else 'Over'
        else:
            a, h = d['away'], d['home']; other = h if me == a else a
        for r in d.get('reasons') or []:
            if r.get('points'): s.add((me, r['label'], r.get('detail', ''), r['points']))
        for r in d.get('against') or []:
            if r.get('points'): s.add((other, r['label'], r.get('detail', ''), r['points']))
    return s
def short(x): return f"{x[1].lower()} for {x[0]} ({x[2]}, {x[3]} pt{'s' if x[3] != 1 else ''})"
QBNEWS = {'ARI': 'Arizona QB: Carson Beck (back) did not practice Friday and is Questionable; The Arizona Republic (Nov 20) reports Josh Johnson is expected to start (one source, not yet confirmed). Arizona plays a backup either way, already priced at 3 points',
          'TB': 'Tampa Bay QB: Baker Mayfield (foot) Questionable but trending to start after a good Friday practice (Buccaneers official site, Nov 20)'}
def reason(gid, g_old, g_new, o, n, m, odocs, ndocs):
    bits = []
    lo = next((x for x in g_new.get('line_history', []) if x['as_of'] == PREV), None); ln = next((x for x in g_new.get('line_history', []) if x['as_of'] == AS), None)
    if lo and ln:
        if m == 'Side' and lo['spread'] != ln['spread']: bits.append(f"spread moved {lo['spread']} to {ln['spread']}")
        if m == 'Side' and (o or n or {}).get('market') == 'Moneyline' and (lo['ml_away'], lo['ml_home']) != (ln['ml_away'], ln['ml_home']): bits.append(f"moneyline {lo['ml_away']}/{lo['ml_home']} to {ln['ml_away']}/{ln['ml_home']}")
        if m == 'Total' and lo['total'] != ln['total']: bits.append(f"total moved {lo['total']} to {ln['total']}")
    so, sn = sigs(odocs, m), sigs(ndocs, m)
    ol = {(x[0], x[1]) for x in so}; nl = {(x[0], x[1]) for x in sn}
    add = [x for x in sorted(sn) if (x[0], x[1]) not in ol]; gone = [x for x in sorted(so) if (x[0], x[1]) not in nl]
    exp = [x for x in add if 'xpert' in x[1]]
    if add: bits.append('new signals: ' + '; '.join(short(x) for x in add[:5]))
    if gone: bits.append('signals gone: ' + '; '.join(short(x) for x in gone[:5]))
    if exp: bits.append('Action Network named expert picks (read Nov 20 12:10 PM) are now in the inputs')
    if n: bits.append(f"{n.get('tier_basis', '')}, so {n['tier']} tier")
    for t in (gid.split('_')[1].split('-')):
        if t in QBNEWS: bits.append(QBNEWS[t])
    return '; '.join(b for b in bits if b) or 'line move only, no news found'
games = {}
for gf in glob.glob(OUT + '/games/*.json'):
    gid = os.path.basename(gf)[:-5]; doc = json.load(open(gf)); oldg = ld(os.path.join(HG, gid + '.json'))
    q = oldg.get('qbs') or doc.get('qbs')
    for side in ('away', 'home'):
        x = q.get(side) or {}
        if x.get('note'): x['note'] = x['note'].replace('Friday game designations not out yet.', 'Friday report: no game designation (ESPN injury feed, Nov 21 pull).')
        if x.get('source'): x['source'] = 'official Week 11 injury report (Thursday and Friday) and team news'
    a, h = gid.split('_')[1].split('-')
    if a == 'ARI':
        q['away'].update(status='Questionable', note='Carson Beck (back) did not practice Friday and is Questionable. The Arizona Republic (Theo Mackie, Nov 20) reports Josh Johnson is expected to start; one source so far, so Beck stays listed until a second source confirms. Minshew is on IR (elbow, UCL surgery), so Arizona starts a backup either way, already priced at 3 points in our numbers. Arizona passing and receiving props held until the starter is named.',
                         source='ESPN injury feed (Arizona Republic, Nov 20); official Friday report')
    if a == 'TB':
        q['away'].update(status='Questionable', note='Baker Mayfield (foot, thumb) is Questionable but trending to start after a good Friday practice; Todd Bowles is optimistic (Buccaneers official site and ESPN feed, Nov 20). Jalon Daniels starts if he cannot go.',
                         source='official Friday report; Buccaneers official site (Nov 20)')
    if a == 'CIN':
        q['away'].update(note='Joe Burrow (illness) said Friday he expects to be at full strength for Monday night (ESPN feed, Nov 20); full practice on the Thursday report.')
    if h == 'SF':
        q['home']['note'] = q['home']['note'] + ' Backup Mac Jones (illness) is Questionable.'
    doc['qbs'] = q
    doc['experts'] = fixexp(doc.get('experts'))
    doc['changes'] = [c for c in (doc.get('changes') or []) if c.get('as_of') != AS]
    games[gid] = (gf, doc, oldg)
summary = []
for gid in sorted(games):
    gf, doc, oldg = games[gid]
    o_ = {k: d for k, d in old.items() if d['game_id'] == gid and d['market'] != 'Prop'}
    n_ = {k: d for k, d in new.items() if d['game_id'] == gid and d['market'] != 'Prop'}
    for m in ('Side', 'Total'):
        oc = next((d for d in o_.values() if mk(d['market']) == m and not d.get('shadow')), None)
        nc = next((d for d in n_.values() if mk(d['market']) == m and not d.get('shadow')), None)
        if not oc and not nc: continue
        if oc and nc and (head(oc), oc['market']) == (head(nc), nc['market']) and abs(T.index(oc['tier']) - T.index(nc['tier'])) < 2: continue
        fr = f"{oc['pick']} ({oc['tier']}, active preview, {oc['rule_label']})" if oc else 'No active preview pick'
        to = f"{nc['pick']} ({nc['tier']}, active preview, {nc['rule_label']})" if nc else 'No active preview pick'
        r = reason(gid, oldg, doc, oc, nc, m, list(o_.values()), list(n_.values()))
        if oc and not nc:
            k2 = next((d for d in n_.values() if d['rule'] == oc['rule'] and mk(d['market']) == m), None)
            if k2: r = f"{oc['rule_label']} fit is now {k2['pick']} in the {k2['tier']} tier, which is off on its status record, so it is a would-be pick; " + r
            else: r = f"{oc['rule_label']} no longer fits; " + r
        ch = {'as_of': AS, 'market': m, 'from': fr, 'to': to, 'line_from': (oc or nc)['line'], 'line_to': nc['line'] if nc else None, 'reason': r, 'source': SRC}
        doc['changes'].append(ch); summary.append((gid, 'active', ch))
        for d in n_.values():
            if mk(d['market']) == m and (d is nc or (oc and d['rule'] == oc['rule'])):
                d['change'] = {'from_as_of': PREV, 'from': fr, 'reason': r, 'source': SRC}
    for rule in sorted({d['rule'] for d in list(o_.values()) + list(n_.values())}):
        for m in ('Side', 'Total'):
            for mkt in ('Spread', 'Moneyline', 'Total'):
                if mk(mkt) != m: continue
                o = next((d for d in o_.values() if d['rule'] == rule and d['market'] == mkt), None)
                n = next((d for d in n_.values() if d['rule'] == rule and d['market'] == mkt), None)
                if not o and not n: continue
                if o and n and head(o) == head(n) and abs(T.index(o['tier']) - T.index(n['tier'])) < 2: continue
                if n and n.get('change'): continue
                fr = f"{o['pick']} ({o['tier']}, {'would-be' if o.get('shadow') else 'active preview'})" if o else 'No fit'
                to = f"{n['pick']} ({n['tier']}, {'would-be' if n.get('shadow') else 'active preview'})" if n else 'No fit'
                r = reason(gid, oldg, doc, o, n, m, list(o_.values()), list(n_.values()))
                ch = {'as_of': AS, 'market': m, 'rule': rule, 'from': fr, 'to': to, 'line_from': (o or n)['line'], 'line_to': n['line'] if n else None, 'reason': r, 'source': SRC}
                doc['changes'].append(ch); summary.append((gid, 'would-be', ch))
                if n: n['change'] = {'from_as_of': PREV, 'from': fr, 'reason': r, 'source': SRC}
for k, d in new.items():
    json.dump(dd(d), open(f"{OUT}/preview/{k}.json", 'w'), default=str, ensure_ascii=False)
for gid, (gf, doc, _) in games.items():
    json.dump(dd(doc), open(gf, 'w'), default=str, ensure_ascii=False)
json.dump([dict(game=g, kind=k, **c) for g, k, c in summary], open(W + '/tools/changes.json', 'w'), indent=1, ensure_ascii=False)
for g, k, c in summary: print(k, g, c['market'], c.get('rule', ''), '|', c['from'], '->', c['to'], '|', c['reason'][:250])
print(len(summary), 'changes')
