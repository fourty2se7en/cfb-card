import json,gzip
D='/home/claude/cfb-card/season/data/espn/ncaam/2026-12-11/'
s=json.load(gzip.open(D+'standings.json.gz')); r=json.load(gzip.open(D+'rankings.json.gz'))
ap=r['rankings'][0]; G=[]
rows=[]
for x in ap['ranks']:
    t=x['team']; rows.append(dict(team=f"{t.get('location')} {t.get('name')}".strip(),code=t.get('abbreviation'),values={'Rank':x['current'],'Record':x.get('recordSummary',''),'Prev':x.get('previous'),'Pts':int(x.get('points') or 0)},mark=None))
G.append(dict(name=ap.get('headline') or 'AP Top 25',kind='league',columns=['Rank','Record','Prev','Pts'],rows=rows))
for c in s.get('children',[]):
    rows=[]
    for e in c['standings']['entries']:
        st={}; 
        for q in e['stats']:
            k=q.get('name') or q.get('type')
            if k not in st: st[k]=q.get('displayValue')
        ov=[q for q in e['stats'] if q.get('name')=='overall' or q.get('type')=='total']
        conf=[q.get('displayValue') for q in e['stats'] if q.get('name') in ('vs. Conf.',) or q.get('type')=='vsconf']
        t=e['team']
        rows.append(dict(team=t.get('displayName'),code=t.get('abbreviation'),values={'Overall':st.get('overall'),'Conf':conf[0] if conf else None,'Streak':st.get('streak'),'PPG':st.get('avgPointsFor'),'Opp PPG':st.get('avgPointsAgainst')},mark=None))
    G.append(dict(name=c.get('name'),kind='conference',columns=['Overall','Conf','Streak','PPG','Opp PPG'],rows=rows))
doc=dict(sport='ncaam',updated='2026-12-11',title_label=None,groups=G,source='ESPN standings and AP poll (repo pull Dec 11)')
json.dump(doc,open('/home/claude/season/ncaam/dec11/vhub/standings/ncaam.json','w'),ensure_ascii=False)
print(len(G),sum(len(g['rows']) for g in G),G[1]['rows'][0])
