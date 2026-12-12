set -e
cd /home/claude/season/fbs/dec07
rm -rf out/games out/preview out/picks
python3 build07.py
python3 merge07.py
python3 - <<'P'
import json
a=json.load(open('lu_out7/2026-12-12_Navy-Army.json')); g=json.load(open('out/games/2026-12-12_Navy-Army.json'))
for k in ('lineups','units','lineups_note'):
    if k in a: g[k]=a[k]
g['experts_note']='Experts Dec 7 ~11:52 AM Phoenix: Action Network 1 pick (Jeremiah Rose Under 40.5, 0.4u). Covers: no matchup picks pages. CBS, VSiN, ESPN: no week 15 picks posted five days out (Dec 6 check). FG Expert Consensus needs two sources: no fit.'
json.dump(g,open('out/games/2026-12-12_Navy-Army.json','w'),ensure_ascii=False,indent=1)
P
