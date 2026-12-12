"""Dec 1 (rerun Dec 4): JAX and HOU defenses had only 2 CBs with snaps in the last 3 games (JAX lost CB Jarrian Jones for the season), so the
11th defensive starter is the next most used defensive back or linebacker over the last 3 games (nflverse snap counts)."""
import json, nflreadpy as nfl
W='/home/claude/season/nfl/dec06r2'
SC=nfl.load_snap_counts([2026]).to_pandas(); SC=SC[SC.game_type=='REG']
for gid, side, team in (('2026-12-06_JAX-CHI','away','JAX'),('2026-12-06_HOU-PIT','away','HOU')):
    p=f'{W}/out/games/{gid}.json'; g=json.load(open(p)); L=g['lineups'][side]
    have={x['player'] for x in L}
    gone={'Jarrian Jones','Walker Little'}
    t=SC[SC.team==team]; wk=sorted(t.week.unique())[-3:]; t=t[t.week.isin(wk)]
    agg=t[t.position.isin(['CB','S','FS','SS','DB','LB','ILB','OLB','MLB'])].groupby(['player','position']).defense_pct.mean().reset_index().sort_values('defense_pct',ascending=False)
    agg=agg[~agg.player.isin(have|gone)]
    r=agg.iloc[0]
    L.append(dict(player=r.player,pos='CB' if r.position in ('CB','DB') else ('S' if r.position in ('S','FS','SS') else 'LB'),role='defense',starter=True,status='Active',rating=None,
                  strengths=[f"plays {r.defense_pct*100:.0f}% of defensive snaps (nickel)"],weaknesses=[],source='nflverse snap counts (last 3 games): next most used defensive back or linebacker, filling the third corner spot'))
    json.dump(g,open(p,'w'),ensure_ascii=False); print(team, r.player, r.position, round(r.defense_pct,2))
