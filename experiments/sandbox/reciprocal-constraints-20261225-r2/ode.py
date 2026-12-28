"""R2 continuous calibration. Keep the original integrator and all 21 endpoints."""
import csv
import functools
import json
from pathlib import Path
import common as c

out = Path('results')
out.mkdir(exist_ok=False)
if not __debug__: raise SystemExit("Use Python without -O")
old = {(float(x['ratio']), x['scenario']): x for x in csv.DictReader(open('old_ode.csv'))}
base = c.rhs
c.external_rates = functools.cache(c.external_rates)

def rhs(y, r, mode='full'):
    u,v = base(y,r,mode)
    return (u, -0.6*y[1]) if mode == 'cut_B' else (u,v)

c.rhs = rhs
rows = []
checks = {}
def check(name, flag):
    assert name not in checks
    checks[name] = bool(flag)

def V(y):
    return y[0]+(200/21)*y[1]

for r in c.RATIOS:
    eq = c.equilibrium(r)
    plans = [('near_origin', (0.01,0.01), 'full')]
    if eq:
        a,b = eq
        closed = (0.84*(r-1))/(0.7+c.rate_b(r)/0.6)
        check(f'{r}_equilibrium', abs(closed-a)<1e-10 and max(map(abs,rhs(eq,r)))<1e-9)
        damage = (.25*a,b)
        for name in ['damaged_full','damaged_sham','cut_A','cut_B','stock']:
            plans.append((name,damage,name if not name.startswith('damaged') else 'full'))
        for suffix,x in [('A',(0.,b)),('B',(a,0.))]:
            plans.extend([('loss_'+suffix,x,'full'),('external_loss_'+suffix,x,'external')])
        plans.append(('loss_both',(0.,0.),'full'))
    ends = {}
    for name,x,mode in plans:
        fine = c.rk4(x,r,160.,.01,mode)
        coarse = c.rk4(x,r,160.,.02,mode)
        label = f'{r}_{name}'
        d = max(abs(p-q) for p,q in zip(fine,coarse))
        check(label+'_step', d<1e-5 and min(fine+coarse)>=0)
        ends[name]=fine
        if r<1:
            ok = max(fine)<.01
        elif r==1:
            # Lyapunov identity valid even on either nonzero coordinate axis.
            ok = 0<V(fine)<V(x)
            for p,q in (x,fine,(1.,0.),(0.,1.),(.5,.25)):
                deriv = V(rhs((p,q),r))
                target = -.8*p*p/(1.2+p)-(200/21)*.6*q*q/(.7+q)
                ok &= abs(deriv-target)<1e-12 and deriv<0
        elif name in ('cut_A','cut_B','stock'):
            ok = max(fine)<1e-6
        elif name=='loss_both':
            ok = fine==(0.,0.)
        else:
            ok = c.relative_error(fine,eq)<.02
            if name in ('loss_A','loss_B'):
                ok &= rhs(x,r)['AB'.index(name[-1])]>0
            if name=='damaged_sham':
                ok &= ends['damaged_full']==fine
        check(label+'_prediction',ok)
        delta = None
        if (r,name) in old:
            prior = old[r,name]
            delta = max(abs(fine[i]-float(prior['final_'+s])) for i,s in enumerate('AB'))
            check(label+'_legacy',delta<1e-12)
        rows.append(dict(r=r,arm=name,A0=x[0],B0=x[1],A=fine[0],B=fine[1],step_error=d,
                         old_error=delta,pass_prediction=ok))
check('coverage',len(old)==21 and len(rows)==25 and sum(x['old_error'] is not None for x in rows)==21)
with (out/'ode.csv').open('x',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
a,b=c.equilibrium(4)
report=dict(passed=all(checks.values()),checks=checks,eq=[a,b],t5=c.rk4((a/4,b),4,5,.01),
            max_step=max(x['step_error'] for x in rows),
            max_legacy=max(x['old_error'] or 0 for x in rows))
(out/'ode.json').write_text(json.dumps(report,indent=2)+'\n')
print('ODE', len(rows),len(checks),report['passed'],[n for n,v in checks.items() if not v])
if not report['passed']: raise SystemExit(20)
