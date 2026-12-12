# print ops a..b; each doc as diff against the previous printed doc of the same game+market group when shared keys are equal
import json,sys
ops=json.load(open('/home/claude/season/nfl/nov21/tools/ops.json'))
a,b=int(sys.argv[1]),int(sys.argv[2]); base={}
for i in range(a,b):
    o=ops[i]; d=o['data']; key=(d.get('game_id'), 'T' if d.get('market')=='Total' else 'S')
    if o['op']=='set' and key in base:
        bi,bd=base[key]; diff={k:v for k,v in d.items() if bd.get(k)!=v}; miss=[k for k in bd if k not in d]
        print(f'#{i} {o["path"]} SAME AS #{bi} EXCEPT', json.dumps(diff,ensure_ascii=False,separators=(",",":")), 'DROP', miss, 'KEYORDER_IGNORED')
    else:
        print(f'#{i}', json.dumps(o,ensure_ascii=False,separators=(",",":")))
        if o['op']=='set': base[key]=(i,d)
