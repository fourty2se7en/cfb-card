set -e
cd /home/claude/season/fbs/dec04
rm -rf out; python3 build04.py | tail -3
python3 merge_news04.py
python3 lineups_apply04.py
python3 props_lineup04.py
python3 experts_merge04.py | wc -l
for d in picks preview; do GAMES=out/games SPORT=fbs python3 /home/claude/cfb-card/season/src/hub/writeups.py out/$d --write | tail -1; done
python3 sync_summ04.py
