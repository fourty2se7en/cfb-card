import json,glob,re
INJ={}
for ln in open('/home/claude/season/nba/nov22/injuries_raw.txt').read().splitlines()[1:]:
    t,r=ln.split(': ',1)
    INJ[t]=[m.group(1) for it in r.split('; ') for m in [re.match(r'(.+?) Out \(',it)] if m]
for f in glob.glob('final/sports_nba_games__*.json'):
    g=json.load(open(f))
    L=g['lines']; L['book']='The Odds API median of books'; L['line_source']='The Odds API median of books'; L['read_at']='8:52 AM (latest), 7:13 AM (open)'
    L['openers']=L.get('openers','').replace('DraftKings','The Odds API open')
    g['moves']=[m.replace(' at texas222','').replace('DraftKings','The Odds API') for m in g.get('moves',[])]
    g['source_read']='Read Nov 21: The Odds API median of books (open 7:13 AM, latest 8:52 AM), Action Network splits 9:05 AM, sharp report and experts 9:15 AM (Chrome), ESPN injury report, standings and box scores (GitHub pull)'
    for a in g['model'].get('adjustments',[]): a['out']=INJ.get(a['team'],[])
    src=None
    for side in ('away','home'):
        for p in g.get('lineups',{}).get(side,[]):
            src=p.pop('source',src)
    g['lineups_source']=src
    json.dump(g,open(f,'w'),indent=1)
for f in glob.glob('final/sports_nba_picks__*.json'):
    d=json.load(open(f)); d['line_source']='The Odds API median of books'; json.dump(d,open(f,'w'),indent=1)
print('ok')
