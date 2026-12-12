import json,re,sys,difflib
W='/home/claude/season/ncaam/dec12/w/data'; T='/home/claude/season/ncaam/dec12/tools'
ET={l.split('|')[0]:l.split('|') for l in open(W+'/espn_today_m.txt').read().splitlines()[1:]}
N2C={};GAMES={}
for l in open(W+'/raw/teaminfo_m_20261212.txt'):
    gid,a,h,v=l.rstrip('\n').split('|'); e=ET.get(gid)
    if not e: continue
    N2C[a.split('^')[0]]=e[2];N2C[h.split('^')[0]]=e[3]; GAMES[frozenset((e[2],e[3]))]=(e[2],e[3])
AL={'NW':'NU','TOWS':'TOW','MASSL':'UML','WM':'W&M','MHU':'MERC','ALBY':'UALB','MCNS':'MCN','CSF':'CSUF','VALP':'VAL','L-IL':'LUC','CHS':'CHST','OKLA':'OU','DET':'DETM','NHC':'NHVN','LINW':'LIN','CAMP':'CAM','TARL':'TAR','CHAT':'UTC','WEBB':'GWEB','JAC':'JAX','IND':'IU','UWG':'WGA','HP':'HPU','AFA':'AF','UMKC':'KC','BSU':'BOIS','MIZZ':'MIZ','GC':'GCU','CCAR':'CCU'}
import gzip
_EV=json.load(gzip.open('/home/claude/cfb-card/season/data/espn/ncaam/2026-12-12/scoreboard.json.gz'))['events']
_ID2={l.split('|')[0]:l.split('|') for l in open(W+'/espn_today_m.txt').read().splitlines()[1:]}
_TN={}
for e in _EV:
    if e['id'] not in _ID2: continue
    r=_ID2[e['id']]
    for c in e['competitions'][0]['competitors']:
        t=c['team']; cd=r[2] if c['homeAway']=='away' else r[3]
        _TN[cd]=[x.lower() for x in (t.get('location',''),t.get('shortDisplayName',''),t.get('displayName',''),t.get('abbreviation',''),t.get('name',''))]
def _nz(x): return x.lower().replace('st.','state').replace(' st',' state').replace('.','').strip()
def _sim(nm,cd):
    return max(difflib.SequenceMatcher(None,_nz(nm),_nz(v)).ratio() for v in _TN.get(cd,['']))
def match(an_a,an_h,ab_a,ab_h):
    best=None
    for fs,(x,y) in GAMES.items():
        for a,h in ((x,y),(y,x)):
            sc=_sim(an_a,a)+_sim(an_h,h)+(0.5 if ab_a==a else 0)+(0.5 if ab_h==h else 0)
            if best is None or sc>best[0]: best=(sc,a,h)
    return best
sec=[]
for _l in open('/home/claude/season/ncaam/dec12/an/splits_dec12.txt').read().split('## ncaab (NCAAM)')[1].split('\n## ')[0].splitlines()[1:]:
    _f=_l.strip().split('|')
    if len(_f)<9: continue
    _n=_f[2].split('/',1)
    sec.append('|'.join(_f[:2]+_n+['','',('12-13T' if int(_f[3][:2])<10 else '12-12T')+_f[3],_f[4]]+_f[5:9]))
rows=[];S={}
for l in sec:
    f=l.strip().split('|')
    if len(f)<12: continue
    f[2]=f[2];
    bm=match(f[2],f[3],f[0],f[1]); a,h=bm[1],bm[2]
    if bm[0]<1.3: print('LOWMATCH',f[:4],bm,file=sys.stderr); continue
    if frozenset((a,h)) not in GAMES: print('NOMATCH',f[:4],a,h,file=sys.stderr); continue
    sw=GAMES[frozenset((a,h))]!=(a,h)
    if sw: print('SWAP',a,h,file=sys.stderr)
    sp=re.match(r'S([+-]?[\d.]+)@([+-]?\d+):(\d+)/(\d+)',f[8]); ml=re.match(r'M([+-]?\d*)/([+-]?\d*):(\d*)/(\d*)',f[9]); t=re.match(r'T([\d.]+):(\d+)/(\d+)',f[10])
    if not sp or not f[7]: print('NOSPREAD',f[:4],file=sys.stderr); continue
    hs,ht,hm=float(sp[1]),int(sp[3]),int(sp[4])
    if sw:
        a,h=h,a; hs=-hs; ht,hm=(100-ht,100-hm) if not(ht==0 and hm==0) else (0,0); o=[str(-float(f[11][1:].split(',')[0])),f[11][1:].split(',')[1]]
    else: o=f[11][1:].split(',')
    ao=-float(o[0]); ok=not(ht==0 and hm==0)
    rows.append('|'.join([a,h,f"{ao:+g}",f"{100-ht}%" if ok else '',f"{ht}%" if ok else '',f"{100-hm}%" if ok else '',f"{hm}%" if ok else '']))
    mt=int(ml[3] or 0) if ml else 0; mm=int(ml[4] or 0) if ml else 0
    mla=int(ml[1]) if ml and ml[1] else None; mlh=int(ml[2]) if ml and ml[2] else None
    if sw:
        mla,mlh=mlh,mla
        if mt or mm: mt,mm=100-mt,100-mm
    tt,tmm=(int(t[2]),int(t[3])) if t else (0,0)
    S[f"{a}-{h}"]=dict(away=a,home=h,start_utc='2026-'+f[6],bets=int(f[7]),spread=dict(home_line=hs,price=int(sp[2]),home_tickets=ht if ok else None,home_money=hm if ok else None,away_tickets=100-ht if ok else None,away_money=100-hm if ok else None),
      ml=dict(away=mla,home=mlh,home_tickets=mt if (mt or mm) else None,home_money=mm if (mt or mm) else None),
      total=dict(line=float(t[1]) if t else None,over_tickets=tt if (tt or tmm) else None,over_money=tmm if (tt or tmm) else None),open=dict(home_spread=float(o[0]),total=float(o[1])),names=(f[2],f[3]),anab=(f[0],f[1]),sw=sw)
open(W+'/an_m.txt','w').write('\n'.join(rows)+'\n')
open(W+'/raw/an_m_20261212.txt','w').write('\n'.join(rows)+'\n')
json.dump(S,open(T+'/splits.json','w'),indent=1)
print('splits rows',len(rows))
