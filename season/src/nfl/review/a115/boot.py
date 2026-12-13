"""Paired bootstrap (games resampled) of the out-of-sample change vs current, QB1 out games, weeks 10-14."""
import json, random, sys
exec(open('/home/claude/season/nfl/a115/evaluate.py').read().split("SETS =")[0])
rows = [r for r in R if r['week'] >= 10 and r['flags'] and r['fin_a'] is not None]
def errs(w):
    out = []
    for r in rows:
        ms, mt = numbers(r, w); am = r['fin_h']-r['fin_a']; at = r['fin_h']+r['fin_a']
        out.append((abs(am-ms), abs(at-mt)))
    return out
cur = errs(VARIANTS['current (full 3.0)'])
random.seed(115)
for v in ('fade after 2 starts', 'fade after 3 starts', 'fade after 4 starts', 'no QB adjustment'):
    e = errs(VARIANTS[v]); d = [(a[0]-b[0], a[1]-b[1]) for a, b in zip(e, cur)]
    bm, bt = [], []
    for _ in range(5000):
        s = [random.choice(d) for _ in d]; bm.append(sum(x[0] for x in s)/len(s)); bt.append(sum(x[1] for x in s)/len(s))
    bm.sort(); bt.sort()
    print(f"{v}: margin MAE change {sum(x[0] for x in d)/len(d):+.2f} (90% {bm[250]:+.2f} to {bm[4750]:+.2f}); total MAE change {sum(x[1] for x in d)/len(d):+.2f} (90% {bt[250]:+.2f} to {bt[4750]:+.2f}); games changed {sum(1 for x in d if x!=(0,0))}")
