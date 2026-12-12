import json, glob, re
from pathlib import Path
W = Path('/home/claude/season/fbs/nov28')
OPN = json.load(open(W / 'r/opens_used.json'))
OV = {
 ('2026-11-28_Michigan-OhioState', 'total'): "The total moved from 41 (DraftKings first open on ESPN) to 36.5 at DraftKings. Ohio State is on true freshman Luke Fahey: Julian Sayin hurt his throwing shoulder at Indiana on Oct 17 and Ryan Day said he would miss several weeks (TSN, Oct 17); Fahey has led the passing since (ESPN box scores). No new injury news this week was found in a web search, so the move looks market driven on top of a low scoring matchup with a backup quarterback.",
 ('2026-11-28_SouthCarolina-Clemson', 'spread'): "The spread moved from Clemson -3 (Action Network book 30 open, likely stale; DraftKings first open on ESPN was Clemson +5.5) to Clemson +6.5. Clemson lost quarterback Tait Reynolds for the season to a torn meniscus on Nov 14, and Christopher Vizzina was in concussion protocol after the same game (Live 5 News, Nov 15); Trent Pearman led Clemson's passing in its last game (ESPN box scores). The quarterback losses explain most of the move.",
 ('2026-11-28_SouthCarolina-Clemson', 'total'): "The total moved from 53.5 (Action Network book 30 open, likely stale; DraftKings first open on ESPN was 41) to 42.5. Clemson is down to its third quarterback (Tait Reynolds out for the season Nov 14, Christopher Vizzina concussion; Live 5 News Nov 15), which lowers its scoring outlook.",
 ('2026-11-28_USC-UCLA', 'spread'): "The spread moved from USC -10.5 (Action Network book 30 open; DraftKings first open on ESPN was UCLA -2.5, so the opener is unreliable) to USC -5. UCLA has been without Nico Iamaleava since an Oct 10 knee injury (out for the season per CBS Sports, Saturday Down South Oct 12), with Ty Dieffenbach at quarterback; that was already priced, so web search found no news behind this move. USC has 57% of the money on 36% of the bets.",
 ('2026-11-28_USC-UCLA', 'total'): "The total moved from 55.5 (Action Network book 30 open, unreliable) to 45.5. UCLA is on backup Ty Dieffenbach with Nico Iamaleava out for the season (Saturday Down South, Oct 12); web search found no new news this week, so treat the size of this move with caution because of the stale opener.",
}
GEN = "Web search found no injury, suspension or coaching news for either team. The open here is the Action Network book 30 open, which can be stale; the DraftKings first open on ESPN was {dk}. "
FO = json.load(open(W / 'r/odds_first_open.json'))
n = 0
for f in sorted(glob.glob(str(W / 'news/*.json'))):
    d = json.load(open(f)); gp = W / 'out/games' / Path(f).name; g = json.load(open(gp))
    old = g.get('news') or []
    seen = {x.get('text') for x in d['news']}
    g['news'] = d['news'] + [x for x in old if x.get('text') not in seen][:8 - len(d['news'])]
    mw = {}
    for k, s in d['move_why'].items():
        key = (d['id'], k)
        if key in OV: mw[k] = OV[key]; continue
        m = re.search(r'from (.*?) to (.*?)\.', s)
        num = lambda x: float(re.search(r'([+-]?\d+(?:\.\d+)?)\s*$', x.strip()).group(1)) if re.search(r'([+-]?\d+(?:\.\d+)?)\s*$', x.strip()) else None
        o, c = (num(m.group(1)), num(m.group(2))) if m else (None, None)
        big = o is not None and c is not None and ((k == 'spread' and abs(o - c) >= 2) or (k == 'total' and abs(o - c) >= 3))
        SEARCHED = {'2026-11-28_Baylor-Houston','2026-11-28_UAB-NorthTexas','2026-11-28_Army-Rice','2026-11-28_Illinois-Northwestern','2026-11-28_Tennessee-Vanderbilt','2026-11-28_NCState-NorthCarolina','2026-11-28_Michigan-OhioState','2026-11-28_SouthCarolina-Clemson','2026-11-28_USC-UCLA','2026-11-28_SouthCarolina-Clemson','2026-11-28_Tennessee-Vanderbilt','2026-11-28_USC-UCLA','2026-11-27_NorthDakotaState-SanJoseState','2026-11-27_Minnesota-Wisconsin','2026-11-27_WestVirginia-Utah','2026-11-27_Florida-FloridaState','2026-11-27_Temple-Memphis'}
        if big and 'No injury' in s:
            ws = 'Web search found no injury, suspension or coaching news for either team' if d['id'] in SEARCHED else 'No injury, suspension or coaching news was found in the ESPN news feed for either team'
            a, h = g['away']['short'], g['home']['short']; ou = OPN.get(f'{a}@{h}', {})
            src = ou.get('src_spread' if k == 'spread' else 'src_total', '')
            if 'Action Network' in src:
                s = s.replace(' No injury, coaching or team news was found for either team,', ' ' + ws + '. The open here is the Action Network book 30 open, which can be stale, so part of this move may be the opener.', 1).replace('opener. and the betting', 'opener. The betting').replace('opener. so the move looks market driven:', 'opener. Market signal:')
            else:
                s = s.replace(' No injury, coaching or team news was found for either team,', ' ' + ws + ',', 1)
        mw[k] = s
    g['move_why'] = mw
    json.dump(g, open(gp, 'w'), ensure_ascii=False, indent=1); n += 1
# QB notes from searches
QBN = {
 ('2026-11-28_Michigan-OhioState', 'home'): "Luke Fahey, a true freshman, has started since Julian Sayin hurt his throwing shoulder at Indiana on Oct 17 (Ryan Day: out several weeks; TSN Oct 17). Fahey led the passing in Ohio State's last game (ESPN box scores). No official availability report naming Saturday's starter was read.",
 ('2026-11-28_SouthCarolina-Clemson', 'home'): "Clemson is on its third quarterback: Tait Reynolds tore his left meniscus Nov 14 and is out for the season, and starter Christopher Vizzina was in concussion protocol after the same game (Live 5 News, Nov 15). Trent Pearman led Clemson's passing in its last game (ESPN box scores).",
 ('2026-11-28_USC-UCLA', 'home'): "Ty Dieffenbach starts for UCLA: Nico Iamaleava hurt his knee against Oregon on Oct 10 and is expected to miss the rest of the season (CBS Sports via Saturday Down South, Oct 12).",
}
for (gid, side), note in QBN.items():
    gp = W / 'out/games' / f'{gid}.json'; g = json.load(open(gp))
    q = g['qbs'][side]; q['note'] = note; q['source'] = q.get('source', '') + '; web search Nov 28'
    if False: q['status'] = 'Confirmed'; q['source'] = 'ESPN box scores (repo); WLOX Oct 27 2026 (Taylor out for season)'
    g['backup_qb'] = [f"{(g['away'] if s=='away' else g['home'])['short']}: {g['qbs'][s]['name']} ({g['qbs'][s]['depth']}). {g['qbs'][s]['note']}" for s in ('away', 'home') if g['qbs'][s].get('depth') == 'QB2']
    json.dump(g, open(gp, 'w'), ensure_ascii=False, indent=1)
print('merged', n)
