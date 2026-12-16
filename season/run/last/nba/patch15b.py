import json,glob
F='/home/claude/season/nba/dec15/run/final/'
TX=json.load(open('/home/claude/season/nba/dec15/w/tx15.json'))
for f in glob.glob(F+'sports_nba_games__2026-12-15_*.json'):
    d=json.load(open(f)); g=d.get('data',d); key=f.split('_')[-1][:-5]
    if key in TX:
        g['transactions']=TX[key]; ns=g.setdefault('notes',[])
        for t in TX[key]:
            line=f"{t['team']}: {t['player']} {t['move'].lower()} {t['date']}. {t['impact']}"
            if line not in ns: ns.append(line)
    json.dump(d,open(f,'w'),indent=1)
print('transactions patched')
