import sys; sys.path.insert(0, '/home/claude/season/ncaam/nov27/nb')
import news_build_local as NB
from pathlib import Path
orig = NB.load_news
NB.load_news = lambda sport, day: orig(sport, '2026-12-07')
NB.build('/home/claude/season/fbs/dec07/nb7', 'fbs', '2026-12-12', Path('/home/claude/season/fbs/dec07/news07'))
