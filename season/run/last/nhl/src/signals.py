"""Action Network signals, read Nov 15 ~6:55 AM Phoenix (public-betting + sharp-report pages, PRO).
Per game keyed AWAY-HOME. ml: open away/home (AN), bets% away, money% away.
Sharp Action lit on one moneyline in 3 games; totals Sharp Action in 2 games. Big Money on 3 puck lines.
sig_ml / sig_pl / sig_tot: dict signal -> side ('A','H','O','U')."""
AN = {  # Action Network public betting and sharp report read Tue Dec 8 ~9:50 AM Phoenix (Chrome, PRO): moneyline, puck line and total splits; ml_open = Odds API median of books opener (7:13 AM); tot_now = Odds API median of books 9:35 AM
 'VGK-MTL': dict(ml_open=(-113, -106), bets=65, money=38, pl_bets=53, pl_money=33, tot_open=6.0, tot_now=6.0, o_bets=84, o_money=85, sig_ml={'Big Money': 'H'}, sig_pl={}, sig_tot={'Sharp Action': 'U'}),
 'ANA-OTT': dict(ml_open=(159, -190), bets=13, money=9, pl_bets=54, pl_money=22, tot_open=6.5, tot_now=6.5, o_bets=83, o_money=87, sig_ml={}, sig_pl={'Big Money': 'H'}, sig_tot={'Sharp Action': 'U'}),
 'BOS-FLA': dict(ml_open=(127, -152), bets=18, money=18, pl_bets=56, pl_money=53, tot_open=6.0, tot_now=6.0, o_bets=87, o_money=88, sig_ml={'Sharp Action': 'A'}, sig_pl={}, sig_tot={}),
 'NYR-CAR': dict(ml_open=(272, -332), bets=6, money=3, pl_bets=12, pl_money=3, tot_open=6.0, tot_now=6.5, o_bets=82, o_money=89, sig_ml={}, sig_pl={}, sig_tot={'Sharp Action': 'U'}),
 'PHI-WPG': dict(ml_open=(116, -136), bets=16, money=10, pl_bets=59, pl_money=42, tot_open=6.0, tot_now=6.0, o_bets=83, o_money=87, sig_ml={'Sharp Action': 'A'}, sig_pl={}, sig_tot={'Sharp Action': 'U'}),
 'CHI-PIT': dict(ml_open=(180, -216), bets=14, money=13, pl_bets=49, pl_money=20, tot_open=6.5, tot_now=6.5, o_bets=84, o_money=84, sig_ml={}, sig_pl={'Big Money': 'H'}, sig_tot={'Sharp Action': 'U'}),
 'COL-STL': dict(ml_open=(-115, -105), bets=76, money=56, pl_bets=55, pl_money=62, tot_open=6.5, tot_now=6.5, o_bets=83, o_money=82, sig_ml={'Sharp Action': 'H', 'PRO Systems': 'A'}, sig_pl={}, sig_tot={'Sharp Action': 'U'}),
 'NSH-CGY': dict(ml_open=(-148, 125), bets=89, money=98, pl_bets=51, pl_money=82, tot_open=6.0, tot_now=6.0, o_bets=88, o_money=87, sig_ml={}, sig_pl={'Big Money': 'A'}, sig_tot={}),
 'EDM-MIN': dict(ml_open=(135, -159), bets=25, money=68, pl_bets=64, pl_money=68, tot_open=6.0, tot_now=6.0, o_bets=86, o_money=89, sig_ml={'Big Money': 'A'}, sig_pl={}, sig_tot={'Sharp Action': 'U'}),
 'SEA-SJS': dict(ml_open=(114, -134), bets=33, money=46, pl_bets=80, pl_money=82, tot_open=6.5, tot_now=6.5, o_bets=87, o_money=89, sig_ml={}, sig_pl={}, sig_tot={}),
}
DK = {  # second source: Odds API median of books opener (7:13 AM Phoenix Dec 7)
 'VGK-MTL': {'ml': (-113, -106), 'pl': (-1.5, 222, -270), 'total': (6.0, -112, -107)},
 'ANA-OTT': {'ml': (159, -190), 'pl': (1.5, -157, 134), 'total': (6.5, -105, -115)},
 'BOS-FLA': {'ml': (127, -152), 'pl': (1.5, -205, 170), 'total': (6.0, -110, -110)},
 'NYR-CAR': {'ml': (272, -332), 'pl': (1.5, 108, -128), 'total': (6.0, -123, 103)},
 'PHI-WPG': {'ml': (116, -136), 'pl': (1.5, -225, 183), 'total': (6.0, -104, -115)},
 'CHI-PIT': {'ml': (180, -216), 'pl': (1.5, -140, 119), 'total': (6.5, -101, -117)},
 'COL-STL': {'ml': (-115, -105), 'pl': (-1.5, 217, -265), 'total': (6.5, 100, -120)},
 'NSH-CGY': {'ml': (-148, 125), 'pl': (-1.5, 172, -205), 'total': (6.0, -110, -110)},
 'EDM-MIN': {'ml': (135, -159), 'pl': (1.5, -190, 160), 'total': (6.0, -109, -110)},
 'SEA-SJS': {'ml': (114, -134), 'pl': (1.5, -216, 180), 'total': (6.5, -110, -110)},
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
