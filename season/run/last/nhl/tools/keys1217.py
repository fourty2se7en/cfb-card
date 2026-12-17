import json,glob
L={'TOT2':'FG Contrarian Total','P1O':'1P Over 1.5','ML1':'FG Signal Moneyline'}
for f in glob.glob('/home/claude/season/nhl/dec17/out/sports__nhl__picks__*.json'):
    x=json.load(open(f)); ch=False
    for r in (x.get('reasons') or [])+(x.get('against') or []):
        for k in ('detail','label','source'):
            v=r.get(k)
            if isinstance(v,str):
                n=v
                for a,b in L.items(): n=n.replace(a+' ',b+' ') if k!='source' else (b if n==a else n)
                if n!=v: r[k]=n; ch=True
    tb=x.get('tier_basis')
    if tb and 'TOT2' in tb: x['tier_basis']=tb.replace('TOT2','the Contrarian Total rule'); ch=True
    if x.get('note') and ('TOT2' in x['note'] or 'ML1' in x['note'] or 'P1O' in x['note']):
        if x.get('shadow'): x['note']=f"Would-be pick: the {x['tier']} tier of {x.get('rule_label') or 'this rule'} is off; logged and graded, not shown as a pick."
        else: x['note']=f"Card pick: the {x['tier']} tier of {x.get('rule_label')} is on."
        ch=True
    if ch: json.dump(x,open(f,'w'),indent=1); print('fixed',f[-45:])
