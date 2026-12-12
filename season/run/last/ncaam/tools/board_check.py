import csv,gzip,sys,json
sys.path[:0]=['/home/claude/cfb-card/odds','/home/claude/cfb-card/season']
import difflib
class TC:
    @staticmethod
    def sim(a,b): return difflib.SequenceMatcher(None,a.lower(),b.lower()).ratio()
D='/home/claude/cfb-card/odds/data/ncaam/2026-11-28/'
def load(f):
    G={}
    for r in csv.DictReader(gzip.open(D+f,'rt')):
        g=G.setdefault(r['event_id'],dict(away=r['away'],home=r['home'],rows=[]));g['rows'].append(r)
    return G
TI={}
for l in open('data/raw/teaminfo_m_20261128.txt'):
    gid,a,h,v=l.rstrip('\n').split('|');TI[gid]=(a.split('^')[0],h.split('^')[0])
def orient(G):
    out={}
    for eid,g in G.items():
        best=None
        for gid,(A,H) in TI.items():
            for s,fl in ((TC.sim(g['away'],A)+TC.sim(g['home'],H),False),(TC.sim(g['away'],H)+TC.sim(g['home'],A),True)):
                if best is None or s>best[0]: best=(s,gid,fl)
        s,gid,fl=best; A,H=TI[gid]
        hn=g['away'] if fl else g['home']
        d={}
        for r in g['rows']:
            if r['market']=='spreads' and r['outcome']==hn: d['hs']=float(r['point']);d['hsp']=int(r['price'])
            if r['market']=='spreads' and r['outcome']!=hn: d['asp']=int(r['price'])
            if r['market']=='h2h': d['mlh' if r['outcome']==hn else 'mla']=int(r['price'])
            if r['market']=='totals': d['t']=float(r['point']); d['op' if r['outcome']=='Over' else 'up']=int(r['price'])
        out[gid]=(round(s,2),fl,eid[:12],d)
    return out
O=orient(load('open_1413.csv.gz'));N=orient(load('now_1440.csv.gz'))
json.dump(dict(O=O,N=N),open('/home/claude/season/ncaam/dec08/tools/board_oddsfix.json','w'))
for l in open('data/espn_board.txt'):
    f=l.rstrip('\n').split('|');gid=f[1]
    o=O.get(gid,(0,0,0,{}))[3];n=N.get(gid,(0,0,0,{}))[3]
    print(f[3],f[4],'board',f[14:20],'| open hs',o.get('hs'),o.get('t'),'now hs',n.get('hs'),n.get('t'),n.get('mla'),n.get('mlh'),N.get(gid,[0,0])[:3])
