import sys; sys.path.insert(0, '/home/claude/season/ncaam/nov27/nb')
import news_build_local as NB
from pathlib import Path
orig = NB.load_news
NB.load_news = lambda sport, day: orig(sport, '2026-12-04')
for d in ('2026-12-04', '2026-12-05'): NB.build('nh', 'fbs', d, Path('news'))
