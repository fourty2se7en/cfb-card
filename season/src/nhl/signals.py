"""Action Network signals, read Nov 15 ~6:55 AM Phoenix (public-betting + sharp-report pages, PRO).
Per game keyed AWAY-HOME. ml: open away/home (AN), bets% away, money% away.
Sharp Action lit on one moneyline in 3 games; totals Sharp Action in 2 games. Big Money on 3 puck lines.
sig_ml / sig_pl / sig_tot: dict signal -> side ('A','H','O','U')."""
AN = {  # Action Network public betting and sharp report read Fri Dec 4 ~11:40 AM Phoenix (Chrome, PRO): moneyline, puck line and total splits; ml_open = Odds API median of books opener (7:13 AM); tot_now = Odds API median of books 11:31 AM
 'SJS-NYI': dict(ml_open=(150, -176), bets=11, money=24, pl_bets=39, pl_money=32, tot_open=6.5, tot_now=6.5, o_bets=72, o_money=64, sig_ml={'Sharp Action': 'A'}, sig_pl={}, sig_tot={'Sharp Action': 'O'}),
 'CHI-STL': dict(ml_open=(230, -280), bets=12, money=19, pl_bets=36, pl_money=22, tot_open=6.5, tot_now=6.0, o_bets=85, o_money=85, sig_ml={'Sharp Action': 'H'}, sig_pl={}, sig_tot={}),
 'BUF-VAN': dict(ml_open=(-207, 177), bets=93, money=74, pl_bets=58, pl_money=82, tot_open=6.5, tot_now=6.5, o_bets=83, o_money=90, sig_ml={'Sharp Action': 'A'}, sig_pl={}, sig_tot={}),
 'SEA-ANA': dict(ml_open=(164, -196), bets=17, money=18, pl_bets=68, pl_money=13, tot_open=6.5, tot_now=6.5, o_bets=67, o_money=72, sig_ml={}, sig_pl={'Big Money': 'H'}, sig_tot={}),
}
DK = {  # second source: Odds API median of books opener (7:13 AM Phoenix Dec 4)
 'SJS-NYI': {'ml': (150, -176), 'pl': (1.5, -162, 137), 'total': (6.5, -120, -100)},
 'CHI-STL': {'ml': (230, -280), 'pl': (1.5, -110, -110), 'total': (6.5, 110, -132)},
 'BUF-VAN': {'ml': (-207, 177), 'pl': (-1.5, 120, -141), 'total': (6.5, -119, -101)},
 'SEA-ANA': {'ml': (164, -196), 'pl': (1.5, -148, 125), 'total': (6.5, -120, 100)},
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
