"""Nov 28 2026 FBS (rivalry Saturday): game day picks for every Saturday game not started. Built from build27.py; changes vs the Nov 27 previews come from merge_prev.
Nov 26 to 28. Built from model.py fbs (slate_fbs.json) with ESPN DraftKings lines (credit pause) and Action Network
splits and sharp report read in Chrome ~11:25 AM Phoenix. Combines nov21/r/build21.py (pick and preview docs) and
w24/build24.py (full game docs)."""
import json, re, unicodedata, gzip, glob, os, copy
from pathlib import Path
import pandas as pd
W = Path('/home/claude/season/fbs/dec12'); OUT = W / 'out'
for c in ('preview', 'games', 'picks'): (OUT / c).mkdir(parents=True, exist_ok=True)
AS_OF = '2026-12-12'; NOW = '2026-12-12 7:50 AM Phoenix'
LS = 'Odds API median of books (12 books), now read 7:41 AM Phoenix Dec 12 (now_1441)'
READ_AT = 'Dec 12 game day: Odds API median of 12 books, now read 7:41 AM Phoenix Dec 12 (first half lines and team totals from now_periods_1441). Opener: Odds API open_1413 Dec 5 (Army -1, total 38) and Action Network book 30 open (Navy -0.5, 39.5). Action Network splits and sharp report ~7:45 AM Phoenix Dec 12 (Claude in Chrome)'
S = json.load(open(W / 'slate_fbs.json'))
M = json.load(open('/tmp/hub/meta/fbs.json')); M = M.get('data', M); MR = {r['key']: r for r in M['rules']}
OPN = json.load(open(W / 'r/opens_used.json'))
ESPN = Path('/home/claude/cfb-card/season/data/espn/fbs')
TS = json.load(gzip.open(ESPN / '2026-12-12/team_stats.json.gz'))['teams']
TM = pd.read_csv(W / 'repo/teams.csv').drop_duplicates('school')
TID = TM.set_index('school').id.to_dict(); MASC = TM.set_index('school').mascot.to_dict()
G = pd.read_csv(W / 'repo/games.csv'); G = G[(G.season == 2026) & (G.completed == True)]
EXF = W / 'an/experts_dec12.txt'
LSO_OLD = {'North Texas@UTSA': 'Odds API median of books (7:13 AM Dec 4 read; the 11:31 AM read had no lines for this game yet)',
       'UCLA@Indiana': 'Odds API median of books (7:13 AM Dec 4 read; the 11:31 AM read had no lines for this game yet)'}
import sys as _s; _s.path.insert(0, '/home/claude/cfb-card/odds'); import read as _R
LSO = {}
_PB = _R.build('fbs', '2026-12-12'); TFN = pd.read_csv(W / 'repo/teams.csv').drop_duplicates('school')
_MS = {f"{r.school} {r.mascot}": r.school for r in TFN.itertuples() if isinstance(r.mascot, str)}
_MS.update({'Miami Hurricanes': 'Miami'})
PER = {}
for _k, _g in _PB.items():
    _a, _h = _MS.get(_g['away']), _MS.get(_g['home'])
    if _a and _h and _g.get('periods_now'): PER[f'{_a}@{_h}'] = _g['periods_now']
def _swap(P):
    out = {}
    x = P.get('h1')
    if x:
        y = dict(x)
        if x.get('spread_home') is not None: y['spread_home'] = -x['spread_home']
        y['spread_home_price'], y['spread_away_price'] = x.get('spread_away_price'), x.get('spread_home_price')
        y['ml_home'], y['ml_away'] = x.get('ml_away'), x.get('ml_home')
        out['h1'] = y
    tt = P.get('team_totals') or {}
    out['team_totals'] = {('away' if k == 'home' else 'home'): v for k, v in tt.items()}
    return out
if 'Army@Navy' in PER: PER['Navy@Army'] = _swap(PER.pop('Army@Navy'))   # Dec 11: Odds API lists Army away, Navy home; ESPN and the card have Navy @ Army (Army home)
def periods_doc(a, h):
    P = PER.get(f'{a}@{h}') or {}; out = {}
    x = P.get('h1')
    if x:
        d = {}
        if x.get('spread_home') is not None: d['spread'] = dict(away=f"{fl(-x['spread_home'])} {fp(x.get('spread_away_price'))}", home=f"{fl(x['spread_home'])} {fp(x.get('spread_home_price'))}")
        if x.get('total') is not None: d['total'] = dict(over=f"{x['total']:g} {fp(x.get('over_price'))}", under=f"{x['total']:g} {fp(x.get('under_price'))}")
        if x.get('ml_home') is not None: d['moneyline'] = dict(away=fp(x.get('ml_away')), home=fp(x.get('ml_home')))
        if d: out['1H'] = d
    tt = P.get('team_totals') or {}
    tto = {s_: f"{v['line']:g} o{fp(v.get('over_price'))} u{fp(v.get('under_price'))}" for s_, v in tt.items() if v.get('line') is not None}
    return out, tto
HUB = Path('/tmp/hub/sports/fbs')
TODAY = '2026-12-12'

def slug(s): return re.sub(r'[^A-Za-z0-9]', '', unicodedata.normalize('NFKD', s))
def fl(v): return 'PK' if v == 0 else f"{v:+g}"
def fp(p): return None if p is None else (f"+{int(p)}" if p > 0 else str(int(p)))
def gid(g): return f"{g['date']}_{slug(g['away'])}-{slug(g['home'])}"

# ---------- QB usage and team colors from the repo ESPN box scores ----------
QBG = {}; COL = {}
for f in sorted(glob.glob(str(ESPN / '*/boxscores.json.gz'))):
    day = f.split('/')[-2]
    for k, b in json.load(gzip.open(f)).items():
        if b.get('status') != 'STATUS_FINAL': continue
        for t in b.get('teams', []):
            tt = t['team']; COL[str(tt['id'])] = '#' + tt['color'] if tt.get('color') else None
        for pt in b.get('players') or []:
            tid = str(pt['team']['id'])
            for st in pt['statistics']:
                if st['name'] != 'passing': continue
                rows = []
                for a in st['athletes']:
                    try: att = int(a['stats'][0].split('/')[1]); yds = int(a['stats'][1])
                    except Exception: continue
                    rows.append((a['athlete']['displayName'], att, yds))
                QBG.setdefault(tid, {})[k] = (day, rows)
def qb_info(team):
    tid = str(TID.get(team)); gm = sorted(QBG.get(tid, {}).values(), key=lambda x: x[0])
    if not gm: return dict(name=None, depth=None, status='Unknown', note='No ESPN box scores in the repo for this team.', source='ESPN box scores (repo)')
    tot = {}; gp = {}
    for d, rows in gm:
        for n, a, y in rows: tot[n] = tot.get(n, 0) + a; gp[n] = gp.get(n, 0) + (1 if a > 0 else 0)
    allatt = sum(tot.values()) or 1
    qb1 = max(tot, key=tot.get)
    last_day, last = gm[-1]; lead = max(last, key=lambda r: r[1])[0] if last else qb1
    share = tot[qb1] / allatt
    q1last = sum(r[1] for r in last if r[0] == qb1)
    if lead == qb1 or q1last >= 8:
        note = f"Season starter: {tot[qb1]} of {allatt} {team} pass attempts ({round(100 * share)}%), "+(f"led the passing in the last game ({last_day})." if lead == qb1 else f"threw {q1last} passes in the last game ({last_day}), where {lead} led the passing.")
        return dict(name=qb1, depth='QB1', status='Expected', note=note + ' No official availability report read for this preview.', source='ESPN box scores (repo)')
    lt = [r for r in last if r[0] == lead][0]
    run = 0
    for d_, rows_ in reversed(gm):
        if rows_ and max(rows_, key=lambda r: r[1])[0] == lead: run += 1
        else: break
    if run >= 3:
        note = (f"Current starter: {lead} has led {team}'s passing in each of the last {run} games (last {last_day}, {lt[1]} attempts). "
                f"Season attempts leader {qb1} ({tot[qb1]} of {allatt}) has not led a game since. No official availability report read for this preview.")
        return dict(name=lead, depth='QB1', status='Expected', note=note, source='ESPN box scores (repo)', season_qb1=qb1)
    starts = sum(1 for d, rows in gm if rows and max(rows, key=lambda r: r[1])[0] == lead)
    note = (f"{lead} led {team}'s passing in the last game ({last_day}, {lt[1]} attempts); season leader {qb1} has {tot[qb1]} of {allatt} attempts. "
            f"{lead} has led the passing in {starts} game(s) this season. Reason for the change not confirmed in this preview run.")
    return dict(name=lead, depth='QB2', status='Expected', note=note, source='ESPN box scores (repo)', season_qb1=qb1)

def stats(t):
    x = TS.get(str(TID.get(t))); return x.get('stats') if x else []
def stat(t, lab):
    for s in stats(t) or []:
        if s['label'] == lab and s.get('rank') is not None: return s
def team_sentence(g, t, k):
    o = stat(t, 'Points'); d = stat(t, 'Points allowed')
    s = f"{t} ({g.get('rec_' + k)}, {g.get('crec_' + k)} in conference)"
    if o and d: s += f" scores {o['value']:.1f} per game ({o['rank']} of {o['of']}) and allows {d['value']:.1f} ({d['rank']} of {d['of']})"
    f5 = (g.get('last5_' + k) or '').split()
    if f5: s += f", {f5.count('W')}-{f5.count('L')} in its last {len(f5)}"
    return s + '.'
def matchup1(off, de):
    r = stat(off, 'Rushing yards'); rd = stat(de, 'Rushing yards allowed'); p = stat(off, 'Passing yards'); pd_ = stat(de, 'Passing yards allowed')
    if r and rd and p and pd_:
        return f"{off} runs for {r['value']:.0f} a game ({r['rank']} of {r['of']}) against a {de} run defense allowing {rd['value']:.0f} ({rd['rank']}), and passes for {p['value']:.0f} ({p['rank']}) against a pass defense allowing {pd_['value']:.0f} ({pd_['rank']})."
    return ''
AN_KEYS = {'sharp_action', 'big_money', 'pro_systems', 'money_vs_tickets', 'fade_public', 'rlm', 'spread_experts', 'spread_model', 'top_experts', 'model_proj', 'ml_pro', 'ml_experts', 'ml_model', 'moved_down'}
def item(x, market):
    pts = x['pts'] if x['pts'] else None
    if x['key'] == 'projection': pts = None
    src = 'Action Network' if x['key'] in AN_KEYS else 'CollegeFootballData'
    mk = market if x['key'] in AN_KEYS else 'Game context'
    if x['key'] == 'rlm': src = 'Action Network open and Odds API median of books'
    return dict(label=x['label'], detail=x['detail'], points=pts, market=mk, source=src)
def plain(x, who):
    k, d = x['key'], x['detail']
    if k == 'sharp_action': return f"sharp action is on {who} ({d.replace('Action Network ', '')})"
    if k == 'big_money': return f"big money is on {who} ({d.replace('Action Network ', '')})"
    if k == 'pro_systems': return f"PRO systems point to {who}"
    if k == 'money_vs_tickets': return f"{who} draws {d}"
    if k == 'fade_public': return f"the public is against {who} ({d})"
    if k == 'rlm': return f"the {d}"
    if k == 'last_season': return f"the market leans on last season ({d.replace('; market leans on last year', '')})"
    if k == 'short_week': return f"{who} is better rested ({d})"
    if k in ('top_experts', 'spread_experts', 'ml_experts'): return f"top experts are on {who}"
    return f"{x['label'].lower()} ({d})"
def lead(why, ag):
    f = sum(i['points'] for i in why if isinstance(i.get('points'), (int, float))); a = sum(i['points'] for i in ag if isinstance(i.get('points'), (int, float)))
    L = f - a
    return ('Strong' if L >= 4 else ('Solid' if L >= 2 else 'Lean')), f"signal lead {L:g} (for {f:g}, against {a:g}); Strong 4+, Solid 2 to 3, Lean 0 to 1 or behind"
def rec(r): return 'no status record yet' if not r else f"{r.get('w', 0)}-{r.get('l', 0)}" + (f"-{r['p']}" if r.get('p') else '') + f" {r.get('u', 0):+.2f}u"
def tier_state(rule, t):
    T = ((MR.get(rule) or {}).get('tiers') or {}).get(t) or {}
    r = T.get('real'); n = (r or {}).get('w', 0) + (r or {}).get('l', 0) + (r or {}).get('p', 0)
    return bool(T.get('on')), r, n, T.get('real_month')
def conflict_text(label, rule, t):
    on, r, n, _ = tier_state(rule, t)
    if on: return None
    if n < 10: return f"{label} {t} tier is off: status record {rec(r)}, {n} of 10 graded status picks needed to turn on (A58). Logged as a would-be pick."
    return f"{label} {t} tier is off: status record {rec(r)} is red. Logged as a would-be pick."
def rule_record(rule, t):
    R = MR.get(rule) or {}; on, r, n, rm = tier_state(rule, t)
    out = dict(rule=R.get('label'), status='on' if on else 'off', tier=f"{t}: status record {rec(r)}" + (f", last 3 weeks {rec(rm)}" if rm else ''))
    if R.get('every_game'): out['every_game'] = R['every_game']
    if R.get('last_3_weeks'): out['last_3_weeks'] = R['last_3_weeks']
    return out

SRC_CH = 'Action Network public betting and sharp report (~7:45 AM Dec 12, Claude in Chrome); Odds API median of books (now_1441, 7:41 AM Phoenix Dec 12)'
ORD = {'Strong': 3, 'Solid': 2, 'Lean': 1}
def _load(f):
    try: x = json.load(open(f)); return x.get('data', x) if isinstance(x, dict) and 'data' in x and 'sport' not in x else x
    except Exception: return None
def _sigs(lst): return {f"{x['label']}": x.get('detail') for x in (lst or []) if isinstance(x.get('points'), (int, float)) and x['points']}
def _cur_sigs(g, mk, who):
    if mk == 'Total': L = g['sig_tot'].get(who, [])
    else: L = g['sig_side'].get(who, [])
    return {x['label']: x.get('detail') for x in L if x.get('pts')}
def _team_of(pick, mk, a, h):
    if mk == 'Total': return pick.split()[0]
    return a if pick.startswith(a + ' ') or pick == a + ' ML' else h
def merge_prev(G_ID, gd, docs, g, GDAY):
    a, h = g['away'], g['home']
    old = _load(HUB / 'games' / f'{G_ID}.json') or {}
    for k in ('lineups', 'lineups_note', 'units', 'news', 'move_why'):
        if old.get(k) is not None and k not in gd: gd[k] = old[k]
    if not gd.get('props') and old.get('props'): gd['props'] = old['props']; gd['props_note'] = old.get('props_note', gd.get('props_note'))
    if not gd.get('injuries') and old.get('injuries'): gd['injuries'] = old['injuries']
    lh_old = [x for x in old.get('line_history') or [] if x.get('as_of') != AS_OF]
    gd['line_history'] = lh_old + gd['line_history']
    gd['pick_history'] = [x for x in old.get('pick_history') or [] if x.get('as_of') != AS_OF] + gd['pick_history']
    _pa = sorted({f.name[:10] for f in HUB.glob(f'preview/*_{G_ID}_*.json') if f.name[:10] < AS_OF})
    prev_asof = _pa[-1] if _pa else None
    changes = [x for x in old.get('changes') or [] if x.get('as_of') != AS_OF]
    prevs = []
    if prev_asof:
        for f in sorted(HUB.glob(f'preview/{prev_asof}_{G_ID}_*.json')):
            d = _load(f)
            if d and 'prop' not in f.name: prevs.append(d)
    lp = lh_old[-1] if lh_old else {}
    def line_txt(mk):
        if mk == 'Total':
            if lp.get('total') is not None and g.get('total') is not None and lp['total'] != g['total']: return f"total moved {lp['total']:g} to {g['total']:g}"
            return f"total unchanged at {g.get('total'):g}" if g.get('total') is not None else ''
        sp_old = lp.get('spread'); sp_new = gd['line_history'][-1].get('spread')
        if sp_old and sp_new and sp_old != sp_new: return f"spread moved {sp_old} to {sp_new}"
        if lp.get('ml_away') and lp.get('ml_away') != fp(g.get('ml_a')): return f"spread unchanged ({sp_new}), moneyline {a} {lp.get('ml_away')} to {fp(g.get('ml_a'))}"
        return f"spread unchanged ({sp_new})" if sp_new else ''
    def qb_txt(mk):
        if mk == 'Total': return ''
        out = []
        oq = old.get('qbs') or {}
        for side, t in (('away', a), ('home', h)):
            on = (oq.get(side) or {}).get('name'); nn = (gd.get('qbs', {}).get(side) or {}).get('name')
            if on and nn and on != nn: out.append(f"{t} quarterback changed from {on} to {nn}")
        return '; '.join(out)
    new_by = {}
    for d in docs: new_by.setdefault((d['mk'], _team_of(d['doc']['pick'], d['mk'], a, h)), d)
    old_by = {}
    for pv in prevs: old_by.setdefault((pv['market'], _team_of(pv['pick'], pv['market'], a, h)), pv)
    def reason(mk, who, prev_sig):
        cur = _cur_sigs(g, mk, who)
        add = [k for k in cur if k not in prev_sig]; lost = [k for k in prev_sig if k not in cur]
        bits = []
        if add: bits.append('new signals on ' + who + ': ' + ', '.join(f"{k} ({cur[k]})" for k in add))
        if lost: bits.append('signals no longer showing for ' + who + ': ' + ', '.join(lost))
        lt = line_txt(mk); qt = qb_txt(mk)
        if lt: bits.append(lt)
        if qt: bits.append(qt)
        if not add and not lost and not qt: bits.append('same signals; line move only, no news found')
        t_ = '; '.join(bits); return t_[:1].upper() + t_[1:] + '.'
    seen = set()
    for key, pv in old_by.items():
        mk = pv['market']; who_o = _team_of(pv['pick'], mk, a, h)
        nd = new_by.get(key)
        if nd:
            seen.add(key); nt = nd['tier']; ot = pv.get('tier')
            ns = bool(nd['doc'].get('shadow')); os_ = bool(pv.get('shadow'))
            diff = (abs(ORD.get(nt, 0) - ORD.get(ot, 0)) >= 2) or (GDAY and (nt != ot or ns != os_ or nd['doc']['price'] != pv.get('price') or nd['doc'].get('line') != pv.get('line'))) or (nd['p']['rule'] != pv.get('rule') and ns != os_)
            if not diff: continue
            to = f"{nd['doc']['pick']} {nd['doc']['price']} ({nd['label']}, {nt}{', would-be' if ns else (', card pick' if GDAY else ', tier on')})"
            frm = f"{pv['pick']} {pv.get('price')} ({pv.get('rule_label')}, {ot}{', would-be' if os_ else ''})"
            rs = reason(mk, who_o, _sigs(pv.get('reasons')))
            if nt != ot: rs = f"Tier {ot} to {nt} (signal lead now {nd['basis'].split(' (')[0].replace('signal lead ', '')}). " + rs
            if GDAY and not ns: rs += ' Game day: the tier is on, so it is a card pick.'
            elif GDAY: rs += ' Game day: ' + (nd['doc'].get('conflict') or 'tier off') 
            nd['doc']['change'] = dict(from_as_of=prev_asof, **{'from': frm}, reason=rs, source=SRC_CH)
            changes.append(dict(as_of=AS_OF, market=mk, **{'from': frm, 'to': to}, line_from=pv.get('line'), line_to=nd['doc'].get('line'), reason=rs, source=SRC_CH))
        else:
            opp = [d for k2, d in new_by.items() if k2 not in old_by and ((mk == 'Total') == (d['mk'] == 'Total'))]
            frm = f"{pv['pick']} {pv.get('price')} ({pv.get('rule_label')}, {pv.get('tier')}{', would-be' if pv.get('shadow') else ''})"
            if opp:
                nd = opp[0]; seen.add((nd['mk'], _team_of(nd['doc']['pick'], nd['mk'], a, h)))
                to = f"{nd['doc']['pick']} {nd['doc']['price']} ({nd['label']}, {nd['tier']}{', would-be' if nd['doc'].get('shadow') else ''})"
                rs = reason(nd['mk'], nd['who'], {}) + f" The {pv['pick']} fit is gone: " + reason(mk, who_o, _sigs(pv.get('reasons')))
                nd['doc']['change'] = dict(from_as_of=prev_asof, **{'from': frm}, reason=rs, source=SRC_CH)
                changes.append(dict(as_of=AS_OF, market=nd['mk'], **{'from': frm, 'to': to}, line_from=pv.get('line'), line_to=nd['doc'].get('line'), reason=rs, source=SRC_CH))
            else:
                rs = 'No rule fits now. ' + reason(mk, who_o, _sigs(pv.get('reasons')))
                changes.append(dict(as_of=AS_OF, market=mk, **{'from': frm, 'to': 'No pick'}, line_from=pv.get('line'), line_to=None, reason=rs, source=SRC_CH))
    for key, nd in new_by.items():
        if key in seen or key in old_by: continue
        rs = 'New fit. ' + reason(nd['mk'], nd['who'], {})
        to = f"{nd['doc']['pick']} {nd['doc']['price']} ({nd['label']}, {nd['tier']}{', would-be' if nd['doc'].get('shadow') else ''})"
        nd['doc']['change'] = dict(from_as_of=prev_asof, **{'from': 'No pick'}, reason=rs, source=SRC_CH)
        changes.append(dict(as_of=AS_OF, market=nd['mk'], **{'from': 'No pick', 'to': to}, line_from=None, line_to=nd['doc'].get('line'), reason=rs, source=SRC_CH))
    gd['changes'] = changes
    for d in docs:
        if d['doc'].get('change'):
            coll = 'picks' if GDAY else 'preview'
            json.dump(d['doc'], open(OUT / coll / f"{d['doc_id']}.json", 'w'), ensure_ascii=False, indent=1)
    REPORT_CH.extend((G_ID, c['market'], c['from'], c['to']) for c in changes if c['as_of'] == AS_OF)
    return gd
REPORT_CH = []

def mkt_key(p): return 'total' if p['market'] == 'Total' else ('ml' if p['market'] == 'Moneyline' else 'side')

def logs(t):
    x = G[(G.homeTeam == t) | (G.awayTeam == t)].sort_values('startDate'); out = []
    for r in x.itertuples():
        h = r.homeTeam == t; pf, pa = (r.homePoints, r.awayPoints) if h else (r.awayPoints, r.homePoints)
        if pd.isna(pf) or pd.isna(pa): continue
        ls = lambda s: [int(float(v)) for v in str(s).strip('{}[]').split(',') if v.strip() not in ('', 'nan', 'None')] if isinstance(s, str) else []
        lf, la = (ls(r.homeLineScores), ls(r.awayLineScores)) if h else (ls(r.awayLineScores), ls(r.homeLineScores))
        g = dict(date=(pd.Timestamp(r.startDate) - pd.Timedelta(hours=7)).strftime('%Y-%m-%d'), opp=r.awayTeam if h else r.homeTeam, opp_name=r.awayTeam if h else r.homeTeam,
                 opp_rank=None, site='neutral' if r.neutralSite else ('home' if h else 'away'), pf=int(pf), pa=int(pa), ot=len(lf) > 4)
        if lf and la and len(lf) == len(la):
            g['periods'] = {'labels': ['Q1', 'Q2', 'Q3', 'Q4'] + (['OT'] if len(lf) > 4 else []), 'for': lf[:4] + ([sum(lf[4:])] if len(lf) > 4 else []), 'against': la[:4] + ([sum(la[4:])] if len(la) > 4 else [])}
        out.append(g)
    return out
def trend(t, rest):
    L = logs(t); l5 = L[-5:]
    Wl = lambda gs: f"{sum(g['pf'] > g['pa'] for g in gs)}-{sum(g['pf'] < g['pa'] for g in gs)}"
    sc = lambda gs: dict(record=Wl(gs), pf=round(sum(g['pf'] for g in gs) / max(len(gs), 1), 1), pa=round(sum(g['pa'] for g in gs) / max(len(gs), 1), 1), games=len(gs),
                         home_away=' · '.join(f"{Wl([g for g in gs if g['site'] == s])} {s}" for s in ('home', 'away', 'neutral') if any(g['site'] == s for g in gs)).replace(' away', ' road'))
    nov = [g for g in L if g['date'] >= '2026-11-01']; wk = [g for g in L if g['date'] >= '2026-11-30']
    stk = 0
    for g in reversed(L):
        w = g['pf'] > g['pa']
        if stk == 0: stk = 1 if w else -1
        elif (stk > 0) == w: stk += 1 if w else -1
        else: break
    return dict(last5=['W' if g['pf'] > g['pa'] else 'L' for g in l5], pf=sc(L)['pf'], pa=sc(L)['pa'], last5_scores=[g['pf'] for g in l5], last5_totals=[g['pf'] + g['pa'] for g in l5],
                last5_margins=[g['pf'] - g['pa'] for g in l5], rest_days=rest, back_to_back=False, streak=('W' if stk > 0 else 'L') + str(abs(stk)),
                history=dict(season=sc(L), month=sc(nov), week=sc(wk) if wk else None, last10=sc(L[-10:]), last5=sc(l5)), games=list(reversed(L[-10:])),
                note='CFBD game results from the cfb-card repo; no closing spread or total saved for these games.')
def team_doc(g, t, k):
    tid = TID.get(t); m = MASC.get(t)
    return dict(code=slug(t), name=f"{t} {m}" if isinstance(m, str) else t, short=t, record=g.get('rec_' + k), conf_record=g.get('crec_' + k),
                conference=g.get('conf_' + k), venue_record=f"{g.get('venue_rec_' + k)} {'road' if k == 'a' else 'home'}" if not g.get('neutral') else g.get('neutral_rec_' + k),
                rank=g.get('rank_' + k), rank_label=f"Model #{g.get('rank_' + k)}", rating=f"{g['rating_' + k]:.1f}" if g.get('rating_' + k) is not None else None,
                color=COL.get(str(tid)), logo=None, stats=stats(t), espn_id=str(tid) if tid else None)

# experts
EX = {}
ABBR = {}
for l in (W / 'an/splits_dec12.txt').read_text().split('#NCAAF', 1)[1].splitlines()[1:]:
    p = l.split('|')
    if len(p) > 5: ABBR[f'{p[0]}@{p[1]}'] = int(p[4])
ROT = {}
for it in (W / 'rots_dec12.txt').read_text().split(';'):
    gm, r = it.rsplit(' ', 1); ROT[int(r)] = gm
for l in EXF.read_text().split('#NCAAF', 1)[1].splitlines()[1:]:
    q = l.strip().split('|')
    if len(q) < 7: continue
    gk, name, user, rc, pick, price, units = q
    gm = ROT.get(ABBR.get(gk))
    if not gm: continue
    mk = 'Total' if pick.split()[0] in ('Over', 'Under') else ('Moneyline' if pick.split()[-1].lstrip('+-') == price.lstrip('+-') else 'Spread')
    EX.setdefault(gm, []).append(dict(name=name, platform='Action Network', pick=pick, market=mk, price=price, units=units, record=rc + ' last month',
                                      url=f'https://www.actionnetwork.com/picks/profile/{user}', pulled_at='2026-12-12 ~7:46 AM Phoenix, Action Network NCAAF picks feed (Chrome)'))

WXE = {}
for d_ in ('2026-12-12',):
    f_ = ESPN / d_ / 'weather.json.gz'
    if f_.exists(): WXE.update(json.load(gzip.open(f_)))
WXO = {}
for g_ in S['games']:
    w_ = WXE.get(str(g_['id']))
    if not w_: continue
    loc = f"{w_['venue']}, {w_['city']} {w_['state']}"
    if w_.get('indoor'): WXO[f"{g_['away']}@{g_['home']}"] = dict(wx=None, note=f"Indoor: {loc} (ESPN venue flag: dome or roof).")
    elif w_.get('temp_f') is not None:
        WXO[f"{g_['away']}@{g_['home']}"] = dict(wx=dict(temp=w_['temp_f'], wind=w_['wind_mph'], precip=w_['rain_pct'], gust=w_.get('gust_mph')), note=None, loc=loc)
TAGN = {'SA': 'Sharp', 'BM': 'Big money', 'PRO': 'PRO', 'MP': 'Model', 'EXP': 'Experts'}
report = dict(card=[], wouldbe=[], notes=[], qb2=[])
QB = {}
for g in S['games']:
    a, h = g['away'], g['home']; G_ID = gid(g)
    LSg = LSO.get(f'{a}@{h}', LS); GDAY = g['date'] == TODAY
    if g.get('started') or g['date'] < TODAY or g['time'].startswith('10:'): report['notes'].append(f'started {G_ID}'); continue
    for t in (a, h):
        if t not in QB: QB[t] = qb_info(t)
    fits = (g['picks'] or g['preview_picks']) + g.get('fits', [])
    docs = []
    for p in fits:
        mk = p['market']; who = p['team']
        opp = (h if who == a else a) if mk != 'Total' else ('Under' if who == 'Over' else 'Over')
        why = [item(x, mk if mk != 'Moneyline' else 'Spread') for x in p['why'] if x['pts'] or x['key'] == 'projection']
        ag = [item(x, mk if mk != 'Moneyline' else 'Spread') for x in p['against'] if x['pts'] or x['key'] == 'projection']
        tier, basis = lead(why, ag)
        on, r, n, rm = tier_state(p['rule'], tier)
        label = (MR.get(p['rule']) or {}).get('label') or p['rule_label']
        docs.append(dict(p=p, mk=mk, who=who, opp=opp, why=why, ag=ag, tier=tier, basis=basis, on=on, label=label))
    card = [d for d in docs if d['on']]
    order = {'Strong': 3, 'Solid': 2, 'Lean': 1}
    for d in card:
        for e in card:
            if d is e or (d['mk'] == 'Total') != (e['mk'] == 'Total'): continue
            if d['who'] != e['who'] and d['on'] and e['on']:
                lo = d if order[d['tier']] < order[e['tier']] else e
                lo['on'] = False; lo['opp_conflict'] = dict(with_=(d if lo is e else e)['p']['text'])
    for d in docs:
        d['rules'] = sorted({e['p']['rule'] for e in docs if e['mk'] == d['mk'] and e['p']['text'] == d['p']['text']})
    qbs = dict(away=QB[a], home=QB[h])
    qb_note = ' '.join(f"{t}: {q['name']} ({q['depth']}, {q['status'].lower()})." for t, q in ((a, qbs['away']), (h, qbs['home'])) if q.get('name'))
    trA, trH = trend(a, g.get('rest_a')), trend(h, g.get('rest_h'))
    hm = g.get('our_margin'); ot = g.get('our_total'); wx = g.get('wx') or {}
    wxo = WXO.get(f'{a}@{h}')
    if wxo is not None: wx = wxo.get('wx') or {}
    wx_note = (wxo or {}).get('note')
    wxs = f"Forecast {wx['temp']:.0f}°F, wind {wx['wind']:.0f} mph, rain {wx['precip']}%." if wx.get('temp') is not None else ''
    seen = {}
    for d in docs:
        p = d['p']; mk = d['mk']; mkk = mkt_key(p); who, opp = d['who'], d['opp']; k = 'a' if who == a else 'h'
        base = f"{AS_OF}_{G_ID}_{mkk}"; did = base if base not in seen else f"{base}_{p['rule']}"; seen[did] = 1
        if GDAY: did = f"{G_ID}_{mkk}_{p['rule']}"
        scored = [x for x in p['why'] if x['pts']]
        fr = (f"{d['label']} fits because " + ', '.join(plain(x, who if mk != 'Total' else f'the {who.lower()}') for x in scored) + '.') if scored else f"{d['label']} fits ({p.get('rule_text') or ''})."
        agl = [x for x in p['against'] if x['pts']]
        ag_txt = ('Working against it: ' + ', '.join(plain(x, opp if mk != 'Total' else f'the {opp.lower()}') for x in agl) + '.') if agl else ''
        if mk == 'Total':
            proj_for = ot is not None and ((ot > p['line']) == (who == 'Over'))
            ptxt = f"Our model projects {ot:.1f} total points against {p['line']:g}." if ot is not None else ''
            body_for = ' '.join(x for x in [ptxt if proj_for else '', team_sentence(g, a, 'a'), team_sentence(g, h, 'h'), wxs] if x)
            body_ag = ' '.join(x for x in [ag_txt, ptxt if not proj_for else ''] if x) or 'Nothing notable.'
        else:
            if hm is not None:
                fav_t = h if hm > 0 else a; ptxt = f"Our model makes {fav_t} a {abs(hm):.1f} point favorite"
                if mk == 'Spread': cover = (hm if who == h else -hm) + p['line'] > 0; ptxt += f" against the {who} {fl(p['line'])} line."
                else: cover = (hm > 0) == (who == h); ptxt += '.'
            else: ptxt, cover = '', True
            o = 'h' if k == 'a' else 'a'
            q = qbs['away' if k == 'a' else 'home']; qo = qbs['home' if k == 'a' else 'away']
            qtxt = f"{who} starts {q['name']} ({q['depth']})." if q.get('name') and q['depth'] != 'QB1' else ''
            qotxt = f"{opp} is on {qo['name']} ({qo['depth']})." if qo.get('name') and qo['depth'] != 'QB1' else ''
            body_for = ' '.join(x for x in [ptxt if cover else '', team_sentence(g, who, k), matchup1(who, opp), qotxt] if x)
            body_ag = ' '.join(x for x in [ag_txt, ptxt if not cover else '', team_sentence(g, opp, o), matchup1(opp, who), qtxt] if x)
        summary = {'for': (fr + ' ' + body_for).strip(), 'against': body_ag.strip()}
        line = p['line'] if mk != 'Moneyline' else None
        doc = dict(sport='fbs', away=a, home=h, game=f'{a} @ {h}', game_id=G_ID, game_date=g['date'], date=g['date'], week=S['week'], time=g['time'], espn_id=str(g['id']),
                   market=mk, pick=p['text'], price=fp(p['price']), line=line, book=LSg, line_source=LSg,
                   rule=p['rule'], rule_key=p['rule'], rule_label=d['label'], rule_tier=p.get('tier'), tier=d['tier'], tier_basis=d['basis'],
                   reasons=d['why'], against=d['ag'], signals=[x['label'] for x in d['why'] if x.get('points')],
                   conflicting=bool(p.get('conflicting')), rule_record=rule_record(p['rule'], d['tier']), summary=summary,
                   read_at=READ_AT, qb_note=qb_note, experts=[e for e in EX.get(f'{a}@{h}', []) if e['market'] == mk],
                   rules=d['rules'], as_of=AS_OF, preview=True, logged_at=NOW)
        if GDAY:
            doc.pop('preview'); doc.pop('as_of'); doc.update(result='pending', status='pending')
        if mk == 'Total':
            doc.update(last5_away=trA['last5_totals'], last5_home=trH['last5_totals'], last5_label='game totals, oldest to newest')
            mo = g.get('model_over')
            doc['model'] = dict(projection=f'total {ot:.1f}' if ot is not None else None, hit_pct=round(100 * (mo if who == 'Over' else 1 - mo)) if mo is not None else None, note='cfb-card model, reference only, scored 0')
        else:
            doc.update(last5_away=trA['last5_margins'], last5_home=trH['last5_margins'], last5_label='margins, oldest to newest')
            if hm is not None: doc['model'] = dict(projection=f"{h if hm > 0 else a} by {abs(hm):.1f}", cover_pct=round(100 * p['model_p']) if p.get('model_p') is not None else None, note='cfb-card model, reference only, scored 0')
        doc['model'] = {kk: vv for kk, vv in (doc.get('model') or {}).items() if vv is not None}
        ct = conflict_text(d['label'], p['rule'], d['tier'])
        if d.get('opp_conflict'): ct = f"Opposing card pick in this game ({d['opp_conflict']['with_']}) has the higher tier; logged as a would-be pick."
        if ct: doc['shadow'] = True; doc['conflict'] = ct
        (report['card'] if not ct else report['wouldbe']).append((G_ID, did, doc['pick'], doc['price'], d['label'], d['tier'], g['date']))
        json.dump(doc, open(OUT / ('picks' if GDAY else 'preview') / f'{did}.json', 'w'), ensure_ascii=False, indent=1)
        d['doc_id'] = did; d['doc'] = doc
    # ---------- game doc ----------
    an = g['an']; pub, shp = an.get('pub', {}), an.get('sharp', {})
    def tags(mkt, side): return [TAGN[c[:-1]] for c in shp.get(mkt, []) if c.endswith(side) and c[:-1] in TAGN]
    splits = []; ou = OPN.get(f'{a}@{h}', {})
    for mkt, lab in (('SPREAD', 'Spread'), ('ML', 'Moneyline'), ('TOTAL', 'Total')):
        P = pub.get(mkt); row = dict(market=lab)
        if mkt == 'SPREAD' and P: row['opener'] = f"{a} {P['open']}"
        if mkt == 'TOTAL' and P: row['opener'] = P['open']
        if mkt == 'ML' and P and P.get('open'):
            try: row['opener'] = f"{a} {fp(int(float(P['open'])))}"
            except Exception: pass
        if P and P.get('bets') is not None:
            row['away_or_over'] = dict(tickets=P['bets'], money=P['money'], tags=tags(mkt, 'a')); row['home_or_under'] = dict(tickets=100 - P['bets'], money=100 - P['money'], tags=tags(mkt, 'h'))
        elif shp.get(mkt):
            row['away_or_over'] = dict(tags=tags(mkt, 'a')); row['home_or_under'] = dict(tags=tags(mkt, 'h'))
        else: continue
        splits.append(row)
    moves = []
    if g.get('open_a') is not None and g.get('spread_h') is not None:
        moves.append(f"Spread opened {a} {fl(g['open_a'])}, now {a} {fl(-g['spread_h'])} (open: {ou.get('src_spread', 'Action Network open')}; now: Odds API median of books)")
    if ou.get('total') is not None and g.get('total') is not None:
        moves.append(f"Total opened {ou['total']:g}, now {g['total']:g} (open: {ou.get('src_total')}; now: Odds API median of books)")
    reasons = dict(side_away=[item(x, 'Spread') for x in g['sig_side'][a] if x['pts']], side_home=[item(x, 'Spread') for x in g['sig_side'][h] if x['pts']],
                   total_over=[item(x, 'Total') for x in g['sig_tot']['Over'] if x['pts']], total_under=[item(x, 'Total') for x in g['sig_tot']['Under'] if x['pts']])
    side_an = (f"Our model makes {h if hm > 0 else a} a {abs(hm):.1f} point favorite against the line ({a} {fl(-g['spread_h'])})." if hm is not None and g.get('spread_h') is not None else '') + ' ' + \
              ' '.join(x for x in [team_sentence(g, a, 'a'), team_sentence(g, h, 'h'), matchup1(a, h), matchup1(h, a)] if x)
    for t, q in ((a, qbs['away']), (h, qbs['home'])):
        if q.get('name') and q['depth'] != 'QB1': side_an += f" {t} is expected to start {q['name']} ({q['depth']}): {q['note']}"
    tot_an = (f"Total {g['total']:g}" + (f" (opened {ou['total']:g})" if ou.get('total') is not None and ou['total'] != g['total'] else '') + (f"; our model projects {ot:.1f}." if ot is not None else '.')) if g.get('total') is not None else ''
    tot_an += f" {a} scores {g.get('ppg_a')} and allows {g.get('papg_a')} a game; {h} scores {g.get('ppg_h')} and allows {g.get('papg_h')}." if g.get('ppg_a') is not None else ''
    tot_an += ' ' + (wxs or (wx_note or ''))
    rain = bool(wx.get('precip') is not None and wx['precip'] >= 50 and 'dome' not in (g.get('venue') or '').lower())
    if rain: tot_an += f" Rain is expected ({wx['precip']}%): it usually slows the passing game and favors the run, which leans the total lower and hurts passing and receiving props."
    newp = {}
    for slot, mks in (('side', ('Spread', 'Moneyline')), ('total', ('Total',))):
        cand = [d for d in docs if d['mk'] in mks]
        cand.sort(key=lambda d: (not d['doc'].get('shadow'), order[d['tier']], d['mk'] == 'Moneyline'), reverse=True)
        analysis = (side_an if slot == 'side' else tot_an).strip()
        if cand:
            c = cand[0]; dd = c['doc']
            ent = dict(pick=dd['pick'], price=dd['price'], tier=c['tier'], rule_label=c['label'], doc_id=c['doc_id'], summary=dd['summary'],
                       rules=[(MR.get(r) or {}).get('label', r) for r in c['rules']], analysis=analysis, preview=True, as_of=AS_OF)
            if GDAY: ent.pop('preview'); ent.pop('as_of')
            if dd.get('shadow'): ent['shadow'] = True
            if len(cand) > 1: ent['also'] = [f"{e['doc']['pick']} {e['doc']['price']} ({e['label']}, {e['tier']}{', would-be' if e['doc'].get('shadow') else ''})" for e in cand[1:]]
            newp[slot] = ent
        else:
            if slot == 'side':
                none = (g.get('nopick') or 'No side rule fits.').replace('Signals tied on the side, so no rule applies.', 'The side signals are even (Action Network and game context points tie), so no side rule fits.')
            else:
                ov = [x['label'] for x in g['sig_tot']['Over'] if x['pts']]; un = [x['label'] for x in g['sig_tot']['Under'] if x['pts']]
                if not ov and not un: none = 'No total rule fits: Action Network shows no money vs tickets, PRO systems or sharp signal on either side of the total.'
                else: none = f"No total rule fits: the total signals are split or too thin (Over: {', '.join(ov) or 'none'}; Under: {', '.join(un) or 'none'}), and the total rules need money vs tickets or PRO systems on one side only."
            newp[slot] = dict(none=none + ('' if GDAY else ' Preview only: picks post on game day.'), analysis=analysis) if GDAY else dict(none=none + ' Preview only: picks post on game day.', analysis=analysis, as_of=AS_OF)
    ex = EX.get(f'{a}@{h}', [])
    for t, q in ((a, qbs['away']), (h, qbs['home'])):
        if q.get('depth') == 'QB2': report['qb2'].append((G_ID, t, q['name'], q.get('season_qb1')))
    gd = dict(sport='fbs', date=g['date'], week=S['week'], time=g['time'], kickoff_label=f"{g['day']} {g['time']}", status='scheduled', espn_id=str(g['id']),
              away=team_doc(g, a, 'a'), home=team_doc(g, h, 'h'), venue=g.get('venue'), neutral=bool(g.get('neutral')), conference_game=bool(g.get('confgame')),
              weather=(f"{wx['temp']:.0f}°F, wind {wx['wind']:.0f} mph, rain {wx['precip']}% (ESPN Open-Meteo kickoff forecast, repo pull Dec 12; gusts to {WXE.get(str(g['id']), {}).get('gust_mph', 0):.0f} mph, effective wind for the model {wx['wind']:.0f} mph)" if wx.get('temp') is not None else wx_note), weather_note=wx_note, indoor=bool(wx_note and wx_note.startswith('Indoor')), rain_impact=rain,
              lines=dict(book=LSg, line_source=LSg, read_at='Dec 12 7:41 AM Phoenix (Odds API median, 12 books, now_1441)',
                         spread=dict(away=f"{fl(-g['spread_h'])} {fp(g['price_a'])}", home=f"{fl(g['spread_h'])} {fp(g['price_h'])}") if g.get('spread_h') is not None else None,
                         moneyline=dict(away=fp(g.get('ml_a')), home=fp(g.get('ml_h'))),
                         total=dict(over=f"{g['total']:g} {fp(g['over'])}", under=f"{g['total']:g} {fp(g['under'])}") if g.get('total') is not None else None,
                         openers=f"{a} {fl(g['open_a'])} ({ou.get('src_spread', 'Action Network')}) / total {ou.get('total')} ({ou.get('src_total', 'Action Network')})" if g.get('open_a') is not None else None,
                         periods=periods_doc(a, h)[0] or None, team_totals=periods_doc(a, h)[1] or None,
                         periods_note=('First half lines and team totals: Odds API median of books (now_periods_1441, 7:41 AM Phoenix Dec 12; 8 to 9 books 1H, up to 5 books team totals). No quarter lines posted.' if periods_doc(a, h)[0] else 'No first half lines in the Odds API reads for this game yet.')),
              model={kk: vv for kk, vv in dict(our_spread=(f"{h if hm > 0 else a} -{abs(hm):.1f}" if hm is not None else None), our_total=(f"{ot:.1f}" if ot is not None else None),
                         cover_pct_home=round(100 * g['model_cover_h']) if g.get('model_cover_h') is not None else None, over_pct=round(100 * g['model_over']) if g.get('model_over') is not None else None,
                         note='cfb-card model, shown for reference and scored 0', adjustments=[],
                         adjustments_note='No conference availability reports read for this preview; quarterback changes are under QBs and are not in the model number.').items() if vv is not None},
              splits=splits, moves=moves, reasons=reasons, picks=newp, qbs=qbs,
              backup_qb=[f"{t}: {q['name']} ({q['depth']}). {q['note']}" for t, q in ((a, qbs['away']), (h, qbs['home'])) if q.get('depth') == 'QB2'],
              trends=dict(away=trA, home=trH), experts=ex, injuries=[], props=[], props_note='Props post on game day (props tasks).',
              notes=[f"Game day card {AS_OF} (Army-Navy Game, CFBD week 15, MetLife Stadium). Lines: Odds API median of 12 books Dec 12 7:41 AM Phoenix (Navy -3 -105, total 38.5, Navy -154 / Army +130; opened Navy -0.5, total 39.5 at the Action Network book 30 open; Odds API first read Dec 5 Army -1, total 38). Action Network splits and sharp report ~7:45 AM Phoenix Dec 12 (Claude in Chrome): spread tickets 62% Army, money 61% Army; sharp action on Navy (spread; PRO systems no longer lit); top experts on Navy (moneyline); sharp action and PRO systems on the Under, top experts on the Over (total tickets 70% Over). Kickoff weather: ESPN Open-Meteo kickoff forecast (repo pull Dec 12): 45F, wind 7 mph, gusts 11, so no wind points on the model total (A110)."],
              line_history=[dict(as_of=AS_OF, spread=(f"{h} {fl(g['spread_h'])}" if g.get('spread_h') is not None else None), total=g.get('total'), ml_away=fp(g.get('ml_a')), ml_home=fp(g.get('ml_h')), source=LSg)],
              pick_history=[dict(as_of=AS_OF, market=d['mk'], pick=d['doc']['pick'], price=d['doc']['price'], line=d['doc']['line'], tier=d['tier'], rule=d['p']['rule'], shadow=bool(d['doc'].get('shadow'))) for d in docs],
              changes=[], refreshed=f'{NOW} ' + ('game day card' if GDAY else 'preview') + ' (Army-Navy, CFBD week 15)')
    gd = merge_prev(G_ID, gd, docs, g, GDAY)
    json.dump(gd, open(OUT / 'games' / f'{G_ID}.json', 'w'), ensure_ascii=False, indent=1)
report['changes'] = REPORT_CH
json.dump(report, open(W / 'report07.json', 'w'), indent=1, default=str)
print('games', len(os.listdir(OUT / 'games')), 'preview', len(os.listdir(OUT / 'preview')))
print('PREVIEW CARD (tier on):'); [print(' ', x) for x in report['card']]
print('WOULD-BE', len(report['wouldbe'])); print('QB2', report['qb2']); print('NOTES', report['notes'])
