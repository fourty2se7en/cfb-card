"""Apply the Dec 6 hub game merges to the full ledger game docs (same texts as written to the hub)."""
import json, glob, os
D = lambda p: json.load(open(p))
ops = json.load(open('ops/games_all.json'))
def deep(dst, src):
    for k, v in src.items():
        if isinstance(v, dict) and v.get('__delete__'): dst.pop(k, None)
        elif isinstance(v, dict) and isinstance(dst.get(k), dict): deep(dst[k], v)
        else: dst[k] = v
E = {
 '2026-12-06_MIA-DEN': {'picks': {'side': {'none': "No rule tier that is on fits: the Denver moneyline is priced longer than the favorite rule allows, and the spread fit is in a tier that is off. Would-be fits (tiers off): MIA ML (MODEL_ONLY_MONEYLINE, Lean); MIA +17 (EXPERT_CONSENSUS, Solid); DEN -17 (spread, Solid).",
     'analysis': "Kyle McCord starts again for Miami with Malik Willis on IR, and WR Malik Washington is out for the season. That explains the move from Denver -9.5 to -17. Our model projects Miami 9.6, Denver 25.4 (Denver by 15.8, short of 17). Miami is 1-10 (0-5 in the last five), scoring 15.4 and allowing 24.8; Denver is 8-3, scoring 21.9 and allowing 21.5. Splits: 63% of spread tickets and 74% of the money on Denver; the sharp report shows sharp action, big money and top experts on Denver."},
   'total': {'none': "No rule tier that is on fits: the Under signals are not one sided enough for the one sided total rule, and the model total fit is in a tier that is off. Would-be fits (tiers off): Under 37 (MODEL_ONLY_TOTAL, Strong).",
     'analysis': "Our model projects a 35 total against 37; the over hits in 43% of 20,000 simulations. The total is 5.5 below the 42.5 opener with McCord starting for Miami. Cold and calm in Denver (34F). Splits: 78% of tickets and 77% of the money on the Over; the sharp report shows sharp action and top experts on the Under."}}},
 '2026-12-06_PHI-ARI': {'picks': {'total': {'none': "No rule tier that is on fits: the Under signals are not one sided enough for the one sided total rule, and the model total fit is in a tier that is off. Would-be fits (tiers off): Under 38 (MODEL_ONLY_TOTAL, Strong).",
     'analysis': "Joe Milton III starts for Philadelphia with Jalen Hurts on IR; Kedon Slovis makes his first NFL start for Arizona with Carson Beck out. Our model projects a 35.4 total against 38; the over hits in 40% of 20,000 simulations. The total is 5.5 below the 43.5 opener after both teams went to backup quarterbacks; indoors."}}},
 '2026-12-06_LAC-TB': {'picks': {'total': {'none': "No total rule fits: the under signals are not one sided enough for the one sided total rule (both sides carry sharp or money signals). Would-be fits (tiers off): Under 41.5 (MODEL_ONLY_TOTAL, Strong).",
     'analysis': "Justin Herbert (concussion) is expected to start (Adam Schefter, ESPN, via ESPN injury feed Dec 5) after full practices Thursday and Friday. Our model projects a 37.2 total against 41.5; the over hits in 35% of 20,000 simulations. The Chargers score 16.2 and allow 27.4; Tampa Bay scores 22.1 and allows 22.5. The total opened 46.5 (DraftKings and Action Network agree) and is 41.5 now (Odds API median of books), 5 below the opener after Herbert's concussion. Splits: 70% of tickets and 70% of the money on the Over; the Action Network sharp report shows sharp action on the Under. Warm and dry in Tampa (82F)."}},
   'qbs': {'away': {'note': "Concussion; full practice Thursday and Friday, officially Questionable, expected to start (Adam Schefter, ESPN, Dec 5). DJ Uiagalelei starts only if he is not cleared."}}},
 '2026-12-06_CIN-CLE': {'qbs': {'away': {'note': "Burrow (ankle) officially Questionable but expected to play at Cleveland (Geoff Hobson, Bengals official site; Zac Taylor). Limited Wednesday, full Thursday. Bengals elevated QB Sean Clifford from the practice squad Saturday for depth (ESPN feed Dec 5)."}}},
 '2026-12-07_DAL-SEA': {'lines': {'book': 'Odds API median of books (7:13 AM Phoenix Dec 6 open read; outside the 30 hour window of the 8:09 AM read, no first half lines or team totals yet)', 'read_at': '7:13 AM Dec 6 (open read)'},
   'picks': {'side': {'none': "Picks post on game day (Mon Dec 7). As of today no rule tier that is on fits: the Seattle moneyline is priced longer than the favorite rule allows, and Dallas at +7 (-115) no longer clears the model only spread rule, so the Dec 5 card in waiting on Dallas +6.5 dropped. Would-be fits (tiers off): SEA -7 (spread, Strong); DAL +7 (NFL_REST_SP, Lean); DAL ML (MODEL_ONLY_MONEYLINE, Lean).",
     'analysis': "Sam Darnold stays Seattle's starter (Mike Macdonald, Nov 30); Drew Lock is on IR and Seattle signed Nick Mullens Dec 3. Dallas released linebacker Von Miller Dec 1. Our model projects Dallas 23, Seattle 27.9 (Seattle by 4.9) against Seattle -7. The spread moved from -6.5 to -7 (-105) since Saturday with no news found, so it reads as market driven; DraftKings and the Action Network lookahead opened Seattle -4.5. Splits (16,771 bets): 65% of spread tickets and 62% of the money on Dallas; the sharp report shows sharp action on Seattle and the model tag on Dallas. Seattle forecast: 47F, wind 11 mph gusting to 29, 27% rain."},
   'total': {'none': "Picks post on game day (Mon Dec 7). As of today no rule tier that is on fits: the Over signals do not clearly beat the Under signals. Would-be fit (tier off): Under 51.5 (total_one_sided_mt, Lean).",
     'analysis': "Our model projects a 50.9 total against 51.5; the over hits in 48% of 20,000 simulations. Dallas scores 31.2 and allows 29.2; Seattle scores 21.8 and allows 17.7. The total opened 48.5 and has held at 51.5 since Wednesday. Splits: 77% of tickets and 80% of the money on the Over; the sharp report shows sharp action on the Over and PRO systems on the Under."}}}}
for o in ops:
    gid = o['path'].split('/')[-1]; p = f'out/games/{gid}.json'; g = D(p)
    deep(g, o['data']); deep(g, E.get(gid, {}))
    g['refreshed'] = o['data'].get('refreshed') if gid != '2026-12-07_DAL-SEA' else '2026-12-06 ~9:30 AM Phoenix preview refresh (full doc in the repo ledger)'
    json.dump(g, open(p, 'w'), ensure_ascii=False)
print('ok')
