import json,sys
ops=json.load(open('/home/claude/season/nfl/nov21/tools/ops.json'))
a,b=int(sys.argv[1]),int(sys.argv[2])
print(json.dumps(ops[a:b],ensure_ascii=False,separators=(',',':')))
