import numpy as np,itertools,json
from engine import O,W,read,save
from graphlib_yuan import graph,components
def sig(z):
 a=graph(z);s=set()
 for m in components(a):
  ids=[i for i in range(64) if m>>i&1];n=len(ids)
  if n<=5:
   s.add((n,min(sum(int(bool(a[u]>>v&1))<<(i*n+j) for i,u in enumerate(p) for j,v in enumerate(p)) for p in itertools.permutations(ids))))
 return s
rng=np.random.default_rng(40522);rows=[]
for d in sorted((O/'cohort').iterdir()):
 fs=sorted(d.glob('state_*.bin'),key=lambda p:int(p.stem.split('_')[-1]))
 a,b=[read(p,W)[:,8:].reshape(W,64,9) for p in fs[-2:]]
 A=[sig(z) for z in a];B=[sig(z) for z in b]
 for j in range(W):
  others=rng.choice([i for i in range(W) if i!=j],16,replace=False)
  same=len(A[j]&B[j]);null=float(np.mean([len(A[i]&B[j]) for i in others]))
  rows.append(dict(cohort=d.name,world=j,within=same,null=null))
save(O/'40522_shape_reuse_control.json',rows)
print('worlds',len(rows),'within',sum(r['within'] for r in rows),'null',sum(r['null'] for r in rows))

