"""ESPN data for every Season Cards sport (Trina A27, Nov 12 2026). Runs in GitHub Actions (season.yml); no login needed.

    python3 season/espn_pull.py <kind> [sports] [YYYY-MM-DD Phoenix]
    kind: finals  yesterday's scoreboard with period scores plus trimmed box scores (grading, game logs, backtests)
          slate   today's scoreboard, injuries, standings, rankings, transactions (pick inputs)
          ahead   scoreboards for the next 7 Phoenix days (Upcoming games on Season Cards; Trina Nov 19, B161)
          news    today's game previews, game news, injuries and league headlines (Trina Nov 24, A92: why a line moved)
          weather football only (nfl, fbs): Open-Meteo forecast at kickoff for every outdoor game today and the next 2 days
                  (Trina Nov 29: the prop and game models must account for weather). Writes weather.json.gz per game day.
Writes season/data/espn/<sport>/<date>/<name>.json.gz. A missing feed is skipped, never fatal."""
import datetime as dt, gzip, json, sys, time
from pathlib import Path
import requests

PHX = dt.timezone(dt.timedelta(hours=-7))
SP = {'nba': ('basketball/nba', ''), 'nhl': ('hockey/nhl', ''), 'nfl': ('football/nfl', ''), 'fbs': ('football/college-football', '80'),
      'ncaam': ('basketball/mens-college-basketball', '50'), 'ncaaw': ('basketball/womens-college-basketball', '50')}
S = requests.Session(); S.headers['User-Agent'] = 'season-cards-data/1.0'
BASE = Path(__file__).resolve().parent / 'data' / 'espn'


def j(url):
    for i in range(3):
        try:
            r = S.get(url, timeout=30)
            if r.ok: return r.json()
            if r.status_code in (400, 404): return None
        except requests.RequestException: pass
        time.sleep(1 + i)
    return None


def save(sport, day, name, obj):
    if obj is None: return 0
    d = BASE / sport / day; d.mkdir(parents=True, exist_ok=True)
    with gzip.open(d / f'{name}.json.gz', 'wt') as z: json.dump(obj, z, separators=(',', ':'))
    return 1


def trim_summary(s):
    """Keep what grading, game logs and props need: teams, scores, period scores, team stats, player stats."""
    hdr = (s.get('header') or {}).get('competitions', [{}])[0]
    return dict(id=(s.get('header') or {}).get('id'), status=((hdr.get('status') or {}).get('type') or {}).get('name'),
                competitors=[dict(home_away=c.get('homeAway'), abbr=(c.get('team') or {}).get('abbreviation'), location=(c.get('team') or {}).get('location'),
                                  score=c.get('score'), linescores=[x.get('displayValue') for x in c.get('linescores', [])]) for c in hdr.get('competitors', [])],
                teams=(s.get('boxscore') or {}).get('teams'), players=(s.get('boxscore') or {}).get('players'))


def finals(sport, day):
    path, grp = SP[sport]; yday = (dt.date.fromisoformat(day) - dt.timedelta(days=1)).isoformat()
    sb = j(f"https://site.api.espn.com/apis/site/v2/sports/{path}/scoreboard?dates={yday.replace('-','')}&limit=500" + (f'&groups={grp}' if grp else ''))
    if not sb: return 0
    save(sport, yday, 'scoreboard_final', sb); n = 0; box = {}
    for e in sb.get('events', []):
        if ((e.get('status') or {}).get('type') or {}).get('state') != 'post': continue
        s = j(f'https://site.api.espn.com/apis/site/v2/sports/{path}/summary?event={e["id"]}')
        if s: box[e['id']] = trim_summary(s); n += 1
    save(sport, yday, 'boxscores', box)
    return n


def slate(sport, day):
    path, grp = SP[sport]; n = 0
    n += save(sport, day, 'scoreboard', j(f"https://site.api.espn.com/apis/site/v2/sports/{path}/scoreboard?dates={day.replace('-','')}&limit=500" + (f'&groups={grp}' if grp else '')))
    n += save(sport, day, 'injuries', j(f'https://site.api.espn.com/apis/site/v2/sports/{path}/injuries'))
    n += save(sport, day, 'standings', j(f'https://site.web.api.espn.com/apis/v2/sports/{path}/standings'))
    if sport in ('fbs', 'ncaam', 'ncaaw'): n += save(sport, day, 'rankings', j(f'https://site.api.espn.com/apis/site/v2/sports/{path}/rankings'))
    if sport in ('nba', 'nhl', 'nfl'): n += save(sport, day, 'transactions', j(f'https://site.api.espn.com/apis/site/v2/sports/{path}/transactions'))
    return n


def ahead(sport, day, days=7):
    path, grp = SP[sport]; n = 0; d0 = dt.date.fromisoformat(day)
    for i in range(1, days + 1):
        d = (d0 + dt.timedelta(days=i)).isoformat()
        n += save(sport, d, 'scoreboard_ahead', j(f"https://site.api.espn.com/apis/site/v2/sports/{path}/scoreboard?dates={d.replace('-','')}&limit=500" + (f'&groups={grp}' if grp else '')))
    return n


def trim_news(s):
    """Per game: the preview article, linked news, both teams' injury lists and the line history ESPN shows."""
    art = s.get('article') or {}
    news = [dict(h=a.get('headline'), d=a.get('description'), t=a.get('published'), u=((a.get('links') or {}).get('web') or {}).get('href'))
            for a in ((s.get('news') or {}).get('articles') or [])[:8]]
    inj = []
    for t in s.get('injuries') or []:
        ab = (t.get('team') or {}).get('abbreviation')
        for x in t.get('injuries') or []:
            inj.append(dict(team=ab, player=((x.get('athlete') or {}).get('displayName')), status=x.get('status'),
                            detail=((x.get('details') or {}).get('type') or '') + (' ' + (x.get('details') or {}).get('detail', '') if (x.get('details') or {}).get('detail') else ''),
                            date=x.get('date')))
    return dict(preview=dict(h=art.get('headline'), d=art.get('description'), type=art.get('type'), t=art.get('published') or art.get('lastModified'), story=(art.get('story') or '')[:4000]) if art else None,
                news=news, injuries=inj, notes=[n.get('headline') for n in (s.get('header') or {}).get('competitions', [{}])[0].get('notes', []) if n.get('headline')])


def depth(sport, day):
    """Depth charts (Nov 25, validate lineups): every team playing in the next 7 Phoenix days (football; works for any sport ESPN serves).
    Uses the core API depthcharts (athletes as $ref) plus the site roster to resolve names and positions."""
    path, grp = SP[sport]; teams = {}
    import datetime as dt
    d0 = dt.date.fromisoformat(day)
    for k in range(7):
        dd = (d0 + dt.timedelta(days=k)).strftime('%Y%m%d')
        sb = j(f"https://site.api.espn.com/apis/site/v2/sports/{path}/scoreboard?dates={dd}&limit=500" + (f'&groups={grp}' if grp else ''))
        for e in (sb or {}).get('events', []):
            for c in ((e.get('competitions') or [{}])[0].get('competitors') or []):
                t = c.get('team') or {}
                if t.get('id'): teams[t['id']] = t.get('abbreviation')
    lg, ln = path.split('/')
    out = {}
    for tid, ab in teams.items():
        dc = j(f'https://site.api.espn.com/apis/site/v2/sports/{path}/teams/{tid}/depthcharts')
        ro = j(f'https://site.api.espn.com/apis/site/v2/sports/{path}/teams/{tid}/roster')
        names = {}
        for grp_ in (ro or {}).get('athletes', []) or []:
            for a in (grp_.get('items') if isinstance(grp_, dict) and 'items' in grp_ else [grp_]):
                if isinstance(a, dict) and a.get('id'): names[str(a['id'])] = dict(n=a.get('displayName'), pos=(a.get('position') or {}).get('abbreviation'),
                                                                               status=((a.get('injuries') or [{}])[0] or {}).get('status'))
        if not ((dc or {}).get('depthchart') or (dc or {}).get('items')):   # college: core API depth chart, athletes as $ref ids
            yr = int(day[:4]) if int(day[5:7]) >= 7 else int(day[:4]) - 1
            core = j(f'https://sports.core.api.espn.com/v2/sports/{lg}/leagues/{ln}/seasons/{yr}/teams/{tid}/depthcharts?limit=50')
            items = []
            for it in (core or {}).get('items', []):
                pos = {}
                for k2, v2 in (it.get('positions') or {}).items():
                    pos[k2] = {'athletes': [dict(athlete=dict(id=str((x.get('athlete') or {}).get('$ref', '')).rstrip('/').split('/')[-1].split('?')[0]), rank=x.get('rank'))
                                            for x in (v2.get('athletes') or [])]}
                items.append(dict(name=it.get('name'), positions=pos))
            dc = {'items': items}
        charts = []
        for ch in (dc or {}).get('depthchart', []) or (dc or {}).get('items', []) or []:
            pos = {}
            for k, v in (ch.get('positions') or {}).items():
                pos[k] = [dict(id=str((x.get('athlete') or {}).get('id') or x.get('id') or ''), n=(x.get('athlete') or {}).get('displayName') or x.get('displayName') or (names.get(str((x.get('athlete') or {}).get('id') or '')) or {}).get('n'), rank=x.get('rank'))
                          for x in (v.get('athletes') or [])]
            charts.append(dict(name=ch.get('name'), positions=pos))
        out[ab or tid] = dict(id=tid, charts=charts, roster=names)
    return save(sport, day, 'depth', out) and len(out)


def news(sport, day):
    """Today's slate: one summary per game (preview, game news, injuries) plus the league's latest headlines."""
    path, grp = SP[sport]; out = {}
    sb = j(f"https://site.api.espn.com/apis/site/v2/sports/{path}/scoreboard?dates={day.replace('-','')}&limit=500" + (f'&groups={grp}' if grp else ''))
    for e in (sb or {}).get('events', []):
        s = j(f'https://site.api.espn.com/apis/site/v2/sports/{path}/summary?event={e["id"]}')
        if s:
            c = (e.get('competitions') or [{}])[0]
            out[e['id']] = dict(teams=[(x.get('team') or {}).get('abbreviation') for x in c.get('competitors', [])], **trim_news(s))
    lg = j(f'https://site.api.espn.com/apis/site/v2/sports/{path}/news?limit=50')
    out['_league'] = [dict(h=a.get('headline'), d=a.get('description'), t=a.get('published'),
                           teams=[(c.get('team') or {}).get('abbreviation') or c.get('description') for c in a.get('categories', []) if c.get('type') == 'team'])
                      for a in (lg or {}).get('articles', [])]
    return save(sport, day, 'news', out) and len(out)


STATES = {'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas', 'CA': 'California', 'CO': 'Colorado', 'CT': 'Connecticut', 'DE': 'Delaware', 'DC': 'District of Columbia', 'FL': 'Florida', 'GA': 'Georgia', 'HI': 'Hawaii', 'ID': 'Idaho', 'IL': 'Illinois', 'IN': 'Indiana', 'IA': 'Iowa', 'KS': 'Kansas', 'KY': 'Kentucky', 'LA': 'Louisiana', 'ME': 'Maine', 'MD': 'Maryland', 'MA': 'Massachusetts', 'MI': 'Michigan', 'MN': 'Minnesota', 'MS': 'Mississippi', 'MO': 'Missouri', 'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada', 'NH': 'New Hampshire', 'NJ': 'New Jersey', 'NM': 'New Mexico', 'NY': 'New York', 'NC': 'North Carolina', 'ND': 'North Dakota', 'OH': 'Ohio', 'OK': 'Oklahoma', 'OR': 'Oregon', 'PA': 'Pennsylvania', 'RI': 'Rhode Island', 'SC': 'South Carolina', 'SD': 'South Dakota', 'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah', 'VT': 'Vermont', 'VA': 'Virginia', 'WA': 'Washington', 'WV': 'West Virginia', 'WI': 'Wisconsin', 'WY': 'Wyoming'}
GEO = Path(__file__).resolve().parent / 'data' / 'weather' / 'geo.json'


def geocode(city, state, country):
    """Open-Meteo geocoding by venue city, cached in season/data/weather/geo.json."""
    cache = json.loads(GEO.read_text()) if GEO.exists() else {}
    key = f'{city}|{state}|{country}'
    if key in cache: return cache[key]
    r = j('https://geocoding-api.open-meteo.com/v1/search?count=10&language=en&format=json&name=' + requests.utils.quote(city or ''))
    hit = None
    for x in (r or {}).get('results', []):
        if country in ('USA', 'United States', None, '') and x.get('country_code') != 'US': continue
        if state and x.get('admin1') not in (state, STATES.get(state)):
            continue   # ESPN gives the two letter state; Open-Meteo admin1 is the full state name
        hit = x; break
    if not hit:
        for x in (r or {}).get('results', []):
            if country in ('USA', 'United States') and x.get('country_code') != 'US': continue
            hit = x; break
    val = [hit['latitude'], hit['longitude']] if hit else None
    cache[key] = val; GEO.parent.mkdir(parents=True, exist_ok=True); GEO.write_text(json.dumps(cache, indent=0, sort_keys=True))
    return val


def weather(sport, day, days=2):
    """Kickoff-hour weather for outdoor football games: temp F, wind and gusts mph, rain chance and amount, snow.
    Kickoff hour plus the next 3 hours: wind and rain are averaged, gusts and rain chance take the highest hour."""
    if sport not in ('nfl', 'fbs'): return 0
    path, grp = SP[sport]; n = 0; d0 = dt.date.fromisoformat(day)
    for i in range(days + 1):
        d = (d0 + dt.timedelta(days=i)).isoformat(); out = {}
        sb = j(f"https://site.api.espn.com/apis/site/v2/sports/{path}/scoreboard?dates={d.replace('-','')}&limit=500" + (f'&groups={grp}' if grp else ''))
        for e in (sb or {}).get('events', []):
            c = (e.get('competitions') or [{}])[0]; v = c.get('venue') or {}; a = v.get('address') or {}
            teams = {x.get('homeAway'): (x.get('team') or {}).get('abbreviation') for x in c.get('competitors', [])}
            rec = dict(event=e['id'], away=teams.get('away'), home=teams.get('home'), kickoff=e.get('date'),
                       venue=v.get('fullName'), city=a.get('city'), state=a.get('state'), indoor=bool(v.get('indoor')))
            if rec['indoor']:
                rec['source'] = 'ESPN venue: indoor or roof'; out[e['id']] = rec; continue
            ll = geocode(a.get('city'), a.get('state'), a.get('country') or 'USA')
            if not ll:
                rec['error'] = 'venue city not geocoded'; out[e['id']] = rec; continue
            k = dt.datetime.fromisoformat(e['date'].replace('Z', '+00:00')).strftime('%Y-%m-%dT%H:00')
            f = j('https://api.open-meteo.com/v1/forecast?latitude=%.4f&longitude=%.4f&hourly=temperature_2m,precipitation_probability,'
                  'precipitation,snowfall,wind_speed_10m,wind_gusts_10m&temperature_unit=fahrenheit&wind_speed_unit=mph'
                  '&precipitation_unit=inch&timezone=UTC&past_days=1&forecast_days=4' % tuple(ll))
            h = (f or {}).get('hourly') or {}; t = h.get('time') or []
            if k not in t:
                rec['error'] = 'kickoff hour not in forecast'; out[e['id']] = rec; continue
            ix = list(range(t.index(k), min(t.index(k) + 4, len(t))))
            g = lambda key: [h.get(key)[x] for x in ix if (h.get(key) or [None])[x] is not None] if h.get(key) else []
            mean = lambda xs: round(sum(xs) / len(xs), 2) if xs else None
            rec.update(lat=ll[0], lon=ll[1], temp_f=mean(g('temperature_2m')), wind_mph=mean(g('wind_speed_10m')),
                       gust_mph=max(g('wind_gusts_10m') or [0]) or None, rain_pct=max(g('precipitation_probability') or [0]),
                       rain_in_hr=mean(g('precipitation')), snow_in_hr=mean(g('snowfall')),
                       source='Open-Meteo forecast, kickoff hour plus 3 hours', read_utc=dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ'))
            out[e['id']] = rec
            time.sleep(0.3)
        n += save(sport, d, 'weather', out) and len(out)
    return n


if __name__ == '__main__':
    kind = sys.argv[1]; sports = [s for s in (sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] else SP) if s in SP]
    day = sys.argv[3] if len(sys.argv) > 3 else dt.datetime.now(PHX).strftime('%Y-%m-%d')
    for s in sports:
        try: print(s, kind, {'finals': finals, 'ahead': ahead, 'news': news, 'depth': depth, 'weather': weather}.get(kind, slate)(s, day))
        except Exception as e: print(s, kind, 'error', type(e).__name__, str(e)[:120])
