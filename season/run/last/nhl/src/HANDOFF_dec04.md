## Dec 4 run (Fri, 4 games: SJS @ NYI 5:00 PM, CHI @ STL 6:00 PM, BUF @ VAN 7:00 PM, SEA @ ANA 8:00 PM Phoenix; run about 11:30 AM to 1:15 PM)

- Work dir /home/claude/season/nhl/dec04 (copy of dec02). Order: tools/inj1204.py, tools/gen1204.py (Odds API open_1413 and now_1831 boards; now_periods excluded from the board glob; today's 4 games only), tools/edit1204.py (GAMES, OUT, SR, NOTES, AN, DK), tier_flags.json regenerated from /tmp/hub meta, run1204.sh, nb/news_build_local.py, tools/fix1204.py (line source "Odds API median of books", period lines kept, FATIGUE docs keep conflict "Test rule, not active"), lineups_build.py merge, experts.py build and patches.
- Lines are back on the Odds API median of books (credit pause ended Dec 2): t222.txt from season/t222_nhl.py (1P lines and team totals now posted); w/pull/plines_today.json built from t222 1P lines.
- P1O fired (CHI-STL Over 1.5 -132, Solid on, card). TT1 fired 5 times (all tiers off, would-be).
- review/ng.txt appended Dec 2 and Dec 3 (repo ng_yday). sb, ah, sh2 still stop at Nov 14: recheck and backtest.py not run (B item). linescores added for 19 games (NHL API in Chrome).
- Goalies: Daily Faceoff and RotoWire now agree on all 8; Varlamov and Hofer confirmed. The three preview conflicts (SJS, BUF, VAN) are resolved.
- Key absences: CHI Kane and Bedard, VAN Pettersson, SEA Catton (McMann removed from skaters, not in OUT).
- Fixes outside NHL code (return to main chat): season/experts/experts.py load_lines skipped now_periods (same fix as repo 56298bf); season/src/hub/validate.py opposing card picks check counted 1P and team totals as side picks (false FAIL on CHI @ STL CHI ML + 1P Over).
- Bugs seen: experts.py pick_patch still only reaches Total picks (moneyline and puck line get no Experts line); TOT1_BOTH write up printed a raw division dict (patched in this run's docs; fix the template in autosum/hubx); league news from news_build_local was all unrelated headlines (dropped).
