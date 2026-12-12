import json, os, sys
# Usage (main chat, from the repo root): python3 season/run/ledadd.py <tag e.g. dec12> [sports]
# Merges every sport subagent's ledger folder (/home/claude/season/<sport>/<tag>/ledger) into the repo ledger.
TAG = sys.argv[1]
SPORTS = sys.argv[2].split(',') if len(sys.argv) > 2 else ['nba','nhl','ncaam','nfl','fbs']
sys.path.insert(0, 'season'); import ledger as L
from collections import defaultdict
tot = defaultdict(int); miss = 0
for s in SPORTS:
    base = f"/home/claude/season/{s}/{TAG}/ledger"
    if not os.path.exists(f'{base}/ledger_versions.json'): print('no ledger for', s); continue
    V = json.load(open(f'{base}/ledger_versions.json'))
    by = defaultdict(list)
    for e in V: by[e['collection']].append(e)
    for coll, es in by.items():
        docs = L.read_coll(coll)
        for e in es:
            f = f"{base}/{coll.replace('/','__')}/{e['doc_id']}.json"
            if not os.path.exists(f): miss += 1; print('missing', f); continue
            x = json.load(open(f))
            if isinstance(x, dict) and 'data' in x and isinstance(x['data'], dict) and ('id' in x or 'doc_id' in x): x = x['data']
            fields = {k: v for k, v in x.items() if k not in ('_id', '_v')}
            old = docs.get(e['doc_id'])
            if e.get('merge') and old: fields = dict({k: v for k, v in old.items() if k not in ('_id', '_v')}, **fields)
            v = e.get('version')
            if v is None:
                fields['pending_hub'] = True
                v = old.get('_v') if old else None
            else:
                fields.pop('pending_hub', None)
            docs[e['doc_id']] = dict(fields, _id=e['doc_id'], _v=v); tot[(s, coll, e.get('version') is None)] += 1
        L.write_coll(coll, docs)
        m = L.load_manifest(); m['collections'][coll] = len(docs); L.save_manifest(m)
for k, v in sorted(tot.items()): print(k, v)
print('missing files', miss)
