import json
X=json.load(open('/home/claude/season/ncaam/dec08/tools/board_oddsfix.json'))
P='/home/claude/season/ncaam/dec08/w/data/espn_board.txt'
FLIP_OPEN={'401911395'}   # NCCU@GWEB open spread sign flipped (ML GWEB -125)
HASH=set()
g=lambda v:('%g'%v)
out=[]
for l in open(P).read().strip().splitlines():
    f=l.split('|')
    if f[1] in FLIP_OPEN and f[14]: f[14]=g(-float(f[14]))
    if f[1] in HASH:
        d=X['N'][f[1]][3]
        f[15]=g(d['hs']);f[17]=g(d['t']);f[18]=str(d['mlh']);f[19]=str(d['mla']);f[22]=str(d['hsp']);f[23]=str(d['asp']);f[24]=str(d['op']);f[25]=str(d['up'])
    out.append('|'.join(f))
open(P,'w').write('\n'.join(out)+'\n')
