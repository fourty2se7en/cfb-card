"""Dec 4: vhub for season/experts/experts.py (preview): meta, out/games, Action Network expert docs from experts_raw.txt,
preview docs as picks; plus a local odds now file (Odds API median of books, 1:30 PM Dec 5) so FG Expert Consensus can price its picks."""
import json, glob, os, re, shutil, gzip, csv
W = '/home/claude/season/nfl/dec13'; os.chdir(W)
V = 'vhub'; shutil.rmtree(V, ignore_errors=True)
for d in ('meta', 'sports/nfl/games', 'sports/nfl/experts', 'sports/nfl/picks'): os.makedirs(f'{V}/{d}', exist_ok=True)
shutil.copy('hub/meta/nfl.json', f'{V}/meta/nfl.json')
G = {}
for f in glob.glob('out/games/*.json'):
    g = json.load(open(f)); gid = os.path.basename(f)[:-5]; G[gid] = g; shutil.copy(f, f'{V}/sports/nfl/games/')
for f in glob.glob('out/preview/*.json'):
    d = json.load(open(f)); shutil.copy(f, f"{V}/sports/nfl/picks/{d['game_date']}_{os.path.basename(f)}")
NN = {'jets':'NYJ','raiders':'LV','ravens':'BAL','colts':'IND','titans':'TEN','cowboys':'DAL','buccaneers':'TB','lions':'DET','cardinals':'ARI','dolphins':'MIA','bills':'BUF','panthers':'CAR','saints':'NO','bears':'CHI',
      'steelers':'PIT','eagles':'PHI','chargers':'LAC','jaguars':'JAX','giants':'NYG','broncos':'DEN','vikings':'MIN','49ers':'SF','bengals':'CIN','commanders':'WAS',
      'falcons':'ATL','packers':'GB','browns':'CLE','patriots':'NE','texans':'HOU','seahawks':'SEA','chiefs':'KC','rams':'LA'}
code2gid = {}
for gid in G: a, h = gid.split('_')[1].split('-'); code2gid[(a, h)] = gid
n = 0
for ln in open('experts_raw.txt'):
    if ln.startswith('#') or '|' not in ln: continue
    slug, name, wlp, pk = ln.strip().split('|')
    a, h = (NN[x] for x in slug.split('-')); gid = code2gid.get((a, h))
    if not gid: continue
    m = re.match(r'^(Over|Under) ([\d.]+) ?([-+]\d+)$', pk)
    if m: mk, side, line, price, pick = 'Total', m[1], float(m[2]), int(m[3]), f'{m[1]} {m[2]} ({m[3]})'
    else:
        m = re.match(r'^([A-Z]{2,3}) ([-+][\d.]+)([-+]\d{3,4})$', pk)
        if m: mk, side, line, price, pick = 'Spread', m[1], float(m[2]), int(m[3]), f'{m[1]} {m[2]} ({m[3]})'
        else:
            m = re.match(r'^([A-Z]{2,3}) ([-+]\d{3,4})$', pk); mk, side, line, price, pick = 'Moneyline', m[1], None, int(m[2]), f'{m[1]} ML ({m[2]})'
    rec = wlp
    doc = dict(date=gid[:10], game=f'{a} @ {h}', game_id=gid, market=mk, name=name, pick=pick, platform='Action Network', source='Action Network', price=price, line=line,
               side=side, pulled_at='2026-12-13 ~8:20 AM Phoenix', record=f'{rec} last 30 days', result='pending', sport='nfl',
               list_url=f'https://www.actionnetwork.com/nfl-game/{slug}', preview=True)
    json.dump(doc, open(f"{V}/sports/nfl/experts/{gid}_{name.replace(' ', '')}_{mk}.json", 'w'), ensure_ascii=False); n += 1
print('AN expert docs', n)
# local odds now file from the Odds API median lines the run used (dk_today.txt NOW columns)
DK = {r.split()[1]: r.split() for r in open('dk_today.txt').read().splitlines()[1].split(';')}
for D in ('2026-12-13', '2026-12-14'):
    os.makedirs(f'lo/odds/data/nfl/{D}', exist_ok=True)
    with gzip.open(f'lo/odds/data/nfl/{D}/now_oa1455.csv.gz', 'wt', newline='') as fh:
        w = csv.writer(fh); w.writerow(['away', 'home', 'market', 'outcome', 'point', 'price'])
        for gid, g in G.items():
            if gid[:10] != D: continue
            a, h = gid.split('_')[1].split('-'); r = DK[f'{a}@{h}']; an, hn = g['away']['name'], g['home']['name']; hs = float(r[3])
            w.writerow([an, hn, 'spreads', hn, hs, r[11]]); w.writerow([an, hn, 'spreads', an, -hs, r[10]])
            w.writerow([an, hn, 'totals', 'Over', r[5], r[12]]); w.writerow([an, hn, 'totals', 'Under', r[5], r[13]])
print('local odds files written')

# other sources (CBS Sports, Covers, VSiN) carried from the Dec 11 Chrome reads (hub ledger experts docs, same Week 14 picks)
os.makedirs('experts_raw', exist_ok=True)
SRCK = {'CBS Sports': 'CBS', 'Covers': 'COVERS', 'VSiN': 'VSIN'}
L = []
for f in sorted(glob.glob('hub/sports/nfl/experts/2026-12-1[34]_*.json')):
    e = json.load(open(f))
    if e.get('platform') not in SRCK or e['game_id'] not in G: continue
    g = G[e['game_id']]
    L.append('|'.join([SRCK[e['platform']], f"{g['away']['name']} @ {g['home']['name']}", e['market'], e['pick'], e['name'], e.get('url') or '', e.get('record') or '']))
open('experts_raw/lines_other.txt', 'w').write('\n'.join(L) + '\n'); print('other-source lines', len(L))
