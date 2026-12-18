import json,glob
ST={'Jet Greaves':'Confirmed (Daily Faceoff and RotoWire)','Andrei Vasilevskiy':'Confirmed (RotoWire; Likely on Daily Faceoff)','Connor Hellebuyck':'Confirmed (Daily Faceoff and RotoWire)','Joonas Korpisalo':'Confirmed (Daily Faceoff and RotoWire)','Logan Thompson':'Likely (RotoWire Expected; Unconfirmed on Daily Faceoff)','Leevi Meriläinen':'Confirmed (Daily Faceoff and RotoWire)','Ilya Nabokov':'Confirmed (Daily Faceoff and RotoWire)','Ilya Sorokin':'Confirmed (Daily Faceoff and RotoWire)'}
ADD={('CBJ-TBL','home','Emil Lilleberg'):{'player':'Victor Hedman','pos':'D','starter':True,'status':'Expected (dressed Nov 29; not on the ESPN injury list)','rating':50,'strengths':[]},
     ('NJD-NYR','away','Brett Pesce'):{'player':'Vladislav Kolyachonok','pos':'D','starter':True,'status':'Expected (dressed in place of Declan Chisholm on Nov 26)','rating':50,'strengths':[]}}
for f in sorted(glob.glob('lu7/nhl/*.json')):
    lu=json.load(open(f)); k=f.split('/')[-1]; gk=k[11:-5]
    for s in ('away','home'):
        L=lu['lineups'][s]
        for p in L:
            if p['pos']=='G' and p['player'] in ST: p['status']=ST[p['player']]
            a=ADD.get((gk,s,p['player']))
            if a and not any(x['player']==a['player'] for x in L):
                p['starter']=False; p['backup']=a['player']; p['backup_rating']=a['rating']; L.append(a)
        st=[p for p in L if p.get('starter')]
        print(gk,s,len(st),sum(p['pos']=='G' for p in st),[p['player'] for p in L if not p.get('starter')])
    g=json.load(open('out/sports__nhl__games__'+k)); g['lineups']=lu['lineups']; g['lineups_source']=lu.get('lineups_source')
    json.dump(g,open('out/sports__nhl__games__'+k,'w'),indent=1)
# accent fix: ESPN box scores spell Lekkerimaki without the umlaut; the prop doc uses Lekkerimäki
f='out/sports__nhl__games__2026-12-07_WSH-VAN.json'; g=json.load(open(f)); L=g['lineups']['home']
L[:]=[p for p in L if not (p['player']=='Jonathan Lekkerimäki' and p.get('note','').startswith('Prop player'))]
for p in L:
    if p['player']=='Jonathan Lekkerimaki': p['player']='Jonathan Lekkerimäki'
json.dump(g,open(f,'w'),indent=1)
