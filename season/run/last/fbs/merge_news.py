import json, glob, re
from pathlib import Path
W = Path('/home/claude/season/fbs/nov26')
OPN = json.load(open(W / 'r/opens_used.json'))
OV = {
 ('2026-11-26_TCU-TexasTech', 'spread'): "The spread moved from TCU +16.5 (Action Network open) to TCU +14 at DraftKings. News this week: TCU fired head coach Sonny Dykes after the Nov 21 loss to Utah and plays four days later under interim coach Andy Avalos (AP preview on ESPN, Nov 25). The money leans TCU: 75% of the money on 46% of the bets, with big money and PRO systems on TCU, while the sharp report shows sharp action on Texas Tech.",
 ('2026-11-27_MississippiState-OleMiss', 'spread'): "The spread moved from Mississippi State +14.5 (Action Network open) to +19 at DraftKings. Web search found no new injury or coaching news this week. Starting QB Kamario Taylor has been out for the season since Oct 27 (WLOX), so Parker Puckett starts; that was already in the market. The move looks market driven: Ole Miss has 60% of the money on 53% of the bets and the sharp report shows sharp action on Mississippi State.",
 ('2026-11-27_Texas-TexasAM', 'spread'): "The spread moved from Texas -7.5 (Action Network open) to Texas -12 at DraftKings. Quarterback: Brady Hart, not season starter Marcel Reed, led Texas A&M's passing in its last game (ESPN box scores); KBTX reported on Oct 28 that Reed's job was under review for performance, not an injury. No official availability report naming the starter was found. Texas also has sharp action on the spread report.",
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
        SEARCHED = {'2026-11-28_SouthCarolina-Clemson','2026-11-28_Tennessee-Vanderbilt','2026-11-28_USC-UCLA'}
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
 ('2026-11-27_MississippiState-OleMiss', 'away'): "Kamario Taylor, the season attempts leader, is out for the season (Mississippi State statement Oct 27, WLOX; season ending toe surgery). Parker Puckett has led the passing since.",
 ('2026-11-27_Texas-TexasAM', 'home'): "Brady Hart led Texas A&M's passing in the last game (ESPN box scores). KBTX (Oct 28) reported Marcel Reed's job was under review for performance, not injury; no official availability report naming Friday's starter was found.",
 ('2026-11-26_TCU-TexasTech', 'away'): "Adam Schobel led TCU's passing on Nov 21 vs Utah (31 attempts; ESPN box scores) after Jaden Craig threw 344 of TCU's 377 passes. Web search (Nov 26) found no report on why; TCU fired Sonny Dykes after that game and interim coach Andy Avalos has not named a starter in anything found. Big 12 gameday availability report posts about 90 minutes before kickoff.",
}
for (gid, side), note in QBN.items():
    gp = W / 'out/games' / f'{gid}.json'; g = json.load(open(gp))
    q = g['qbs'][side]; q['note'] = note; q['source'] = q.get('source', '') + '; web search Nov 26'
    if 'Mississippi' in gid: q['status'] = 'Confirmed'; q['source'] = 'ESPN box scores (repo); WLOX Oct 27 2026 (Taylor out for season)'
    g['backup_qb'] = [f"{(g['away'] if s=='away' else g['home'])['short']}: {g['qbs'][s]['name']} ({g['qbs'][s]['depth']}). {g['qbs'][s]['note']}" for s in ('away', 'home') if g['qbs'][s].get('depth') == 'QB2']
    json.dump(g, open(gp, 'w'), ensure_ascii=False, indent=1)
print('merged', n)
gp = W / 'out/games/2026-11-26_TCU-TexasTech.json'; g = json.load(open(gp))
add = ' Coaching change: TCU fired Sonny Dykes after the Nov 21 loss to Utah; interim coach Andy Avalos, the defensive coordinator, leads TCU on four days of preparation (AP preview on ESPN, Nov 25).'
if 'Coaching change' not in g['picks']['side']['analysis']: g['picks']['side']['analysis'] += add
json.dump(g, open(gp, 'w'), ensure_ascii=False, indent=1)
