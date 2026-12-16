import json,glob,os
MW={
 'MIA-PHI':{'spread':"Philadelphia opened -3.5 at DraftKings (-4.5 at Action Network) and is down to -1.5. Joel Embiid (illness) missed Monday's loss to Portland and is day-to-day, and Action Network's sharp report shows sharp money on Miami's spread plus big money on the Heat moneyline (ESPN injury report; Action Network).",
            'total':"The total slipped from 238.5 to 237.5 (239.5 at Action Network open) with Embiid day-to-day; a small move (ESPN injury report)."},
 'CHI-CHA':{'total':"The total fell from 222.5 to 219.5 after Charlotte ruled out Ryan Kalkbrenner (hip) and Grayson Allen (concussion) Wednesday morning, and the sharp report shows sharp money on the Under while 86% of tickets are on the Over (ESPN injury report; Action Network)."},
 'CLE-NYK':{'spread':"New York opened -5.5 and is down to -1.5: the Knicks listed Jalen Brunson (illness), Karl-Anthony Towns (knee inflammation) and Josh Hart (shoulder sprain) as day-to-day and Miles McBride (groin) out on Wednesday's report, with OG Anunoby already out. The sharp report shows sharp money on Cleveland (ESPN injury report Nov 25; Action Network).",
            'total':"The total fell from 220.5 to 216.5 on the same Knicks injury news (Brunson, Towns and Hart day-to-day, McBride out); sharp money is on the Under while 82% of tickets are on the Over (ESPN injury report Nov 25; Action Network)."},
 'MIN-OKC':{'spread':"Oklahoma City opened -9.5 and is down to -1.5, an 8 point move. No new injury news was found in the ESPN feed or a web search: Oklahoma City has been without Chet Holmgren, Jalen Williams and Cason Wallace since Oct 25 and Aday Mara since Nov 20, and lost at Indiana Monday, while Minnesota is 13-5 without Anthony Edwards. The move is market driven: Action Network's sharp report shows sharp money on Minnesota with 59% of spread tickets also on Minnesota.",
            'total':"The total fell from 232.5 to 222.5 with no injury news found (ESPN feed and web search); the sharp report shows sharp money and PRO systems on the Under while 74% of tickets are on the Over, so the drop is sharp money driven (Action Network)."},
 'BKN-MIL':{'total':"The total rose from 229.5 to 234.5 (228.5 to 234 at Action Network) with no injury news found; Action Network's sharp report shows sharp money on the Over, so the rise is sharp money driven."},
 'SAC-GSW':{'spread':"Golden State moved from -5.5 to -6.5 after Sacramento listed Maxime Raynaud out (dislocated knee) Wednesday morning; Yaxel Lendeborg (illness) is still day-to-day for the Warriors (ESPN injury report).",
            'total':"The total dipped from 218.5 to 216.5; sharp money and PRO systems are on the Under (Action Network)."},
 'SAS-POR':{'spread':"San Antonio opened -4.5 and is down to -2.5: Victor Wembanyama (back) and De'Aaron Fox (lower leg bruise) are day-to-day after the Spurs ruled both out 90 minutes before Monday's win at Sacramento (ESPN). Sharp money is on San Antonio, which keeps the move small.",
            'total':"The total fell from 237.5 to 225.5, a 12 point drop, on the Wembanyama and Fox news (both day-to-day after sitting out Monday at Sacramento, ESPN); the sharp report shows sharp money on the Under (Action Network)."},
 'LAC-MEM':{'total':"The total dipped from 229.5 to 227.5; sharp money is on the Under (Action Network). No new injury news; Memphis is still without Cameron Boozer and Jerami Grant."},
}
def ld(f): d=json.load(open(f)); return d, d.get('data',d)
n=0
for f in sorted(glob.glob('final/sports_nba_games__2026-11-25_*.json')):
    d,g=ld(f); k=f.split('_')[-1][:-5]; did=f.split('__')[1][:-5]
    nf=f'newsout/{did}.json'
    if os.path.exists(nf):
        x=json.load(open(nf)); g['news']=x.get('news') or []
    mw=MW.get(k,{})
    g['move_why']={m:mw.get(m) for m in ('spread','total') if mw.get(m)} or {'spread':'No meaningful line move since the open.'}
    json.dump(d,open(f,'w'),indent=1); n+=1
# pick write ups: tie the move reason to picks in that market
for f in sorted(glob.glob('final/sports_nba_picks__2026-11-25_*.json')):
    d,x=ld(f); k=x['away']+'-'+x['home']; mw=MW.get(k,{})
    mk='total' if x['market']=='Total' else 'spread'
    t=mw.get(mk)
    if not t: continue
    s=x.setdefault('summary',{})
    # direction: did the number move toward this pick?
    pick=x['pick']
    if mk=='total':
        dropped = k not in ('BKN-MIL',)
        toward = pick.startswith('Under') == dropped
    else:
        toward = {'MIA-PHI':'Miami','CLE-NYK':'Cleveland','MIN-OKC':'Minnesota','SAC-GSW':'Golden State','SAS-POR':'Portland'}.get(k,'##') in pick
    key='for' if toward else 'against'
    if t not in (s.get(key) or ''):
        s[key]=(t+' '+(s.get(key) or '')).strip() if toward else ((s.get(key) or '').strip()+' '+t).strip()
    json.dump(d,open(f,'w'),indent=1)
print('games',n)
