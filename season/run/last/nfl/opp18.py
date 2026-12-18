"""Dec 18: opposing preview picks in SEA@PHI (validate FAIL). FG Expert Consensus SEA -11.5 (Strong, tier +2.33u) and FG Spread Lead 3+ PHI +11.5
(Strong, tier +1.11u) are both on: same tier, more season units stays (A rule), so SEA -11.5 is the card pick in waiting and PHI +11.5 is would-be."""
import json
W = '/home/claude/season/nfl/dec18/out'
pc = f'{W}/preview/2026-12-18_2026-12-19_SEA-PHI_side_EXPERT_CONSENSUS.json'; ps = f'{W}/preview/2026-12-18_2026-12-19_SEA-PHI_side_spread.json'
c = json.load(open(pc)); s = json.load(open(ps))
c['summary'] = {'for': "Nine named experts from Action Network and CBS Sports back Seattle -11.5 and one takes Philadelphia. Seattle is 8-5 and won 38-10 over the Giants last week with five Sam Darnold touchdown passes, while Philadelphia starts Joe Milton III with Jalen Hurts on injured reserve and was shut out 27-0 at Indianapolis. Our model projects Seattle 22.4, Philadelphia 10.4, a 12.0 point margin against the 11.5 point spread, and Seattle's pass rush meets a Philadelphia line that gives up sacks often.",
                'against': "Action Network shows sharp action and PRO systems on Philadelphia, against 88% of tickets on Seattle. Our margin of 12.0 is only half a point past the number: Seattle covers in about half of 20,000 simulations. The total is 39, so a late Philadelphia score decides a lot of covers at this number."}
c['reasons'] = [dict(label='FG Expert Consensus', detail='9 named experts (Action Network 3, CBS Sports 6) on Seattle, 1 on Philadelphia', points=None, source='Action Network, CBS Sports', market='Spread')]
c['against'] = [dict(label='Sharp action', detail='Action Network spread sharp report: sharp action on Philadelphia', points=2, source='Action Network', market='Spread'),
                dict(label='PRO systems', detail='Action Network PRO systems on Philadelphia', points=1, source='Action Network', market='Spread')]
c['opposing'] = dict(with_='2026-12-18_2026-12-19_SEA-PHI_side_spread', kept=c['pick'], why='Same tier (Strong): FG Expert Consensus Strong has more season units (+2.33u) than FG Spread Lead 3+ Strong (+1.11u)')
s['shadow'] = True
s['conflict'] = dict(**{'with': 'SEA -11.5 (FG Expert Consensus, Strong)', 'kept': 'SEA -11.5', 'text': 'Opposing picks in one game: both Strong, and the FG Expert Consensus Strong tier has more season units (+2.33u) than FG Spread Lead 3+ Strong (+1.11u), so the card keeps SEA -11.5 and PHI +11.5 is a would-be pick'})
json.dump(c, open(pc, 'w'), ensure_ascii=False); json.dump(s, open(ps, 'w'), ensure_ascii=False)
gf = f'{W}/games/2026-12-19_SEA-PHI.json'; g = json.load(open(gf)); old = g['picks']['side']
wb = [x for x in old.get('would_be') or [] if not (x.get('rule') == 'EXPERT_CONSENSUS')]
wb.insert(0, dict(pick='PHI +11.5', rule='spread', tier='Strong', why=s['conflict']['text']))
g['picks']['side'] = dict(pick='SEA -11.5', price=str(c['price']), tier='Strong', rule_label='FG Expert Consensus', doc_id='2026-12-18_2026-12-19_SEA-PHI_side_EXPERT_CONSENSUS',
                          preview=True, as_of='2026-12-18', market='Spread', line_source='The Odds API median of books', summary=c['summary'], note=old.get('note'), would_be=wb)
for e in g.get('pick_history') or []:
    if e.get('as_of') == '2026-12-18' and e.get('market') == 'Spread':
        e['shadow'] = e.get('rule') != 'EXPERT_CONSENSUS'
json.dump(g, open(gf, 'w'), ensure_ascii=False)
print('SEA@PHI side now', g['picks']['side']['pick'])
