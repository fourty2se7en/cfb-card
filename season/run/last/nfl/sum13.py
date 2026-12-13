"""Dec 13 hand fixes to card pick write-ups (game day news from the ESPN feed, Saturday Dec 12), applied to pick docs and game doc picks."""
import json, glob, re
S = {
'2026-12-13_HOU-WAS_side_MODEL_ONLY_SPREAD': {
  'for': "Our model projects Houston 22.9, Washington 21.5, Houston by 1.4 against the Washington +3 spread, so Washington covers in our numbers. Houston plays without both starting tackles: Trent Brown (finger) and Aireontae Ersery (groin) were ruled out (ESPN feed, Dec 12). Jayden Daniels was a full participant Thursday and starts. Only 18% of the moneyline tickets are on Washington, so the public is on Houston. Washington is 5-6-1 (3-2 in the last five), scoring 22.1 and allowing 23.9 per game.",
  'against': "Washington lost receiver Antonio Williams on Nov 30 (meniscus surgery), so Van Jefferson starts in his place (-0.4 points for Washington in our numbers). Sharp action on the spread report sits on Houston, and Houston is 24.6 points scored, 21.5 allowed per game."},
}
ADD = {
'2026-12-13_TEN-DET_side_dog_spread': ('for', " Detroit placed right tackle Penei Sewell on IR Saturday and Jahmyr Gibbs (ankle) is unlikely to play (Ian Rapoport, NFL Network, Dec 12), which thins the Detroit offense that has to win by 10."),
'2026-12-13_CHI-MIA_side_dog_spread': ('for', " Chicago expects to be without running back D'Andre Swift (knee; Adam Schefter, ESPN, Dec 12), and the line already moved 11.5 points from the lookahead, so 17 asks a lot of a Chicago offense playing in 16 mph wind."),
'2026-12-13_CHI-MIA_total_total_one_sided': ('for', " Chicago expects to be without running back D'Andre Swift (Adam Schefter, ESPN, Dec 12) and Miami starts Kyle McCord with Malik Willis still on IR."),
'2026-12-13_LA-SF_side_dog_spread': ('for', " Myles Garrett (hamstring, knee) is expected to play for the Rams (Tom Pelissero, Dec 12)."),
'2026-12-13_LAC-LV_side_dog_spread': ('against', " Brock Bowers (ankle) is expected to return for Las Vegas (Tom Pelissero, Dec 12)."),
}
def gram(s):
    s = re.sub(r"\b(Rams|Chargers|Jets|Giants|Titans|Lions|Bears)'s\b", r"\1'", s)
    s = re.sub(r"\b(The|the) (Rams|Chargers|Jets|Giants) covers\b", r"\1 \2 cover", s)
    s = s.replace('meets a the Jets', 'meets a Jets').replace(', The Rams losing', ', the Rams losing').replace(', The Chargers by', ', the Chargers by')
    s = re.sub(r'\b1 named experts', '1 named expert', s)
    sents = s.split('. '); out = []
    for x in sents:
        if x not in out: out.append(x)
    return '. '.join(out)
for f in glob.glob('out/picks/2026-12-13_*.json'):
    i = f.split('/')[-1][:-5]; d = json.load(open(f)); sm = d.get('summary') or {}
    if i in S: sm.update(S[i])
    if i in ADD: k, t = ADD[i]; sm[k] = (sm.get(k, '').rstrip() + t)
    for k in ('for', 'against'):
        if sm.get(k): sm[k] = gram(sm[k])
    d['summary'] = sm; json.dump(d, open(f, 'w'), ensure_ascii=False)
for f in glob.glob('out/games/2026-12-13_*.json'):
    g = json.load(open(f))
    for m in ('side', 'total'):
        x = g['picks'].get(m) or {}
        if x.get('doc_id'):
            try: x['summary'] = json.load(open(f"out/picks/{x['doc_id']}.json"))['summary']
            except FileNotFoundError: pass
    json.dump(g, open(f, 'w'), ensure_ascii=False)
print('patched')
