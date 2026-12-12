import json,glob,sys
# compact would-be docs from s22b/<ph>_ops.json, time fix by game
TF={'2026-11-22_PIT-PHI':'11:00 AM','2026-11-22_JAX-NYG':'2:25 PM'}
ph=sys.argv[1]; ops=json.load(open(f's22b/{ph}_ops.json'))
out=[]
for o in ops:
    d=o['data']
    if '/games/' in o['path'] or not d.get('shadow'): continue
    gid=d['game_id']
    if gid in TF: d['time']=TF[gid]
    if d['market']=='Prop':
        k=['date','game','game_id','away','home','team','opp','player','stat','side','market','line','price','time','result','final','pick','proj','hit_pct','needed_pct','edge','hit5','avg5','season_avg','rule','rule_label','tier','tier_basis','shadow','grade','conflict','summary','issued','sport','line_source']
        n={x:d[x] for x in k if x in d}
        if d.get('matchup'): n['matchup']={'vs':d['matchup'].get('vs'),'effect':d['matchup'].get('effect')}
        if d.get('rule_record'): n['rule_record']={x:d['rule_record'].get(x) for x in ('tier','record','status')}
    else:
        k=['sport','game_id','date','time','week','game','away','home','market','pick','price','line','tier','tier_basis','rule','rule_label','shadow','conflict','summary','model','result','final','issued','team','line_source','change']
        n={x:d[x] for x in k if x in d}
        n['reasons']=[{'label':r['label'],'detail':r.get('detail'),'points':r.get('points'),'market':r.get('market')} for r in d.get('reasons',[]) if r.get('points')]
        n['against']=[{'label':r['label'],'detail':r.get('detail'),'points':r.get('points'),'market':r.get('market')} for r in d.get('against',[]) if r.get('points')]
        n['experts_note']='Expert picks for this game are on the game doc.'
        if d.get('rule_record'): n['rule_record']=d['rule_record']
    out.append({'op':o['op'],'path':o['path'],'data':n,**({'ifVersion':o['ifVersion']} if 'ifVersion' in o else {})})
json.dump(out,open(f's22b/{ph}_wb.json','w'),ensure_ascii=False)
print(len(out),len(json.dumps(out,ensure_ascii=False,separators=(',',':'))))
