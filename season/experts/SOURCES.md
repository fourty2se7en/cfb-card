# Expert picks: sources and how each run collects them (Trina, Dec 1 2026)

Every run, every sport, reads these sources in its own Chrome tab and saves the output to `<work>/experts_raw/` as text files.
Then: `REPO=/home/claude/cfb-card READ_AT="<date time> Phoenix" python3 season/experts/experts.py build <sport> <date> <work>/experts_raw /tmp/hub <work>/experts_out`
and add the outputs to the ledger (experts docs, FG Expert Consensus picks, game_patch, pick_patch; see experts.py).

Line format for every snippet: `SOURCE|AWAY @ HOME (any names)|Spread|Moneyline|Total|PICK (price)|EXPERT NAME|URL|RECORD`.
Props are skipped (game markets only). A source with no picks today is fine: note it in the run report.

| Sport | Action Network | CBS Sports | Covers | VSiN | ESPN | Others |
|---|---|---|---|---|---|---|
| NBA | game pages (existing step) | cbssports.com/nba/expert-picks/ | covers.com/picks/nba | vsin.com/nba/ daily "Best Bets" article | espn.com/espn/betting (picks articles) | RotoWire best bets, Pickswise |
| NHL | game pages | cbssports.com/nhl/expert-picks/ | covers.com/picks/nhl | vsin.com/nhl/ daily article | ESPN betting articles | RotoWire, Pickswise |
| NCAAM | game pages | cbssports.com/college-basketball/expert-picks/ | covers.com/picks/ncaab | vsin.com/college-basketball/ (Burke, Peterson) | ESPN betting | RotoWire CBB best bets |
| NCAAW | game pages | cbssports.com/womens-college-basketball/ (articles) | covers.com/picks/ncaaw if posted | VSiN if posted | ESPN | none regular |
| NFL | game pages | cbssports.com/nfl/picks/experts/against-the-spread/ (8 named experts) | covers.com/picks/nfl | vsin.com/nfl/ (Makinen, Burke, others) | espn.com/nfl/picks (expert picks grid) | Pickswise, FOX |
| FBS | game pages | cbssports.com/college-football/picks/experts/ | covers.com/picks/ncaaf | vsin.com/college-football/ | espn.com/college-football/picks | Pickswise |

CBS individual SportsLine picks are subscriber only: take the free CBS Sports staff pick (spread and total per game) and, for
football, the free named expert grid. VSiN "Pro" articles show the free part only: take the picks shown in the article headings.

## Snippets (Chrome javascript_tool on the page; copy the returned lines into the raw folder)

CBS basketball and hockey expert-picks page -> `lines_cbs.txt` (NHL picks are team plus moneyline price; the parser reads them as moneyline):
```js
var L=(document.querySelector('main')||document.body).innerText.split('\n').map(s=>s.trim()).filter(Boolean);var out=[];
for(var i=2;i<L.length;i++){if(/^\d{1,2}:\d{2}\s*[ap]m$/i.test(L[i])){var a=L[i-2],h=L[i-1],n=0;
 for(var j=i+1;j<L.length&&n<2&&!/^\d{1,2}:\d{2}\s*[ap]m$/i.test(L[j]);j++){var s=L[j];
  if(/^[ou] ?\d+(\.\d)?$/i.test(s)){out.push(['CBS',a+' @ '+h,'Total',(s[0].toLowerCase()=='o'?'Over ':'Under ')+s.replace(/^[ou] ?/i,''),'CBS Sports staff'].join('|'));n++}
  else if(/^[A-Z][A-Za-z0-9.&' ]{1,24} ([+-]\d+(\.\d)?|PK)$/.test(s)){out.push(['CBS',a+' @ '+h,'Spread',s,'CBS Sports staff'].join('|'));n++}}}}
window._x=out; out.length   // then read window._x.slice(0,40).join('\n'), slice(40,80) ... (output is cut near 2,000 characters)
```

Covers picks page (covers.com/picks/<sport>) -> `lines_covers.txt` (fetches every matchup picks page, game markets only):
```js
var links=[...new Set([...document.querySelectorAll('a')].map(a=>a.pathname).filter(p=>/\/matchup\/\d+\/picks/.test(p)))];var out=[];
for(const l of links){const h=await fetch(l).then(r=>r.text());const d=new DOMParser().parseFromString(h,'text/html');
 const gm=(d.title.match(/^(.*?) vs (.*?) Picks/)||[]);
 const els=[...d.querySelectorAll('*')].filter(e=>e.children.length<40&&/Pick Made/i.test(e.textContent)&&/Analyst|Expert|Editor|Writer|Contributor/i.test(e.textContent)&&e.textContent.length<1500);
 const cards=els.filter(e=>!els.some(o=>o!==e&&e.contains(o)));
 for(const c of cards){const x=[...c.querySelectorAll('*')].map(e=>e.textContent.replace(/\s+/g,' ').trim()).filter(Boolean);
  const pk=x.find(v=>/\((?:[+-]\d{3,4}|EVEN)\)$/.test(v)&&v.length<90)||'';
  const m=pk.match(/^(Spread|Moneyline|Total|Game Total|Total Goals|Total Points|Over\/Under|Puck Line|Run Line) (.*)$/);if(!m)continue;
  if(/^Total/.test(m[1])&&!/^(Over|Under|o|u)\s?\d/i.test(m[2]))continue;
  const leaf=[...c.querySelectorAll('*')].filter(e=>!e.children.length).map(e=>e.textContent.trim()).filter(Boolean);
  const iA=leaf.findIndex(v=>/Analyst|Expert|Editor|Writer|Contributor/i.test(v));
  out.push(['COVERS',(gm[1]||'')+' @ '+(gm[2]||''),/^Total|Over/.test(m[1])?'Total':(/Puck|Run/.test(m[1])?'Spread':m[1]),m[2],iA>0?leaf[iA-1]:'','https://www.covers.com'+l].join('|'))}}
window._x=out; out.length
```

VSiN, RotoWire, ESPN and other articles -> `lines_vsin.txt` etc. Open today's article (the sport's VSiN page lists it by date),
then list the headings that hold picks and write one line per side or total pick:
```js
[...document.querySelectorAll('article h2, article h3, article strong, main h2, main h3')].map(e=>e.innerText.trim())
  .filter(x=>/[+-]\d|over|under|ML|\(/i.test(x)).join('\n')
```
Line: `VSIN|Knicks @ Bulls|Spread|Bulls +8.5 (-112)|Zachary Cohen|<article url>`. Skip player props and parlays.

Action Network: unchanged; the run's existing expert step writes sports/<sport>/experts docs, and experts.py reads them from /tmp/hub.

## In the model
- Every game doc gets `experts` (all sources) and `experts_consensus` (per market: side, experts for and against, sources).
- Every other pick gets an Experts line: in Why when more named experts back it than oppose it, else in Against.
- New rule FG Expert Consensus (key EXPERT_CONSENSUS) in every sport: named experts from two or more sources agree on a side
  or total. Tiers by net agreement: Strong 5+, Solid 3 to 4, Lean 2. It started Dec 1 with no record, so every tier is off and
  logs would-be picks; a tier turns on by A58 (sport minimum of graded picks, green units). Graded like every pick at the close.
- Expert records (to build, B240): grade experts docs nightly with the picks so each source and expert builds its own record.
