import json,sys
L=json.load(open(sys.argv[1])); mx=int(sys.argv[3]); pre=sys.argv[2]
out,cur,sz=[],[],0
for o in L:
    n=len(json.dumps(o,ensure_ascii=False,separators=(',',':')))
    if cur and (sz+n>mx or len(cur)>=50): out.append(cur);cur,sz=[],0
    cur.append(o);sz+=n
if cur: out.append(cur)
for i,c in enumerate(out): json.dump(c,open(f'{pre}_{i+1:02d}.json','w'),ensure_ascii=False,separators=(',',':')); print(f'{pre}_{i+1:02d}',len(c))
