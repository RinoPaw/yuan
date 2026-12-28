"""Sensitivity for a two-world latent mixture only. Descriptive, not fitted gating."""
from pathlib import Path
import numpy as np,csv
p=Path('original')
c=np.load(p/'common.npz')
summary=list(csv.DictReader(open('audit/post.csv')))
rows=[]
for m in ('always','uses_v','goal_axis'):
    def read(name,ac):return next(float(r['mean']) for r in summary if r['world']==name and r['policy']==ac)
    L=read('stable',m)-read('stable','never')
    R=read('hidden_flip','never')-read('hidden_flip',m)
    rows.append(dict(strategy=m,stable_penalty=L,hidden_saving=R,crossover=L/(L+R)))
    print(m,L,R,L/(L+R))
with open('mixture.csv','x',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
a=np.load(p/'stable.npz');b=np.load(p/'hidden_flip.npz')
relies=np.abs(np.imag(c['ac'][a['cmd_mix']]*np.conjugate(c['u'][:,None])))>1e-8
assert np.array_equal(a['y'],b['y']) and np.array_equal(a['cmd_mix'],b['cmd_mix'])
def score(q,j):
    u=c['ac'][j]*np.conj(c['u'][:,None])
    return np.abs(q['t'][:,None]*u.real+q['b'][:,None]*u.imag-c['goal'])**2+.05*abs(u)**2
mask=0
rs=[]
for name,arr in [('stable',a),('hidden_flip',b)]:
    no=score(arr,arr['cmd_mix'])
    check=score(arr,arr['cmd_always'])+.1
    rs.append(np.where(relies,check,no))
    print(name,'probe',relies.mean(),'avg',rs[-1].mean(),'conditional extra expense',np.mean((check-no)[relies]))
oracle=.5*(np.minimum(score(a,a['cmd_mix'])+score(b,b['cmd_mix']),score(a,a['cmd_always'])+score(b,b['cmd_always'])+.2))
print('pair_gap',(.5*(rs[0]+rs[1])-oracle).mean())
