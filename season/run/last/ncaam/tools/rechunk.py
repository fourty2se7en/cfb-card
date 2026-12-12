import json,glob,os,re
done=set()
for f in glob.glob('c/c_00.json'): done|={o['path'] for o in json.load(open(f))}
allops=[]
for f in sorted(glob.glob('c/c_*.json')): allops+=json.load(open(f))
def dedup(s):
    if not s: return s
    for k in ('for','against'):
        t=s.get(k) or ''
        if 'In the market, the total opened' in t: t=re.sub(r' The total opened [\d.]+ and is now [\d.]+, a move toward the (Over|Under)\.','',t)
        if 'In the market, the spread opened' in t: t=re.sub(r' The spread opened \S+ \S+ and is now \S+ \S+, a move toward \S+\.','',t)
        s[k]=t
    return s
for o in allops:
    d=o['data']
    if '/picks/' in o['path']: d['summary']=dedup(d.get('summary'))
    else:
        for mk,p in (d.get('picks') or {}).items():
            if isinstance(p,dict) and p.get('summary'): dedup(p['summary'])
rem=[o for o in allops if o['path'] not in done]
card=[o for o in rem if '/picks/' in o['path'] and not o['data'].get('shadow')]
games=[o for o in rem if '/games/' in o['path']]
sh=[o for o in rem if '/picks/' in o['path'] and o['data'].get('shadow')]
def chunk(lst,lim=30000):
    ch=[];cur=[];b=0
    for o in lst:
        l=len(json.dumps(o,separators=(',',':'),ensure_ascii=False))
        if cur and (len(cur)>=50 or b+l>lim): ch.append(cur);cur=[];b=0
        cur.append(o);b+=l
    if cur: ch.append(cur)
    return ch
CH=chunk(card)+chunk(games)+chunk(sh)
os.makedirs('r',exist_ok=True)
for f in glob.glob('r/*'): os.remove(f)
for n,c in enumerate(CH): open(f'r/r_{n:02d}.json','w').write(json.dumps(c,separators=(',',':'),ensure_ascii=False))
print(len(card),len(games),len(sh))
for n,c in enumerate(CH): print(n,len(c),c[0]['path'][-30:],len(json.dumps(c,separators=(',',':'),ensure_ascii=False)))
