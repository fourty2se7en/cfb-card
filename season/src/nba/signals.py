"""Game day read Sat Dec 12 about 7:47 AM Phoenix: Action Network consensus splits (publicbetting API, book 15) and sharp report (Chrome, own tab, PRO). sp_open and tot_open are the Action Network book 30 open; ml_open and tot_now the Odds API median of books (open_1413 opener, now_1441 latest)."""
AN = {
 'MIL-MEM': dict(ml_open=(285, -353), bets=15, money=32, sp_open=8.5, sp_bets=45, sp_money=48, tot_open=227.5, tot_now='226', o_bets=61, o_money=58, sig_ml={}, sig_sp={'Sharp Action': 'A'}, sig_tot={'Sharp Action': 'U'}, n_bets=2287),
 'CHA-WAS': dict(ml_open=(-104, -115), bets=24, money=23, sp_open=1.5, sp_bets=16, sp_money=25, tot_open=215.5, tot_now='217', o_bets=75, o_money=75, sig_ml={}, sig_sp={'Sharp Action': 'A'}, sig_tot={'Sharp Action': 'U'}, n_bets=2216),
 'ORL-PHI': dict(ml_open=(126, -150), bets=12, money=8, sp_open=4.5, sp_bets=17, sp_money=15, tot_open=215.5, tot_now='213.5', o_bets=78, o_money=61, sig_ml={}, sig_sp={'Sharp Action': 'A'}, sig_tot={'Sharp Action': 'U'}, n_bets=2478),
 'GSW-CLE': dict(ml_open=(120, -140), bets=62, money=80, sp_open=2.5, sp_bets=61, sp_money=62, tot_open=233.5, tot_now='232.5', o_bets=62, o_money=63, sig_ml={}, sig_sp={'Sharp Action': 'H'}, sig_tot={}, n_bets=2069),
 'NYK-MIA': dict(ml_open=(112, -135), bets=25, money=12, sp_open=2.5, sp_bets=19, sp_money=24, tot_open=224.5, tot_now='223.5', o_bets=76, o_money=75, sig_ml={}, sig_sp={'Sharp Action': 'A'}, sig_tot={'Sharp Action': 'U'}, n_bets=1979),
 'MIN-PHX': dict(ml_open=(-130, 110), bets=71, money=80, sp_open=-3.5, sp_bets=58, sp_money=55, tot_open=221.5, tot_now='216', o_bets=79, o_money=67, sig_ml={}, sig_sp={'Sharp Action': 'H'}, sig_tot={'Sharp Action': 'U'}, n_bets=1610),
 'DEN-UTA': dict(ml_open=(-216, 180), bets=85, money=75, sp_open=-7.5, sp_bets=54, sp_money=48, tot_open=230.5, tot_now='235.5', o_bets=63, o_money=62, sig_ml={}, sig_sp={'Sharp Action': 'H'}, sig_tot={}, n_bets=2282),
 'ATL-POR': dict(ml_open=(100, -118), bets=41, money=46, sp_open=2.5, sp_bets=39, sp_money=39, tot_open=224.5, tot_now='226', o_bets=68, o_money=72, sig_ml={}, sig_sp={'Sharp Action': 'A'}, sig_tot={'Sharp Action': 'U'}, n_bets=1782),
}
# Model Projections (info only, not scored)
MODELPROJ = {}
WEIGHTS = {'Sharp Action':2, 'PRO Systems':1, 'Big Money':1}
# 2025-26 final regular season (NBA.com): win %, net rating
_L = dict(ATL=(46,2.2),BOS=(56,8.3),BKN=(20,-10.0),CHA=(44,4.9),CHI=(31,-5.3),CLE=(52,4.1),DAL=(26,-5.2),DEN=(54,5.2),DET=(60,8.4),GSW=(37,-0.5),
 HOU=(52,5.4),IND=(19,-7.8),LAC=(42,1.1),LAL=(53,1.5),MEM=(25,-6.0),MIA=(43,2.1),MIL=(32,-6.1),MIN=(49,3.1),NOP=(26,-4.4),NYK=(53,6.4),
 OKC=(64,11.1),ORL=(45,0.6),PHI=(45,-0.1),PHX=(45,1.4),POR=(42,-0.4),SAC=(22,-9.7),SAS=(62,8.4),TOR=(46,2.9),UTA=(22,-8.2),WAS=(17,-11.8))
LAST = {t: (w/82, n) for t, (w, n) in _L.items()}
# WNBA Finals teams: 2026 regular season (44 games) as 'last season' (stats.wnba.com)
LAST.update({'GSV': (32/44, 9.1), 'ATD': (30/44, 8.4)})


# ------------------------------------------------------------------ NBA card pick rules (approved Oct 29, 2026; lowered thresholds while the sample is small)
# Price limits are Trina's and locked: favorite moneyline no longer than -200, underdog moneyline +100 to +200.
RULES = {
    'FAV_ML': dict(market='Moneyline', label='Favorite moneyline', variants={
        'lowered': dict(lead=2, desc='Favorite -200 to -100 with a signal lead of 2+ on it'),
        'strict':  dict(lead=3, desc='Favorite -200 to -100 with a signal lead of 3+ on it')}),
    'DOG_ML': dict(market='Moneyline', label='Underdog moneyline', variants={
        'lowered': dict(lead=1, need_move=False, desc='Underdog +100 to +200 with the signals on it (lead 1+)'),
        'strict':  dict(lead=1, need_move=True, desc='Underdog +100 to +200 with the signals on it and the line moved toward it against the tickets')}),
    'SPREAD_MOVE': dict(market='Spread', label='Spread line move', variants={
        'lowered': dict(thr=0.5, desc='Spread on the side the line moved toward by 0.5+ at both sources against the ticket majority'),
        'strict':  dict(thr=1.0, desc='Spread on the side the line moved toward by 1+ at both sources against the ticket majority')}),
    'UNDER_DROP': dict(market='Total', label='Under on a dropping total', variants={
        'lowered': dict(min_over=0, desc='Under when the total dropped from the open at both sources'),
        'strict':  dict(min_over=75, desc='Under when the total dropped at both sources with 75%+ of tickets on the over')}),
    'OVER': dict(market='Total', label='Over', variants={
        'lowered': dict(desc='No over rule has a winning record yet: overs are No pick'),
        'strict':  dict(desc='No over rule has a winning record yet: overs are No pick')}),
}
FAV_MIN, FAV_MAX = -200, -100      # locked
DOG_MIN, DOG_MAX = 100, 200        # locked
