cd /home/claude/season/nfl/nov30
rm -rf vhub; cp -r hub vhub
python3 - <<'P'
import json,os
W='/home/claude/season/nfl/nov30'
for o in json.load(open(W+'/out/hub_ops.json')):
    p=W+'/vhub/'+o['path']+'.json'; os.makedirs(os.path.dirname(p),exist_ok=True); json.dump(o['data'],open(p,'w'))
for c,i,d in json.load(open(W+'/out/ledger_only.json')):
    p=f'{W}/vhub/{c}/{i}.json'; os.makedirs(os.path.dirname(p),exist_ok=True); json.dump(d,open(p,'w'))
P
python3 /home/claude/cfb-card/season/src/hub/validate.py vhub 2026-11-30 > /tmp/n30_val.log 2>&1
python3 /home/claude/cfb-card/season/src/hub/validate.py hub 2026-11-30 > /tmp/n30_val0.log 2>&1
echo new: $(grep -c "^FAIL nfl" /tmp/n30_val.log) base: $(grep -c "^FAIL nfl" /tmp/n30_val0.log)
