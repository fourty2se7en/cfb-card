"""Dec 2: put the 'Our model projects A x, H y ...' sentence in Why or Against by what it supports (writeups.py misreads
'losing by' and 'falls short' phrasing), and replace stale Darnold text."""
import json, glob, re, sys
SPL = re.compile(r'(?<=[.!?])\s+(?=[A-Z])')
NM = {'KC':'Kansas City','LA':'the Rams','DET':'Detroit','ATL':'Atlanta','JAX':'Jacksonville','CHI':'Chicago','CIN':'Cincinnati','CLE':'Cleveland','WAS':'Washington','TEN':'Tennessee','GB':'Green Bay','NO':'New Orleans','SF':'San Francisco','NYG':'the Giants','MIA':'Miami','DEN':'Denver','PHI':'Philadelphia','ARI':'Arizona','BUF':'Buffalo','NE':'New England','HOU':'Houston','PIT':'Pittsburgh','DAL':'Dallas','SEA':'Seattle','LAC':'the Chargers','TB':'Tampa Bay','CAR':'Carolina','MIN':'Minnesota'}
DARN = "Seattle's starter Sam Darnold is not confirmed for this game (hamstring); our numbers still use him."
DARN2 = "Sam Darnold stays Seattle's starter (Mike Macdonald, Nov 30); backup Drew Lock went on IR Dec 1, so Jalen Milroe is QB2."
n = 0
for f in sys.argv[1:]:
    d = json.load(open(f)); s = d.get('summary') or {}
    if not s: continue
    fo, ag = SPL.split(s.get('for') or ''), SPL.split(s.get('against') or '')
    fo = [x for x in fo if x]; ag = [x for x in ag if x]
    ch = False
    for L in (fo, ag):
        for i, x in enumerate(L):
            if x.startswith("Seattle's starter Sam Darnold is not confirmed"): L[i] = DARN2; ch = True
    if d['market'] in ('Spread', 'Moneyline'):
        team = d['pick'].split()[0]
        for src, dst, want in ((fo, ag, False), (ag, fo, True)):
            for x in list(src):
                m = re.match(r'Our model projects (.+?) ([\d.]+), (.+?) ([\d.]+)', x)
                if not m: continue
                pa, ph = float(m[2]), float(m[4]); away, home = d['away'], d['home']
                margin = (pa - ph) if team == away else (ph - pa)   # pick team margin
                if d['market'] == 'Spread': sup = margin + float(d['line']) > 0
                else: sup = margin > 0
                if sup == want: src.remove(x); dst.append(x) if want is False else dst.insert(0, x); ch = True
    if ch:
        d['summary'] = {'for': ' '.join(fo), 'against': ' '.join(ag) or 'Nothing notable.'}
        json.dump(d, open(f, 'w'), ensure_ascii=False); n += 1
print('fixed', n)
