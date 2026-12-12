"""Nov 25 validate fix: rebuild lineups and units for every Week 12 game with the patched lineups.py (DB/HB snap positions mapped,
rating fallback), add GB-LA prop players as rotation rows, write full docs from /tmp/hub plus the fix to fix/sports__nfl__games."""
import sys, json, glob, os
W = '/home/claude/season/nfl/nov25'; os.chdir(W); sys.path.insert(0, W)
sys.argv = ['build_preview.py', W + '/hub', '']; os.environ['PICK_AS_OF'] = '2026-11-25'
src = open('build_preview.py').read().split('\nPRE, GONE = {}, []')[0]
ns = {'__file__': W + '/build_preview.py', '__name__': 'bp'}
exec(compile(src, 'build_preview.py', 'exec'), ns)
INJ, QBX, INJR, TRX, LU = ns['INJ'], ns['QBX'], ns['INJR'], ns['TRX'], ns['LU']
LIN, UN = {}, {}
def team(t):
    if t not in LIN:
        qo = INJ.get(t, {}).get('starter') if INJ.get(t, {}).get('qb1_out') else (QBX[t]['name'] if t in QBX else (INJ[t]['qb1'] if t in INJ else None))
        LIN[t], UN[t] = LU.build(t, qo, INJR.get(t), [m for m in TRX if m['team'] == t])
    return [dict(r) for r in LIN[t]], json.loads(json.dumps(UN[t]))
def rot(player, pos, t, why):
    r = LU.lookup(player, pos)
    if r is not None and r.rating == r.rating: rt, (st, wk), note = int(r.rating), LU.tags(r), None
    else: rt, st, wk, note = LU.fallback(player, pos, t)
    row = dict(player=player, pos=pos, role='rotation', starter=False, status='Active', rating=rt, strengths=st, weaknesses=wk,
               note=(why + ('; ' + note if note else '')), source='nflverse snap counts and player stats; prop on the card')
    return row
out = []
for f in sorted(glob.glob('/tmp/hub/sports/nfl/games/2026-11-2[5-9]_*.json')) + sorted(glob.glob('/tmp/hub/sports/nfl/games/2026-11-30_*.json')):
    gid = os.path.basename(f)[:-5]; d = json.load(open(f)); d.pop('_v', None); d.pop('__id', None)
    a, h = gid.split('_')[1].split('-')
    la, ua = team(a); lh, uh = team(h)
    old = d.get('lineups') or {}
    if gid == '2026-11-25_GB-LA':
        names = {x['player'] for x in la + lh}
        if 'MarShawn Lloyd' not in names: la.append(rot('MarShawn Lloyd', 'RB', 'GB', 'Rotation back behind Josh Jacobs (finger, Questionable); about a quarter to a third of the snaps'))
        if 'Davis Allen' not in names: lh.append(rot('Davis Allen', 'TE', 'LA', 'Rotation tight end in the Rams two TE sets with Terrance Ferguson on IR'))
    d['lineups'] = {'away': la, 'home': lh}; d['units'] = {'away': ua, 'home': uh}
    for s, L in (('away', la), ('home', lh)):
        st = [x for x in L if x.get('starter', True)]
        print(gid, s, len(st), 'unrated', [x['player'] for x in st if x.get('rating') is None], 'outs no backup', [x['player'] for x in st if x['status'] in ('Out', 'Doubtful', 'IR') and not x.get('backup')])
    json.dump(d, open(f'fix/sports__nfl__games/{gid}.json', 'w'), ensure_ascii=False); out.append(gid)
print(len(out), 'written')
