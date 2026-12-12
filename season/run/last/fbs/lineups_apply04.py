import json,glob
from pathlib import Path
for f in glob.glob('lu_out/*.json'):
    d=json.load(open(f)); gid=Path(f).stem
    cur=json.load(open(f'out/games/{gid}.json'))
    old=json.load(open(f'/tmp/hub/sports/fbs/games/{gid}.json')); old=old.get('data',old)
    L=d['lineups']; U=d['units']
    if gid=='2026-12-04_SanDiegoState-BoiseState':
        L['away']=old['lineups']['away']; U['away']=old['units']['away']
        cur['lineups_note']=(d.get('lineups_note') or '')+' San Diego State lineup carried from the Dec 2 game doc (the usage script finds only 17 starters).'
    else: cur['lineups_note']=d.get('lineups_note')
    for s in ('away','home'):
        for x in L[s]:
            if x['player']=="Toa Fa'avae": x['status']='Backup (benched for Luke Moga)'
            if x['player']=='Nathan Hayes': x['status']='Unknown (did not play Nov 27; no report)'
            if x['player']=='Tayven Jackson': x['status']='Questionable (collarbone, reported broken Nov 14; Pickswise says likely back)'
    cur['lineups']=L; cur['units']=U
    json.dump(cur,open(f'out/games/{gid}.json','w'),ensure_ascii=False,indent=1)
print('lineups ok')
