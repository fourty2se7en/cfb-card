"""Dec 11 (same fix as Dec 8): HOU and JAX defenses again list only 2 CBs with snaps in the last 3 games, so the 11th defensive starter is the next most used
defensive back or linebacker over the last 3 games (nflverse snap counts). Rating copied from the team's latest hub game doc when he was rated there."""
import json, glob, nflreadpy as nfl
W = '/home/claude/season/nfl/dec11'
SC = nfl.load_snap_counts([2026]).to_pandas(); SC = SC[SC.game_type == 'REG']
for gid, side, team in (('2026-12-13_HOU-WAS', 'away', 'HOU'), ('2026-12-14_PIT-JAX', 'home', 'JAX')):
    p = f'{W}/out/games/{gid}.json'; g = json.load(open(p)); L = g['lineups'][side]
    have = {x['player'] for x in L}
    t = SC[SC.team == team]; wk = sorted(t.week.unique())[-3:]; t = t[t.week.isin(wk)]
    agg = t[t.position.isin(['CB', 'S', 'FS', 'SS', 'DB', 'LB', 'ILB', 'OLB', 'MLB'])].groupby(['player', 'position']).defense_pct.mean().reset_index().sort_values('defense_pct', ascending=False)
    agg = agg[~agg.player.isin(have | {'Jarrian Jones'})]
    r = agg.iloc[0]
    row = dict(player=r.player, pos='CB' if r.position in ('CB', 'DB') else ('S' if r.position in ('S', 'FS', 'SS') else 'LB'), role='defense', starter=True, status='Active', rating=None,
               strengths=[f"plays {r.defense_pct*100:.0f}% of defensive snaps (nickel)"], weaknesses=[],
               source='nflverse snap counts (last 3 games): next most used defensive back or linebacker, filling the third corner spot')
    for f in sorted(glob.glob(f'{W}/hub/sports/nfl/games/*{team}*.json'), reverse=True):
        old = json.load(open(f)); lu = old.get('lineups') or {}
        hit = [x for s in ('away', 'home') for x in (lu.get(s) or []) if x.get('player') == r.player and x.get('rating') is not None]
        if hit: row['rating'] = hit[0]['rating']; row['strengths'] = hit[0].get('strengths') or row['strengths']; break
    L.append(row); json.dump(g, open(p, 'w'), ensure_ascii=False); print(team, r.player, r.position, round(r.defense_pct, 2), row['rating'])
