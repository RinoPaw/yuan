"""Absorption on a finite triangle by bracketing unknown boundary futures."""
import json
from pathlib import Path
import numpy as np
if not __debug__: raise SystemExit('Use normal mode')
out=Path('results')
out.mkdir()
N=64
a,b=np.where((np.indices((N+1,N+1)).sum(axis=0)>0)&(np.indices((N+1,N+1)).sum(axis=0)<N))
birthA=4*b/(.7+b/200.)
birthB=.4032*a/(1.2+a/200.)
deathA=.8*a
deathB=.6*b
total=birthA+birthB+deathA+deathB
pa,pb,qa,qb=(x/total for x in (birthA,birthB,deathA,deathB))
# The zero-rate transitions on an axis point to zero-weight self entries.
ia=np.maximum(a-1,0)
ib=np.maximum(b-1,0)
def step(u):
    return pa*u[a+1,b]+pb*u[a,b+1]+qa*u[ia,b]+qb*u[a,ib]
L=np.zeros((N+1,N+1))
L[np.arange(N+1),N-np.arange(N+1)]=1
H=L.copy()
H[a,b]=1
for n in range(1,20001):
    L[a,b]=step(L)
    H[a,b]=step(H)
    gap=float((H-L)[a,b].max())
    if gap<1e-10: break
res=float(np.abs(step(L)-L[a,b]).max())
assert gap<1e-10 and res<1e-10 and (H>=L-1e-14).all()
assert (L>=0).all() and (H<=1+1e-12).all()
def val(i,j):
    return [float(L[i,j]),float(H[i,j])]
estimate={f'A{i}':val(i,0) for i in range(1,11)}
estimate['B1']=val(0,1)
cross=next((i for i in range(1,11) if L[i,0]>H[0,1]),None)
report=dict(N=N,iterations=n,width=gap,residual=res,bounds=estimate,first_A_exceeding_B=cross,
            prediction=bool(H[4,0]<L[0,1] and H[0,1]<L[5,0] and L[0,1]-H[1,0]>.25))
(out/'passage.json').write_text(json.dumps(report,indent=2)+'\n')
print('First passage',report)
