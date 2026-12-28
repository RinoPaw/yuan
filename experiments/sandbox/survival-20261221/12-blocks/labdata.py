import numpy as np
from itertools import product
D=6
N=60
BUDGETS=(900,1800,3600)
KEYS=[[(1,),(2,),(1,1),(1,1)],[(3,),(2,1),(1,1,1)],[(4,),(3,1),(2,2),(2,1,1),(1,1,1,1)]]
def stream(seed):
    rng=np.random.default_rng([seed,204])
    for cycle in range(4):
        pairs=list(product(range(3),BUDGETS))
        rng.shuffle(pairs)
        for kind,cap in pairs:
            shape=KEYS[kind][rng.integers(len(KEYS[kind]))]
            v=rng.permutation(D).tolist()
            terms=[tuple(sorted(j for j,m in zip(v,shape) for _ in range(m)))]
            if rng.integers(2):terms.append((v[-1],))
            x=rng.uniform(-1.1,1.1,(N,D))
            w=rng.choice([-1.,1.],len(terms))*rng.uniform(.65,1.05,len(terms))
            truth=sum(a*np.prod(x[:,t],axis=1) for a,t in zip(w,terms))
            yield (x,truth+rng.normal(0,.04,N),cap),(kind,cycle,terms,truth)
