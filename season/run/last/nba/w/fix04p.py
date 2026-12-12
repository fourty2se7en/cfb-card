import json,glob,re,os,copy
os.chdir('/home/claude/season/nba/dec04/run')
AS_OF='2026-12-03'; GD='2026-12-04'
M=json.load(open('../w/meta_post04.json'));M=M.get('data',M);R={r['key']:r for r in M['rules']}
NOLINE=set()
ANC={'MIL-DET':'DET -10.5, total 221.5','BKN-TOR':'TOR -7.5, total 221.5','MEM-MIN':'MIN -2.5, total 223.5','DAL-PHX':'PHX -3.5, total 227.5','GSW-POR':'POR -9.5, total 221.5','NOP-LAC':'LAC -3.5, total 230'}
SRC='Odds API median of books'
def rec(x): return None if not x else f"{x['w']}-{x['l']}"+(f"-{x['p']}" if x.get('p') else '')+f" {x['u']:+.2f}u"
def why_off(rk,t):
    tr=(R[rk].get('tiers') or {}).get(t) or {}; r=tr.get('real'); n=(r['w']+r['l']+r.get('p',0)) if r else 0
    lab=R[rk].get('label') or rk
    if not r: return f"the {t} tier of {lab} is off: it has no graded status picks yet (20 needed to turn on)"
    if n<20: return f"the {t} tier of {lab} is off: its status record is {rec(r)} on {n} picks, under the 20 pick minimum"
    if r['u']<0: return f"the {t} tier of {lab} is off: its status record is {rec(r)}, red"
    return None
def ld(f): d=json.load(open(f)); return d.get('data',d)
NOW={}
for ln in open('../t222_now.txt').read().splitlines()[1:]:
    t,rest=ln.split(':',1); f=[x.strip() for x in rest.split('|')]; NOW[t]=dict(sp=f[0],tot=f[1],ml=f[2])
INJ={}
for ln in open('../injuries_raw.txt').read().splitlines()[1:]:
    t,r=ln.split(': ',1); INJ[t]=[m.group(1) for it in r.split('; ') for m in [re.match(r'(.+?) Out \(',it)] if m]
MW=json.load(open('../w/move_why04.json'))
NEWS={os.path.basename(f)[:-5]:json.load(open(f)) for f in glob.glob('../newsout/*.json')}
out={'sports/nba/preview':{},'sports/nba/games':{}}
# ---- pick docs -> preview docs
PK={}
for f in sorted(glob.glob('final/sports_nba_picks__*.json')):
    x=ld(f); did=f.split('__')[1][:-5]; key=did.split('_')[1]
    if key in NOLINE: continue
    rk=x['rule']; t=x['tier']; w=why_off(rk,t)
    on=((R[rk].get('tiers') or {}).get(t) or {}).get('on')
    x['shadow']=bool(x.get('shadow')) or not on
    on=not x['shadow']
    x['rule_label']=R[rk].get('label') or x.get('rule_label')
    if not on and isinstance(x.get('conflict'),str) and 'off' not in x['conflict'] and w is None: x['conflict']=x['conflict'].rstrip('.')+', so this is a would-be preview pick only.'
    elif not on: x['conflict']=(w[0].upper()+w[1:] if w else f"The {t} tier of {x['rule_label']} is off")+', so this is a would-be preview pick only.'
    else: x.pop('conflict',None)
    tr=(R[rk].get('tiers') or {}).get(t) or {}
    if isinstance(x.get('tier_record'),dict): x['tier_record']['real']=rec(tr.get('real')); x['tier_record']['last_3_weeks']=rec(tr.get('real_month'))
    x['tier_status']='on' if on else 'turned off tier'
    x['line_source']=SRC+', opening line'
    x['note']='Preview pick read Thu Dec 3 (about 9:30 PM) for Fri Dec 4: never a card pick, never graded. Priced at the Odds API median of books, first Dec 4 read (9:21 PM Thu, used as the open; the 7:05 AM opener posts Friday). Action Network sharp report not read (built-in browser not signed in to PRO), so sharp signals are missing, not neutral.'
    s=x.get('summary') or {}
    for k in ('for','against'):
        if s.get(k): s[k]=s[k].replace('. York is without','. New York is without').replace("; blended with the opener and calibrated on this season's games it gives",", which gives")
    for k in ('result','final','logged_at'): x.pop(k,None)
    x.update(preview=True,as_of=AS_OF,game_date=GD,game_id=f"{GD}_{key}")
    pid=f"{AS_OF}_{did}"
    out['sports/nba/preview'][pid]=x; PK.setdefault(key,[]).append((pid,x))
# ---- game docs
SLOT={'Moneyline':'side','Spread':'side','Total':'total'}
for f in sorted(glob.glob('final/sports_nba_games__2026-12-04_*.json')):
    g=ld(f); gid=f.split('__')[1][:-5]; key=gid.split('_')[1]; a,h=key.split('-')
    g['props']=[]; g['preview']=True; g['as_of']=AS_OF
    for ad in g['model'].get('adjustments',[]): ad['out']=INJ.get(ad['team'],[])
    src=None
    for side in ('away','home'):
        for p in g.get('lineups',{}).get(side,[]): src=p.pop('source',src)
    g['lineups_source']=src
    n=NEWS.get(gid,{}); g['news']=n.get('news',[]); g['move_why']=MW.get(key) or n.get('move_why') or {}
    if key in NOLINE:
        g['lines']=dict(book=SRC,line_source=SRC,read_at='ESPN scoreboard pulled 10:16 AM Thu Nov 26',none='No DraftKings line posted yet for this game at the preview read.',periods={})
        g['moves']=[]; g.pop('splits',None); g['splits_text']='No Action Network consensus splits posted yet.'
        for k in ('cover_pct_home','over_pct'): g['model'].pop(k,None)
        g['notes']=[f"No DraftKings line yet at the Nov 26 read; Action Network consensus showed {ANC[key]} (not used for picks)."]+[x for x in g.get('notes',[]) if 'texas222' not in x]
        for slot in ('side','total'):
            v=g['picks'].get(slot) or {}
            an=re.sub(r' against [^.]*?\d+(\.\d)? total\.', '.', v.get('analysis',''))
            g['picks'][slot]=dict(none='No pick yet: no DraftKings line was posted for this game at the Thu Nov 26 preview read. Picks post on game day once a line is up.',analysis=an,preview=True,as_of=AS_OF)
        g['line_history']=[]; g['pick_history']=[dict(as_of=AS_OF,market=m,pick='No pick yet',price=None,line=None,tier=None,rule=None,shadow=None) for m in ('side','total')]
        g['reasons']={}
    else:
        L=g['lines']; L['book']=SRC; L['line_source']=SRC; L['read_at']='Odds API median of books, read 9:21 PM Thu Dec 3 (first Dec 4 read, used as open and current)'
        L['openers']=L.get('openers','').replace('The Odds API open','Odds API open')
        L['current']=dict(spread={'away':NOW[a]['sp'],'home':NOW[h]['sp']},moneyline={'away':NOW[a]['ml'],'home':NOW[h]['ml']},total={'over':NOW[a]['tot'][1:],'under':NOW[h]['tot'][1:]})
        L['note']='Spread, total and moneyline above are the Odds API median of books at the first Dec 4 read (9:21 PM Thu Dec 3), used as the open (A32: NBA picks at the opener) until the 7:05 AM opener posts; current is the same read.'
        mv=[]
        for m in g.get('moves',[]):
            mm=re.match(r'(Spread|Total): Action Network open (.+?), DraftKings open (.+?), now .+? at texas222 \((.+?) at DraftKings\)\.',m)
            mv.append(f"{mm.group(1)}: DraftKings opened {mm.group(3)}, now {mm.group(4)} (Action Network open {mm.group(2)})." if mm else m.replace(' at texas222',''))
        g['moves']=mv
        g['notes']=[x.replace('texas222','Odds API median of books') for x in g.get('notes',[])]
        ph=[]
        for slot in ('side','total'):
            v=g['picks'].get(slot) or {}
            Lp=[(pid,x) for pid,x in PK.get(key,[]) if SLOT.get(x['market'])==slot]
            Act=[(pid,x) for pid,x in Lp if not x['shadow']]
            if Act:
                pid,x=Act[0]
                v=dict(pick=x['pick'],price=x['price'],line=x.get('line'),market=x['market'],tier=x['tier'],rule=x['rule'],rule_label=x['rule_label'],doc_id=pid,summary=x.get('summary'),preview=True,as_of=AS_OF,
                       note='Preview pick (active tier) read Thu Dec 3 for Fri Dec 4: not a card pick until the game day close-out confirms it.')
                sh=[q for q,y in Lp if y['shadow']]
                if sh: v['shadow_doc_ids']=sh
                for q,y in Lp: ph.append(dict(as_of=AS_OF,market=slot,pick=y['pick'],price=y['price'],line=y.get('line'),tier=y['tier'],rule=y['rule'],shadow=y['shadow']))
            elif Lp:
                parts=[f"{x['pick']} ({x['price']:+d}) fits {x['rule_label']}, {x['tier']} tier" for pid,x in Lp]
                v['none']="No preview card pick. "+'; '.join(parts)+". Every one of those tiers is off (under the 20 pick minimum or red), so each fit is a would-be preview pick."
                v['shadow_doc_ids']=Lp and [pid for pid,x in Lp]
                for pid,x in Lp: ph.append(dict(as_of=AS_OF,market=slot,pick=x['pick'],price=x['price'],line=x.get('line'),tier=x['tier'],rule=x['rule'],shadow=x['shadow']))
            else:
                v['none']=("No side rule fits: the spread did not move at both opening sources against the tickets, the favorite and underdog moneyline rules need a price inside -200 to +200 with the signals on that team, and the model edge was under the 1% the model rules need."
                           if slot=='side' else "No total rule fits: the total did not fall at both opening sources and the model total sits too close to the posted number for a model rule.")
                v.pop('shadow_doc_ids',None); ph.append(dict(as_of=AS_OF,market=slot,pick='No pick',price=None,line=None,tier=None,rule=None,shadow=None))
            if not Act:
                for k in ('pick','price','tier','rule','rule_label','doc_id','summary','market','line','shadow'): v.pop(k,None)
            v['preview']=True; v['as_of']=AS_OF; g['picks'][slot]=v
        g['pick_history']=ph
        g['line_history']=[dict(as_of=AS_OF,spread=f"{a} {NOW[a]['sp'].split()[0]}",total=NOW[a]['tot'].split()[0][1:],ml_away=NOW[a]['ml'],ml_home=NOW[h]['ml'],source=SRC+' current line')]
    g['changes']=[]
    g['source_read']='Preview read Thu Dec 3 about 9:30 PM Phoenix for Fri Dec 4 (NBA Cup quarterfinal): Odds API median of books at the 9:21 PM read (no first half lines or team totals yet), Action Network splits and experts about 9:25 PM (built-in browser pane; Claude in Chrome not connected; early, 964 to 1,373 bets), sharp report not read (PRO sign in), Sportradar win chances, ESPN injury report of Dec 3 (Dec 4 feed posts 6 AM), box scores and standings through Dec 2 (GitHub pull)'
    js=json.dumps(g)
    assert 'texas222' not in js and 'DraftKings' not in js, (gid,[m for m in re.findall(r'.{60}(?:texas222|DraftKings).{30}',js)])
    out['sports/nba/games'][gid]=g
for pid,x in out['sports/nba/preview'].items():
    js=json.dumps(x)
    if 'texas222' in js or 'DraftKings' in js: print('LABEL',pid,re.findall(r'.{50}(?:texas222|DraftKings).{20}',js)[:3])
json.dump(out,open('preview_out.json','w'),indent=1)
print({k:len(v) for k,v in out.items()})
for pid,x in out['sports/nba/preview'].items(): print(pid, x['pick'], x['price'], x['rule'], x['tier'], 'shadow' if x['shadow'] else 'ACTIVE')

