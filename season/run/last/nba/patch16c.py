"""Dec 16: rule labels from meta everywhere (game doc picks.*.rule_label, pick doc rule_record.rule), never the short legacy names."""
import json,glob
M=json.load(open('/home/claude/season/nba/dec16/w/meta_post16.json')); M=M.get('data',M); LBL={r['key']:r.get('label') or r['key'] for r in M['rules']}
F='/home/claude/season/nba/dec16/run/final/'; n=0
def key_of(did):
    for k in sorted(LBL,key=len,reverse=True):
        if did.endswith('_'+k): return k
for f in glob.glob(F+'sports_nba_picks__*.json'):
    d=json.load(open(f)); x=d.get('data',d); k=x.get('rule') or key_of(f.split('__')[1][:-5])
    if k in LBL:
        x['rule_label']=LBL[k]
        if isinstance(x.get('rule_record'),dict): x['rule_record']['rule']=LBL[k]
        n+=1
    json.dump(d,open(f,'w'),indent=1)
for f in glob.glob(F+'sports_nba_games__*.json'):
    d=json.load(open(f)); g=d.get('data',d)
    for slot,v in (g.get('picks') or {}).items():
        if isinstance(v,dict) and v.get('pick'):
            k=v.get('rule') or key_of(str(v.get('doc_id','')))
            if k in LBL: v['rule_label']=LBL[k]; v['rule']=k; n+=1
    json.dump(d,open(f,'w'),indent=1)
print('labels fixed',n)
