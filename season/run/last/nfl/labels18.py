"""Dec 18: raw rule keys in write-ups -> meta rule labels (brief: never raw rule keys); 'trade to None' -> move to IR."""
import json, glob, re
m = json.load(open('/tmp/hub/meta/nfl.json')); LB = {r['key']: r.get('label') for r in m['rules']}
R = []
for k in sorted(LB, key=len, reverse=True):
    if '·' in k: continue
    R.append((f"The {k.replace('_', ' ')} rule's", f"The {LB[k]} rule's"))
R += [("The Model only · Total rule's", f"The {LB['MODEL_ONLY_TOTAL']} rule's"), ("The Model only · Spread rule's", f"The {LB['MODEL_ONLY_SPREAD']} rule's"),
      ("The Model only · Moneyline rule's", f"The {LB['MODEL_ONLY_MONEYLINE']} rule's"), ("The Rest edge spread rule's", f"The {LB['NFL_REST_SP']} rule's"),
      ("The Division underdog spread rule's", f"The {LB['NFL_DIV_DOG']} rule's")]
n = 0
for f in glob.glob('out/games/*.json') + glob.glob('out/preview/*.json'):
    s = open(f).read(); s0 = s
    for a, b in R: s = s.replace(a, b)
    s = re.sub(r'led by the ([^,]*?) trade to None', r'led by the \1 move to IR', s)
    s = s.replace('(FG Spread Lead 3+, spread)', '(FG Spread Lead 3+)')
    if s != s0: open(f, 'w').write(s); n += 1
print('files fixed', n)
