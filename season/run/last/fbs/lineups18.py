"""Dec 16: merge lu_out lineups into out/games and mark the portal and opt out statuses found by web search (merge18.py INJ)."""
import json, glob, importlib.util
from pathlib import Path
W = Path('/home/claude/season/fbs/dec18')
spec = importlib.util.spec_from_file_location('m', W / 'merge18.py')
INJ = {}
src = (W / 'merge18.py').read_text()
ns = {}; exec(src.split('def money')[0].replace("S = json.load(open(W / 'slate_fbs.json'))", ''), ns)
for f in glob.glob(str(W / 'lu_out/*.json')):
    L = json.load(open(f)); gid = Path(f).stem; g = json.load(open(W / 'out/games' / f'{gid}.json'))
    st = {i['player']: i for i in (ns['INJ'] if gid.endswith('Indiana-BYU') else [])}
    for s in ('away', 'home'):
        for x in L['lineups'][s]:
            if x['player'] in st:
                i = st[x['player']]; x['status'] = i['status'].title(); x['note'] = i['missed']; print('marked', x['player'], x['status'])
    for k in ('lineups', 'units', 'lineups_note'):
        if k in L: g[k] = L[k]
    json.dump(g, open(W / 'out/games' / f'{gid}.json', 'w'), ensure_ascii=False, indent=1)
