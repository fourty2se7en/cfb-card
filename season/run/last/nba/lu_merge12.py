import json,glob,os
Q={'Draymond Green':'Neck: day to day (ESPN injury report Dec 12)',"De'Anthony Melton":'Back: day to day (ESPN injury report Dec 12)','Charles Bassey':'Quadriceps: day to day (ESPN injury report Dec 12)',
   'Meleek Thomas':'Illness: day to day (ESPN injury report Dec 12)','OG Anunoby':'Hamstring: day to day, last played Dec 2 (ESPN injury report Dec 12)','Pelle Larsson':'Ankle: day to day (ESPN injury report Dec 12)',
   'Jusuf Nurkic':'Illness: day to day (ESPN injury report Dec 12)','Luke Kennard':'Back: day to day (ESPN injury report Dec 12)','Joan Beringer':'Knee: day to day (ESPN injury report Dec 12)',
   'Gary Trent Jr.':'Groin: day to day (ESPN injury report Dec 12)','Craig Porter Jr.':'Illness: day to day (ESPN injury report Dec 12)'}
n=0
for f in glob.glob('/home/claude/season/nba/dec12/lu12/nba/*.json'):
    gid=os.path.basename(f)[:-5]; lu=json.load(open(f))
    p=f'/home/claude/season/nba/dec12/run/final/sports_nba_games__{gid}.json'
    if not os.path.exists(p): continue
    for side in ('away','home'):
        for x in lu['lineups'][side]:
            if x['player'] in Q and x.get('status') not in ('Out',): x['status']='Questionable'; x['note']=Q[x['player']]
    d=json.load(open(p)); g=d.get('data',d); g['lineups']=lu['lineups']; g['lineups_source']=lu.get('lineups_source')
    if 'units' in lu: g['units']=lu['units']
    json.dump(d,open(p,'w'),indent=1); n+=1
print('lineups merged',n)
