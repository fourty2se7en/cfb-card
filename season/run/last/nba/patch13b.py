import json,glob
F='/home/claude/season/nba/dec13/run/final/'
TX=json.load(open('/home/claude/season/nba/dec13/w/tx13.json'))
for f in glob.glob(F+'sports_nba_games__2026-12-13_*.json'):
    d=json.load(open(f)); g=d.get('data',d); key=f.split('_')[-1][:-5]
    if key in TX:
        g['transactions']=TX[key]; ns=g.setdefault('notes',[])
        for t in TX[key]:
            line=f"{t['team']}: {t['player']} {t['move'].lower()} {t['date']}. {t['impact']}"
            if line not in ns: ns.append(line)
    json.dump(d,open(f,'w'),indent=1)
FOR=("The total fell from 222.5 to 221.5 since the open (Action Network book 30 opened 223.5) and our model sits below the opener at 217.2, so the market moved toward our number. "
     "Action Network's sharp report shows Sharp Action and Big Money on the Under while 81% of the tickets are on the Over. "
     "The model gives the Under 62% at -110 against 52% needed. Oklahoma City is still without Jalen Williams, Chet Holmgren and Cason Wallace (out since Oct 25) and Toronto without Kawhi Leonard, and both teams come in on two days of rest. "
     "Experts: Wags Wins (Action Network) is on Under 224.5.")
AG=("81% of the tickets and 55% of the money are on the Over. Toronto's Collin Murray-Boyles (shin) is questionable, and Toronto scored 130 at Milwaukee in its last game.")
n=0
for f in glob.glob(F+'sports_nba_picks__2026-12-13_TOR-OKC_total_*.json')+glob.glob(F+'sports_nba_games__2026-12-13_TOR-OKC.json'):
    d=json.load(open(f)); x=d.get('data',d)
    if 'picks' in x:
        v=x['picks'].get('total') or {}
        if v.get('pick')=='Under 222.5': v['summary']={'for':FOR,'against':AG}; n+=1
    elif x.get('rule')=='NBA_TOT_MOVE': x['summary']={'for':FOR,'against':AG}; n+=1
    json.dump(d,open(f,'w'),indent=1)
print('card write up',n)
