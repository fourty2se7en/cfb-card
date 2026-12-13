"""Starting QB per team per 2026 NFL game from the repo ESPN box scores (first passer listed; most attempts as a check)."""
import gzip, json, glob, os, csv
B = '/home/claude/cfb-card/season/data/espn/nfl'
rows = []; seen = set()
for d in sorted(os.listdir(B)):
    f = f'{B}/{d}/boxscores.json.gz'
    if not os.path.exists(f): continue
    for gid, g in json.load(gzip.open(f)).items():
        if g.get('status') != 'STATUS_FINAL' or gid in seen: continue
        seen.add(gid)
        comp = {c['home_away']: c for c in g['competitors']}
        st = {}
        for p in g.get('players', []):
            t = p['team']['abbreviation']
            for s in p['statistics']:
                if s['name'] != 'passing': continue
                ath = s['athletes']
                if not ath: continue
                first = ath[0]['athlete']['displayName']
                most = max(ath, key=lambda a: int(a['stats'][0].split('/')[1]) if '/' in a['stats'][0] else 0)['athlete']['displayName']
                st[t] = (first, most)
        a, h = comp['away']['abbr'], comp['home']['abbr']
        rows.append(dict(espn_id=gid, date=d, away=a, home=h, away_score=int(comp['away']['score']), home_score=int(comp['home']['score']),
                         qb_a=st.get(a, ('', ''))[0], qb_a_most=st.get(a, ('', ''))[1], qb_h=st.get(h, ('', ''))[0], qb_h_most=st.get(h, ('', ''))[1]))
rows.sort(key=lambda r: r['date'])
with open('/home/claude/season/nfl/a115/starters.csv', 'w', newline='') as fo:
    w = csv.DictWriter(fo, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), 'final games', rows[0]['date'], rows[-1]['date'])
print(sum(r['qb_a'] != r['qb_a_most'] or r['qb_h'] != r['qb_h_most'] for r in rows), 'games where first-listed != most attempts')
