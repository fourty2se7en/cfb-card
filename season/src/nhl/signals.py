"""Action Network signals, read Nov 15 ~6:55 AM Phoenix (public-betting + sharp-report pages, PRO).
Per game keyed AWAY-HOME. ml: open away/home (AN), bets% away, money% away.
Sharp Action lit on one moneyline in 3 games; totals Sharp Action in 2 games. Big Money on 3 puck lines.
sig_ml / sig_pl / sig_tot: dict signal -> side ('A','H','O','U')."""
AN = {  # Action Network public betting and sharp report read Sat Dec 12 ~7:47 AM Phoenix (Chrome, PRO): moneyline, puck line and total splits (no puck line splits for VAN-LAK, NSH-SEA); ml_open = Odds API median of books opener (7:13 AM); tot_now = Odds API median of books 7:41 AM
 'NJD-BOS': dict(ml_open=(-153, 130), bets=85, money=94, pl_bets=58, pl_money=93, tot_open=6.5, tot_now=6.5, o_bets=72, o_money=70, sig_ml={'PRO Systems': 'A'}, sig_pl={'Big Money': 'A'}, sig_tot={'Sharp Action': 'U'}),
 'MTL-CBJ': dict(ml_open=(-122, 105), bets=65, money=82, pl_bets=28, pl_money=81, tot_open=6.0, tot_now=6.0, o_bets=66, o_money=69, sig_ml={'PRO Systems': 'A'}, sig_pl={'Big Money': 'A'}, sig_tot={'Sharp Action': 'O'}),
 'PIT-TBL': dict(ml_open=(125, -147), bets=14, money=17, pl_bets=51, pl_money=29, tot_open=6.0, tot_now=6.0, o_bets=72, o_money=90, sig_ml={'Sharp Action': 'A'}, sig_pl={}, sig_tot={'Sharp Action': 'U'}),
 'WPG-MIN': dict(ml_open=(170, -200), bets=13, money=5, pl_bets=58, pl_money=15, tot_open=6.5, tot_now=6.5, o_bets=66, o_money=73, sig_ml={}, sig_pl={'Big Money': 'H'}, sig_tot={'Sharp Action': 'U'}),
 'ANA-BUF': dict(ml_open=(110, -132), bets=27, money=30, pl_bets=70, pl_money=69, tot_open=6.5, tot_now=6.5, o_bets=57, o_money=68, sig_ml={'Sharp Action': 'A'}, sig_pl={}, sig_tot={}),
 'VGK-TOR': dict(ml_open=(-145, 125), bets=92, money=86, pl_bets=55, pl_money=69, tot_open=6.0, tot_now=6.0, o_bets=61, o_money=64, sig_ml={}, sig_pl={}, sig_tot={}),
 'EDM-OTT': dict(ml_open=(119, -140), bets=43, money=88, pl_bets=78, pl_money=81, tot_open=6.0, tot_now=6.0, o_bets=59, o_money=62, sig_ml={'Big Money': 'A'}, sig_pl={}, sig_tot={}),
 'FLA-DET': dict(ml_open=(-199, 170), bets=93, money=99, pl_bets=63, pl_money=98, tot_open=5.5, tot_now=6.0, o_bets=55, o_money=55, sig_ml={}, sig_pl={'Big Money': 'A'}, sig_tot={}),
 'UTA-CHI': dict(ml_open=(-219, 180), bets=90, money=98, pl_bets=57, pl_money=96, tot_open=6.5, tot_now=6.5, o_bets=58, o_money=59, sig_ml={'Sharp Action': 'H', 'PRO Systems': 'A'}, sig_pl={'Big Money': 'A'}, sig_tot={}),
 'STL-DAL': dict(ml_open=(155, -186), bets=12, money=11, pl_bets=45, pl_money=26, tot_open=5.5, tot_now=5.5, o_bets=47, o_money=45, sig_ml={'Sharp Action': 'A'}, sig_pl={}, sig_tot={}),
 'WSH-COL': dict(ml_open=(118, -138), bets=12, money=20, pl_bets=55, pl_money=56, tot_open=6.5, tot_now=6.5, o_bets=54, o_money=54, sig_ml={'Sharp Action': 'A'}, sig_pl={}, sig_tot={}),
 'NSH-SEA': dict(ml_open=(-155, 132), bets=85, money=94, pl_bets=50, pl_money=50, tot_open=6.5, tot_now=6.5, o_bets=55, o_money=90, sig_ml={'PRO Systems': 'A'}, sig_pl={}, sig_tot={'Big Money': 'O'}),
 'VAN-LAK': dict(ml_open=(215, -262), bets=4, money=8, pl_bets=50, pl_money=50, tot_open=6.5, tot_now=6.5, o_bets=49, o_money=49, sig_ml={}, sig_pl={}, sig_tot={}),
}
DK = {  # second source: Odds API median of books opener (7:13 AM Phoenix Dec 12)
 'NJD-BOS': {'ml': (-153, 130), 'pl': (-1.5, 162, -190), 'total': (6.5, -105, -115)},
 'MTL-CBJ': {'ml': (-122, 105), 'pl': (-1.5, 205, -250), 'total': (6.0, -111, -108)},
 'PIT-TBL': {'ml': (125, -147), 'pl': (1.5, -197, 163), 'total': (6.0, -117, 100)},
 'WPG-MIN': {'ml': (170, -200), 'pl': (1.5, -150, 125), 'total': (6.5, 100, -122)},
 'ANA-BUF': {'ml': (110, -132), 'pl': (1.5, -209, 177), 'total': (6.5, -143, 120)},
 'VGK-TOR': {'ml': (-145, 125), 'pl': (-1.5, 166, -199), 'total': (6.0, -110, -106)},
 'EDM-OTT': {'ml': (119, -140), 'pl': (1.5, -220, 183), 'total': (6.0, 100, -120)},
 'FLA-DET': {'ml': (-199, 170), 'pl': (-1.5, 130, -152), 'total': (5.5, -129, 109)},
 'UTA-CHI': {'ml': (-219, 180), 'pl': (-1.5, 118, -140), 'total': (6.5, 100, -120)},
 'STL-DAL': {'ml': (155, -186), 'pl': (1.5, -169, 142), 'total': (5.5, -120, 100)},
 'WSH-COL': {'ml': (118, -138), 'pl': (1.5, -196, 169), 'total': (6.5, -126, 105)},
 'NSH-SEA': {'ml': (-155, 132), 'pl': (-1.5, 155, -182), 'total': (6.5, -110, -110)},
 'VAN-LAK': {'ml': (215, -262), 'pl': (1.5, -112, -108), 'total': (6.5, 100, -120)},
}
WEIGHTS = {'Sharp Action':2, 'PRO Systems':1, 'Big Money':1}
# 2025-26 final regular season (NHL API standings 2026-04-16): points % and goal differential
LAST = dict(COL=(0.738,99),CAR=(0.689,56),DAL=(0.683,53),BUF=(0.665,47),TBL=(0.646,59),MTL=(0.646,27),MIN=(0.634,32),BOS=(0.610,22),OTT=(0.604,32),
 PIT=(0.598,25),PHI=(0.598,7),WSH=(0.579,19),VGK=(0.579,15),EDM=(0.567,13),UTA=(0.561,28),DET=(0.561,-17),CBJ=(0.561,0),ANA=(0.561,-15),NYI=(0.555,-8),
 LAK=(0.549,-22),NJD=(0.530,-24),STL=(0.524,-27),NSH=(0.524,-22),SJS=(0.524,-41),FLA=(0.512,-25),WPG=(0.500,-29),SEA=(0.482,-37),TOR=(0.476,-46),
 CGY=(0.470,-47),NYR=(0.470,-12),CHI=(0.439,-62),VAN=(0.354,-100))

# ===== Pick rule set (approved by Trina Oct 30, 2026 after the v2 pick-method review of every game Sep 29 to Oct 28).
# One rule set per card. The logic that applies it lives in rules.py, shared by the card and the daily re-check (review/recheck.py).
# Change only on Trina's say-so. Price limits are locked.
RULESET = {
 'approved': '2026-10-30',        # stricter versions count only picks from this date on
 'price': dict(fav_max=-200, dog_min=100, dog_max=200),
 'switch': dict(off_min_picks=20, version_min_picks=30),
 'ML1': dict(market='Moneyline', short='ML rule', versions={
     'base':   dict(lead=2, label='Signal side with a lead of 2+, price within limits'),
     'strict': dict(lead=3, label='Signal side with a lead of 3+, price within limits')}),
 'PL1': dict(market='Puck line', short='PL rule', versions={
     'base':   dict(confirm=False, label='Puck line of the team with Action Network Sharp Action on its moneyline'),
     'strict': dict(confirm=True, label='Sharp Action team puck line, plus money % above ticket % or a reverse line move on that team')}),
 'TOT1': dict(market='Total', short='Total rule', versions={
     'base':   dict(both=False, label='Over in Atlantic vs Pacific games or when the division signal is 2 points'),
     'strict': dict(both=True, label='Over only when it is Atlantic vs Pacific and the division signal is 2 points')}),
 'P1O': dict(market='1st period total', short='1P over rule', versions={   # Nov 12 (Trina): game props
     'base':   dict(line=1.5, label='1st period Over 1.5 when the totals rule (TOT2) takes the Over (season replay at SBR close 123-74 +16.2u)'),
     'strict': dict(line=1.5, label='Same, only when the totals signals lean under by 3+ (stricter)')}),
 'TOT2': dict(market='Total', short='Totals rule', versions={   # Nov 12 (Trina): every game is evaluated for an over or under
     'base':   dict(lead=2, label='Take the other side when the totals signals lean one way by 2+ points (season replay 122-92-3 +21.6u)'),
     'strict': dict(lead=3, label='Take the other side when the totals signals lean one way by 3+ points (season replay 84-67-3 +11.6u)')}),
}
