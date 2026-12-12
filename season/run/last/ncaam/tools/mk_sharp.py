import json,re
T='/home/claude/season/ncaam/dec11/tools'
S=json.load(open(T+'/splits.json'))
AB={tuple(v['anab']):k for k,v in S.items()}
LBL=['Sharp Action','Big Money','PRO Systems','Model Projections','Top Experts']
txt=open('/home/claude/season/ncaam/dec11/an/sharp_dec11.txt').read()
SH={};miss=[]
for sec,name in (('spread','## NCAAM SPREAD'),('total','## NCAAM TOTAL'),('ml','## NCAAM ML')):
    for l in txt.split(name)[1].split('\n## ')[0].splitlines()[1:]:
        m=re.match(r'(\S+)@(\S+) ((?:\d\d ?){5})$',l.strip())
        if not m: continue
        k=AB.get((m[1],m[2]))
        if not k: miss.append(l); continue
        v=S[k]
        for j,s2 in enumerate(m[3].split()):
            for i,c in enumerate(s2):
                if c=='1': SH.setdefault(k,[]).append([sec,LBL[j],(1-i) if (v.get('sw') and sec!='total') else i])
json.dump(SH,open(T+'/sharp.json','w'),indent=1); print('sharp games',len(SH),'miss',miss)
