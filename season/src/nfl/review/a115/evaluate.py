"""A115 evaluation: current QB-out points vs fades by the backup's prior starts. Reads games_a115.json (build.py).
Win chances: the card's own simulation in closed form (margin ~ N(ms, sqrt(line_sd^2 + margin_sd^2)) with the total bump
and wind bump; total ~ N(mt, sqrt(total_line_sd^2 + total_sd^2)); whole-point outcomes so pushes exist), at the close.
Model only picks (a31_fits.py rule): side whose chance beats the break even of its close price by 1 point or more."""
import json, math, sys
from scipy.stats import norm
A = '/home/claude/season/nfl/a115'
R = json.load(open(f'{A}/games_a115.json'))
SIM = dict(line_sd=3.0, margin_sd=13.2, total_line_sd=2.4, total_sd=10.4, bump_at=47.0, bump=1.0, wind_at=15.0, wind=1.0)
TSD = math.hypot(SIM['total_line_sd'], SIM['total_sd'])

def W(kind, L=None):
    if kind == 'current': return lambda x: 1.0
    if kind == 'none': return lambda x: 0.0
    if kind == 'fade': return lambda x: max(0.0, 1 - x['n']/L)
    if kind == 'team': return lambda x: max(0.0, 1 - x['n_team']/L)
VARIANTS = {'current (full 3.0)': W('current'), 'fade after 2 starts': W('fade', 2), 'fade after 3 starts': W('fade', 3),
            'fade after 4 starts': W('fade', 4), 'no QB adjustment': W('none'), 'extra: fade by team games without QB1 (3)': W('team', 3)}

def numbers(r, w):
    ms = r['base_ms'] + sum(x['sign']*x['po']*w(x) for x in r['flags'])
    mt = r['base_mt'] - sum(x['po']*w(x) for x in r['flags'])
    return ms, mt
def be(p): p = float(p); return 100/(p+100) if p > 0 else -p/(-p+100)
def pay(p): p = float(p); return p/100 if p > 0 else 100/-p
def p_cover_home(ms, home_line, tot_line, wind):
    sd = SIM['margin_sd'] + (SIM['bump'] if tot_line > SIM['bump_at'] else 0) - (SIM['wind'] if (wind or 0) >= SIM['wind_at'] else 0)
    s = math.hypot(SIM['line_sd'], sd); need = -home_line
    win = 1 - norm.cdf((math.floor(need) + 0.5 - ms)/s)
    push = (norm.cdf((need + 0.5 - ms)/s) - norm.cdf((need - 0.5 - ms)/s)) if need == int(need) else 0.0
    return win, push
def p_over(mt, line):
    win = 1 - norm.cdf((math.floor(line) + 0.5 - mt)/TSD)
    push = (norm.cdf((line + 0.5 - mt)/TSD) - norm.cdf((line - 0.5 - mt)/TSD)) if line == int(line) else 0.0
    return win, push

def eval_set(rows, w):
    o = dict(n=0, mae_m=0, mae_t=0, bias_m=0, bias_t=0, br_c=0, n_c=0, br_o=0, n_o=0, ll_c=0, ll_o=0,
             sp=[0, 0, 0, 0.0], to=[0, 0, 0, 0.0], pc_sum=0, cov_sum=0, po_sum=0, ov_sum=0)
    for r in rows:
        if r['fin_a'] is None: continue
        ms, mt = numbers(r, w); am = r['fin_h'] - r['fin_a']; at = r['fin_h'] + r['fin_a']
        o['n'] += 1; o['mae_m'] += abs(am - ms); o['mae_t'] += abs(at - mt); o['bias_m'] += am - ms; o['bias_t'] += at - mt
        cw, cp = p_cover_home(ms, r['close_sp_h'], r['close_tot'], r.get('wind')); pc = cw/(1 - cp)
        ow, op = p_over(mt, r['close_tot']); po = ow/(1 - op)
        res_c = am + r['close_sp_h']   # >0 home covers
        res_o = at - r['close_tot']
        if res_c != 0:
            y = 1 if res_c > 0 else 0; o['br_c'] += (pc - y)**2; o['ll_c'] -= math.log(pc if y else 1 - pc); o['n_c'] += 1
            o['pc_sum'] += pc; o['cov_sum'] += y
        if res_o != 0:
            y = 1 if res_o > 0 else 0; o['br_o'] += (po - y)**2; o['ll_o'] -= math.log(po if y else 1 - po); o['n_o'] += 1
            o['po_sum'] += po; o['ov_sum'] += y
        # Model only spread at the close
        pa = 1 - pc - cp   # a31_fits.py: p_home_cover is push-normalized, away = 1 - that - p_push
        for side, p, pr, sgn in (('h', pc, r['pr_h'], 1), ('a', pa, r['pr_a'], -1)):
            if p - be(pr) >= 0.01:
                g = sgn*res_c
                if g > 0: o['sp'][0] += 1; o['sp'][3] += pay(pr)
                elif g < 0: o['sp'][1] += 1; o['sp'][3] -= 1
                else: o['sp'][2] += 1
        for p, pr, sgn in ((po, r['pr_o'], 1), (1 - po, r['pr_u'], -1)):   # a31_fits.py: p_over push-normalized
            if p - be(pr) >= 0.01:
                g = sgn*res_o
                if g > 0: o['to'][0] += 1; o['to'][3] += pay(pr)
                elif g < 0: o['to'][1] += 1; o['to'][3] -= 1
                else: o['to'][2] += 1
    n = max(o['n'], 1)
    return dict(n=o['n'], mae_margin=o['mae_m']/n, mae_total=o['mae_t']/n, bias_margin=o['bias_m']/n, bias_total=o['bias_t']/n,
                brier_cover=o['br_c']/max(o['n_c'], 1), brier_over=o['br_o']/max(o['n_o'], 1),
                ll_cover=o['ll_c']/max(o['n_c'], 1), ll_over=o['ll_o']/max(o['n_o'], 1),
                cover_pred=o['pc_sum']/max(o['n_c'], 1), cover_act=o['cov_sum']/max(o['n_c'], 1),
                over_pred=o['po_sum']/max(o['n_o'], 1), over_act=o['ov_sum']/max(o['n_o'], 1),
                mo_spread=o['sp'], mo_total=o['to'])

SETS = {'in sample, weeks 1-9': lambda r: r['week'] <= 9, 'out of sample, weeks 10-14': lambda r: r['week'] >= 10}
OUT = {}
for sname, sf in SETS.items():
    for scope, cf in (('QB1 out games', lambda r: bool(r['flags'])), ('all games', lambda r: True)):
        rows = [r for r in R if sf(r) and cf(r)]
        for vname, w in VARIANTS.items():
            OUT[(sname, scope, vname)] = eval_set(rows, w)
def rec(x): return f"{x[0]}-{x[1]}" + (f"-{x[2]}" if x[2] else '') + f" {x[3]:+.2f}u"
lines = []
for sname in SETS:
    for scope in ('QB1 out games', 'all games'):
        lines.append(f"\n### {sname}: {scope} (n = {OUT[(sname, scope, 'current (full 3.0)')]['n']})\n")
        lines.append('| Variant | MAE margin | MAE total | Bias margin | Bias total | Brier cover | Brier over | Pred/act cover (home) | Pred/act over | Model only Spread | Model only Total |')
        lines.append('|---|---|---|---|---|---|---|---|---|---|---|')
        for vname in VARIANTS:
            x = OUT[(sname, scope, vname)]
            lines.append(f"| {vname} | {x['mae_margin']:.2f} | {x['mae_total']:.2f} | {x['bias_margin']:+.2f} | {x['bias_total']:+.2f} | {x['brier_cover']:.4f} | {x['brier_over']:.4f} | "
                         f"{x['cover_pred']*100:.1f}/{x['cover_act']*100:.1f} | {x['over_pred']*100:.1f}/{x['over_act']*100:.1f} | {rec(x['mo_spread'])} | {rec(x['mo_total'])} |")
open(f'{A}/results_tables.md', 'w').write('\n'.join(lines))
json.dump({' | '.join(k): v for k, v in OUT.items()}, open(f'{A}/results.json', 'w'), indent=1)
print('\n'.join(lines))
