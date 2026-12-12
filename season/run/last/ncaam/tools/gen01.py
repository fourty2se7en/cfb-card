import json,glob,os,re,copy
T='/home/claude/season/ncaam/dec01p/tools'; O='/home/claude/season/ncaam/dec01p/out'
ASOF='2026-11-30'; DAY='2026-12-01'; READ='9:17 PM Nov 30'
LS='ESPN DraftKings, one book (credit pause)'
REPL=[('The Odds API median of books',LS),('The Odds API median open','ESPN DraftKings open'),('Odds API now','ESPN DraftKings now'),
      ('The Odds API books have not posted this game','ESPN DraftKings has not posted this game'),('Odds API median','ESPN DraftKings'),('The Odds API','ESPN DraftKings')]
def fix(o):
    s=json.dumps(o,ensure_ascii=False)
    for a,b in REPL: s=s.replace(a,b)
    return json.loads(s)
S=json.load(open(T+'/splits.json')); SHP=json.load(open(T+'/sharp.json'))
_M=json.load(open('/tmp/hub/meta/ncaam.json')); _M=_M.get('data',_M)
TR={r['key']:(r.get('tiers') or {}) for r in _M['rules']}
def trec(rule,tier):
    t=(TR.get(rule) or {}).get(tier) or {}; s_=t.get('real')
    if not s_: return None
    return f"{tier} tier: {s_['w']}-{s_['l']}"+(f"-{s_['p']}" if s_.get('p') else '')+f" {s_['u']:+.2f}u (season record at the close, Nov 30 nightly rebuild)"
def short(t,n=2):
    x=re.split(r'(?<=\.) ',t or ''); return ' '.join(x[:n])
def sh_side(k,sec,i):
    a,h=k.split('-',1); return ['Over','Under'][i] if sec=='total' else [a,h][i]
PD={}
for f in glob.glob(T+'/pd/*.json'):
    x=json.load(open(f)); PD[x['id']]=fix(x['data'])
games={}
for f in sorted(glob.glob(T+'/gd/*.json')):
    gid=os.path.basename(f)[:-5]; g=fix(json.load(open(f))); k=gid.split('_')[1]
    g.pop('lineups',None); g.pop('units',None); g['lineups_note']='Lineups and unit ratings added by the lineup step'
    for s_ in (g.get('trends') or {}):
        if isinstance(g['trends'][s_],dict) and g['trends'][s_].get('games'): g['trends'][s_]['games']=g['trends'][s_]['games'][:5]
    g['lines']['book']=LS; g['lines'].pop('periods',None); g['lines']['read_at']=READ
    v=S.get(k)
    if v:
        if v['ml']['home_tickets'] is not None and not any(s.get('market')=='Moneyline' for s in g['splits']):
            g['splits'].append(dict(market='Moneyline',source='Action Network (early read 9:25 PM Nov 30)',away_or_over=dict(tickets=100-v['ml']['home_tickets'],money=100-v['ml']['home_money'],tags=[]),home_or_under=dict(tickets=v['ml']['home_tickets'],money=v['ml']['home_money'],tags=[])))
        if v['total']['over_tickets'] is not None and not any(s.get('market')=='Total' for s in g['splits']):
            g['splits'].append(dict(market='Total',opener=f"{v['open']['total']:g}",source='Action Network (early read 9:25 PM Nov 30)',away_or_over=dict(tickets=v['total']['over_tickets'],money=v['total']['over_money'],tags=[]),home_or_under=dict(tickets=100-v['total']['over_tickets'],money=100-v['total']['over_money'],tags=[])))
    L=SHP.get(k,[])
    g['sharp']=[dict(market={'spread':'Spread','ml':'Moneyline','total':'Total'}[a],signal=b,side=sh_side(k,a,i),source='Action Network sharp report, early read 9:30 PM Nov 30') for a,b,i in L]
    if L: g.setdefault('notes',[]).append('Action Network sharp report (early, 9:30 PM Nov 30): '+'; '.join(f"{x['signal']} on {x['side']} ({x['market'].lower()})" for x in g['sharp']))
    g['notes'].append('Preview built Mon Nov 30, 9:17 PM Phoenix. Picks are previews until the morning close-out: spread splits were not posted yet and no expert picks were up.')
    g['run']=ASOF+' preview'; g['preview']=True; g['as_of']=ASOF
    games[gid]=g
# preview docs
prev={}
for pid,d in PD.items():
    gid=pid.rsplit('_',1)[0] if pid.count('_')==2 else '_'.join(pid.split('_')[:2])
    d=dict(d)
    for kk in ('facts_for','last5','day','rule_variant','result','final'): d.pop(kk,None)
    if isinstance(d.get('rule_record'),dict):
        tr=trec(d.get('rule_key') or d.get('rule'),d.get('tier'))
        if tr: d['rule_record']=dict(d['rule_record'],tier=tr)
    k=gid.split('_')[1]; mk=d.get('market')
    if mk=='Moneyline':
        team=(d.get('pick') or '').split(' ')[0]
        for a,b,i in SHP.get(k,[]):
            if a!='spread': continue
            side=sh_side(k,a,i); it=dict(label=b,detail=f"Action Network sharp report: {b} on {side} (spread)",points=None,market='Spread',source='Action Network')
            (d.setdefault('reasons',[]) if side==team else d.setdefault('against',[])).append(it)
    if d.get('shadow') and isinstance(d.get('summary'),dict): d['summary']={'for':short(d['summary'].get('for')),'against':short(d['summary'].get('against'))}
    g=games.get(gid,{})
    d.update(sport='ncaam',as_of=ASOF,game_id=gid,game_date=DAY,preview=True,line_source=LS,read_at=READ,time=g.get('time',d.get('time')))
    if d.get('shadow'): d['pending_hub']=True
    prev[f"{ASOF}_{pid}"]=d
# game doc histories
for gid,g in games.items():
    ln=g['lines']; sp=(ln.get('spread') or {}).get('home'); tot=(ln.get('total') or {}).get('over')
    g['line_history']=[dict(as_of=ASOF,read_at=READ,spread=f"{g['home']['code']} {sp}" if sp else None,total=tot,ml_away=(ln.get('moneyline') or {}).get('away'),ml_home=(ln.get('moneyline') or {}).get('home'),source=LS)]
    ph=[]
    for pv_id,d in prev.items():
        if d['game_id']!=gid: continue
        ph.append(dict(as_of=ASOF,market=d.get('market'),pick=d.get('pick'),price=d.get('price'),line=d.get('line'),tier=d.get('tier'),rule=d.get('rule'),shadow=bool(d.get('shadow')),doc_id=pv_id))
    g['pick_history']=ph; g['changes']=[]
    for mk in ('side','total'):
        p=(g.get('picks') or {}).get(mk)
        if isinstance(p,dict):
            p['preview']=True; p['as_of']=ASOF
            if p.get('doc_id'): p['preview_doc_id']=f"{ASOF}_{p['doc_id']}"
            if 'none' in p and 'game day' not in p['none']: p['none']=p['none'].rstrip('.')+'. Preview: picks post at the morning close-out on game day.'
    for x in g.get('picks_extra') or []:
        if isinstance(x,dict) and x.get('doc_id'): x['preview_doc_id']=f"{ASOF}_{x['doc_id']}"; x['preview']=True
json.dump(games,open(O+'/games.json','w'),ensure_ascii=False); json.dump(prev,open(O+'/preview.json','w'),ensure_ascii=False)
print('games',len(games),'preview',len(prev),'card-level',sum(1 for d in prev.values() if not d.get('shadow')))
