"""Dec 7 game doc fixes: TJ Bass Out (name mismatch T.J. Bass), SEA OL backups (Lucas also Out), absence notes, side none text, Nelson note."""
import json
p = '/home/claude/season/nfl/dec07/out/games/2026-12-07_DAL-SEA.json'; g = json.load(open(p))
for x in g['lineups']['away']:
    if x['player'] == 'T.J. Bass':
        x.update(status='Out', backup='Tyler Booker', backup_rating=None, note='Knee surgery Dec 3, likely out for the regular season (Todd Archer, ESPN, via ESPN feed). Tyler Booker (ankle, Questionable; 40% of snaps over the last 3 games) is next.')
for x in g['lineups']['home']:
    if x['player'] == 'Anthony Bradford':
        x.update(backup='Beau Stephens', backup_rating=None, note='Knee procedure, out for the season (Macdonald via FOX 13, Dec 6). RT Abraham Lucas (ankle) is also Out; Bobby Hart (40% of snaps over the last 3 games) is the next tackle.')
adj = g['model'].setdefault('adjustments', [])
adj[:] = [a for a in adj if a.get('team') != 'SEA' or 'Bradford' not in a.get('reason', '')]
adj += [dict(team='SEA', out=['Anthony Bradford', 'Abraham Lucas'], effect='unit rating only', reason='OL Anthony Bradford (season) and RT Abraham Lucas Out; Beau Stephens and Bobby Hart next; Pass block rating lower, not in the points model'),
        dict(team='DAL', out=['T.J. Bass'], effect='unit rating only', reason='OL T.J. Bass Out (knee surgery); Tyler Booker (ankle, Questionable) next; not in the points model'),
        dict(team='DAL', out=['Jake Ferguson', 'KaVontae Turpin', 'Jonathan Mingo'], effect='0 pts', reason='TE Ferguson and WRs Turpin and Mingo Out; Ferguson had already left the snap based lineup (Brevyn Spann-Ford starts), so the ratings already reflect most of it; not in the points model')]
g['picks']['side']['none'] = ("No rule tier that is on fits: the Seattle moneyline is priced longer than the favorite rule allows, and every spread and moneyline fit is in a tier that is off. "
    "Would-be fits (tiers off): SEA -6 (spread, Strong); DAL +6 (NFL_REST_SP, Lean); DAL ML (MODEL_ONLY_MONEYLINE, Lean); SEA -6.5 (EXPERT_CONSENSUS, Lean).")
g['notes'] = [n for n in g['notes'] if not n.startswith('Trade: SEA G Quenton Nelson')] + ['Trade: SEA G Quenton Nelson (acquired from IND Oct 27) practiced fully Friday and is active (Seahawks official site via ESPN feed Dec 5); already in the ratings.',
    'Absences: DAL TE Jake Ferguson, WR KaVontae Turpin, WR Jonathan Mingo, G T.J. Bass, DT LT Overton Out; SEA RT Abraham Lucas, G Anthony Bradford, DT Jarran Reed, RB Jadarian Price Out (final reports via ESPN feed Dec 4 to 7).']
json.dump(g, open(p, 'w'), ensure_ascii=False); print('fixed')
