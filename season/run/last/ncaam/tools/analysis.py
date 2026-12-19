# Dec 16: full paragraph game analysis for picks.side / picks.total (pick or no pick), player season averages on lineups, team stats.
import json,glob,gzip,os,re,datetime as dt
from collections import defaultdict
B='/home/claude/season/ncaam/dec19'; V=B+'/vhub/sports/ncaam'; DAY='2026-12-19'
E='/home/claude/cfb-card/season/data/espn/ncaam'
def num(x):
    try: return float(x)
    except Exception: return 0.0
P=defaultdict(lambda: defaultdict(float))
d0=dt.date(2026,11,1)
while d0<dt.date(2026,12,16):
    f=f'{E}/{d0.isoformat()}/boxscores.json.gz'
    if os.path.exists(f):
        for b in json.load(gzip.open(f,'rt')).values():
            for t in b.get('players') or []:
                ab=(t.get('team') or {}).get('abbreviation'); st=(t.get('statistics') or [{}])[0]
                lab=st.get('labels') or st.get('names') or []; ix={k:i for i,k in enumerate(lab)}
                for a in st.get('athletes') or []:
                    if a.get('didNotPlay') or not a.get('stats'): continue
                    s=a['stats']; g=lambda k: num(s[ix[k]]) if k in ix and ix[k]<len(s) else 0.0
                    if g('MIN')<=0: continue
                    n=(a.get('athlete') or {}).get('displayName'); p=P[(ab,n)]
                    p['g']+=1; p['pts']+=g('PTS'); p['reb']+=g('REB'); p['ast']+=g('AST'); p['min']+=g('MIN')
    d0+=dt.timedelta(days=1)
TS=json.load(gzip.open(f'{E}/{DAY}/team_stats.json.gz','rt'))
def tstats(t):
    i=TS['index'].get(t.get('code')) or TS['index'].get(t.get('name'))
    return (TS['teams'].get(i) or {}).get('stats') if i else None
f1=lambda v:f'{v:.1f}'
def avg_line(p): return f"{p['ppg']} points, {p['rpg']} rebounds, {p['apg']} assists"
def key_players(g,side):
    L=[p for p in g['lineups'][side] if p.get('ppg') is not None and p.get('status','Active') not in ('Out',)]
    L.sort(key=lambda p:-p['ppg']); return L[:2]
SH=lambda g,mk:[s for s in g.get('sharp') or [] if s['market'] in mk]
def splits(g,mk):
    for s in g.get('splits') or []:
        if s['market']==mk: return s
def form(t,tr):
    l5=tr.get('last5') or []; w=l5.count('W'); h=(tr.get('history') or {}).get('season') or {}
    x=f"{t['short']} is {w}-{len(l5)-w} in its last {len(l5)}" if l5 else f"{t['short']}"
    x+=f" ({tr.get('streak')})" if tr.get('streak') else ''
    if h: x+=f", {h.get('record')} on the season, {h.get('ats')} against the spread and {h.get('ou')} on totals ({h.get('home_away')})"
    return x
def statline(t,opp,kind):
    s=tstats(t); o=tstats(opp)
    if not s or not o: return ''
    sd={x['label']:x for x in s}; od={x['label']:x for x in o}
    if kind=='side' and 'Points' in sd and 'Points allowed' in od:
        return f"{t['short']} scores {f1(sd['Points']['value'])} a game (rank {sd['Points']['rank']} of {sd['Points']['of']}) against a {opp['short']} defense that allows {f1(od['Points allowed']['value'])} (rank {od['Points allowed']['rank']})"
    return ''
def side_par(g):
    a,h=g['away'],g['home']; p=g['picks'].get('side') or {}; out=[]
    if p.get('pick'): out.append(f"The card is on {p['pick']} ({p.get('price')}), {p.get('rule_label')}, {p.get('tier')} tier.")
    elif p.get('none'): out.append(f"No side pick: {p['none'].rstrip('.')}.")
    m=g.get('model') or {}
    sp=(g.get('lines') or {}).get('spread') or {}
    if m.get('our_spread'): out.append(f"Our efficiency model makes it {m['our_spread']} against the market {h['code']} {sp.get('home','').split(' ')[0]}.")
    for side,t in (('away',a),('home',h)):
        kp=key_players(g,side)
        if kp: out.append(f"{t['short']} runs through "+' and '.join(f"{x['player']} ({avg_line(x)})" for x in kp)+'.')
    inj=[i for i in g.get('injuries') or [] if (i.get('status') or '').lower() in ('out','doubtful')]
    if inj: out.append('Out: '+'; '.join(f"{i['team']} {i['player']} ({i.get('pos','')}, {i['status']})" for i in inj)+'.')
    for t,o in ((a,h),(h,a)):
        s=statline(t,o,'side')
        if s: out.append(s+'.')
    out.append(form(a,g['trends']['away'])+'. '+form(h,g['trends']['home'])+'.')
    mw=(g.get('move_why') or {}).get('spread')
    if mw: out.append(mw)
    else:
        mv=[x for x in g.get('moves') or [] if 'pread' in x]
        if mv: out.append(mv[0]+'.')
    s=splits(g,'Spread')
    if s and (s.get('away_or_over') or {}).get('tickets') is not None:
        out.append(f"Action Network spread splits: {a['code']} {s['away_or_over']['tickets']}% of tickets and {s['away_or_over']['money']}% of the money, {h['code']} {s['home_or_under']['tickets']}% and {s['home_or_under']['money']}%.")
    else:
        s=splits(g,'Moneyline')
        if s and (s.get('away_or_over') or {}).get('tickets') is not None:
            out.append(f"Spread splits were not posted yet; on the moneyline {h['code']} has {s['home_or_under']['tickets']}% of tickets and {s['home_or_under']['money']}% of the money.")
    sh=SH(g,('Spread','Moneyline'))
    if sh: out.append('Action Network sharp report: '+'; '.join(f"{x['signal']} on {x['side']} ({x['market'].lower()})" for x in sh)+'.')
    else: out.append('The Action Network sharp report shows no side signal.')
    ec=(g.get('experts_consensus') or {}).get('Spread')
    if ec: out.append(f"Experts: {', '.join(ec.get('names') or [])} on {h['code'] if ec['side']=='home' else a['code']}"+(f"; against: {', '.join(ec.get('against_names'))}" if ec.get('against_names') else '')+'.')
    return ' '.join(out)
def total_par(g):
    a,h=g['away'],g['home']; p=g['picks'].get('total') or {}; out=[]
    if p.get('pick'): out.append(f"The card is on {p['pick']} ({p.get('price')}), {p.get('rule_label')}, {p.get('tier')} tier.")
    elif p.get('none'): out.append(f"No total pick: {p['none'].rstrip('.')}.")
    m=g.get('model') or {}; tot=((g.get('lines') or {}).get('total') or {}).get('over','').split(' ')[0]
    if m.get('our_total'): out.append(f"Our efficiency model projects {m['our_total']} total points against a market of {tot}.")
    for side,t in (('away',a),('home',h)):
        tr=g['trends'][side]; lt=tr.get('last5_totals') or []
        if lt: out.append(f"{t['short']} games: last 5 totals {', '.join(str(x) for x in lt)} (average {f1(sum(lt)/len(lt))}); it scores {tr.get('pf')} and allows {tr.get('pa')} a game, {((tr.get('history') or {}).get('season') or {}).get('ou','')} on totals.")
    for t,o in ((a,h),(h,a)):
        s=tstats(t)
        if s:
            d={x['label']:x for x in s}
            if 'FG %' in d and '3 point %' in d: out.append(f"{t['short']} shoots {d['FG %']['value']}% from the field (rank {d['FG %']['rank']}) and {d['3 point %']['value']}% from three (rank {d['3 point %']['rank']}).")
    kp=[x for side in ('away','home') for x in key_players(g,side)][:4]
    if kp: out.append('Main scorers: '+'; '.join(f"{x['player']} {x['ppg']} points" for x in kp)+'.')
    mw=(g.get('move_why') or {}).get('total')
    if mw: out.append(mw)
    else:
        mv=[x for x in g.get('moves') or [] if 'otal' in x]
        if mv: out.append(mv[0]+'.')
    s=splits(g,'Total')
    if s and (s.get('away_or_over') or {}).get('tickets') is not None:
        out.append(f"Action Network total splits: Over {s['away_or_over']['tickets']}% of tickets and {s['away_or_over']['money']}% of the money, Under {s['home_or_under']['tickets']}% and {s['home_or_under']['money']}%.")
    sh=SH(g,('Total',))
    if sh: out.append('Action Network sharp report: '+'; '.join(f"{x['signal']} on the {x['side']}" for x in sh)+'.')
    else: out.append('The Action Network sharp report shows no total signal.')
    ec=(g.get('experts_consensus') or {}).get('Total')
    if ec: out.append(f"Experts: {', '.join(ec.get('names') or [])} on the {ec['side'].title()}"+(f"; against: {', '.join(ec.get('against_names'))}" if ec.get('against_names') else '')+'.')
    return ' '.join(out)
n=0; A={}
for f in sorted(glob.glob(V+'/games/2026-12-19_*.json')):
    g=json.load(open(f))
    for side,t in (('away',g['away']),('home',g['home'])):
        s=tstats(t)
        if s: t['stats']=s
        for x in (g.get('lineups') or {}).get(side) or []:
            pp=P.get((t['code'],x['player']))
            if pp and pp['g']: x.update(gp=int(pp['g']),ppg=round(pp['pts']/pp['g'],1),rpg=round(pp['reb']/pp['g'],1),apg=round(pp['ast']/pp['g'],1))
    for mk,fn in (('side',side_par),('total',total_par)):
        if isinstance(g['picks'].get(mk),dict):
            g['picks'][mk]['analysis']=fn(g); A[(os.path.basename(f)[:-5],mk)]=g['picks'][mk]['analysis']
    json.dump(g,open(f,'w'),ensure_ascii=False); n+=1
m=0
for f in glob.glob(V+'/picks/2026-12-19_*.json'):
    i=os.path.basename(f)[:-5]
    if '_prop_' in i: continue
    d=json.load(open(f)); gid='_'.join(i.split('_')[:2]); mk='total' if '_total' in i else 'side'
    if (gid,mk) in A: d['analysis']=A[(gid,mk)]; json.dump(d,open(f,'w'),ensure_ascii=False); m+=1
print('games',n,'pick docs',m)
