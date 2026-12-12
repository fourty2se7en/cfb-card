"""Game day read Sat Dec 5 about 1:55 PM Phoenix (NBA Cup quarterfinals): Action Network consensus splits (publicbetting API, book 15) and sharp report (Chrome, own tab, PRO). sp_open and tot_open are the Action Network book 30 open; ml_open and tot_now the Odds API median of books (open_1413 opener, now_2030 latest)."""
AN = {
 'BOS-DET': dict(ml_open=(-210, 175), bets=76, money=82, sp_open=-5.5, sp_bets=58, sp_money=67, tot_open=206.5, tot_now='206.5', o_bets=79, o_money=78, sig_ml={}, sig_sp={'Sharp Action': 'A'}, sig_tot={'Sharp Action': 'U'}, n_bets=14282),
 'MEM-POR': dict(ml_open=(147, -175), bets=18, money=21, sp_open=6.0, sp_bets=40, sp_money=45, tot_open=226.5, tot_now='223.5', o_bets=65, o_money=60, sig_ml={}, sig_sp={'Sharp Action': 'A'}, sig_tot={'Sharp Action': 'U'}, n_bets=12217),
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
