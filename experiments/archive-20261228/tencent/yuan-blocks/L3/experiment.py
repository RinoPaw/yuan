import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
from blocks import *
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter
import json,sys

D=8
NAMES=['repeated','distinct','simple']
ARMS=['empty','same','other','random','full3']

def stream(seed,which,source):
    # Disjoint variable indices in source and target, randomized within each half.
    r=np.random.default_rng([seed,which,int(source)])
    ids=r.permutation(4)[:3]+(0 if source else 4)
    n=120 if source else 72
    X=r.uniform(-1.,1.,(n,D))+(.5 if source else 0.)
    a,b,c=(int(j) for j in ids)
    shape=[(a,a,b),(a,b,c),(a,b)][which]
    u=.3*X[:,a]
    v=np.prod(X[:,shape],axis=1)
    y=(u+.9*v) if source else (-u-.9*v)
    return X,y,y+r.normal(0,.03,n),[leaf(a),product(shape)]

def learn(data,offers=()):
    start=perf_counter()
    X,y,obs,truth=data
    m=Builder(D,offers)
    errs=[]
    for x,z,t in zip(X,y,obs):
        errs.append((m.predict(x)-z)**2)
        m.observe(x,t)
    return dict(early=float(np.mean(errs[:36])),late=float(np.mean(errs[-36:])),
                exact=int(set(m.g[1:])==set(truth)),evals=m.evals,
                final=[factors(e) for e in m.g[1:]],truth=[factors(e) for e in truth],
                trace=m.trace,offers=len(offers),ms=1000*(perf_counter()-start)),extract(m.g)

def trial(seed):
    source=[learn(stream(seed,i,True)) for i in range(2)]
    r=np.random.default_rng([seed,91])
    sets={}
    for j,scenario in enumerate(NAMES):
        k=j if j<2 else seed%2
        lib=source[k][1]
        other=source[1-k][1]
        data=stream(seed,j,False)
        arms={}
        for i in r.permutation(len(ARMS)):
            name=ARMS[i]
            if name=='empty':offers=()
            elif name=='full3':offers=degree(D,3)
            elif name=='random':offers=propose(lib,D,np.random.default_rng([seed,j,93]))
            else:offers=propose(lib if name=='same' else other,D)
            arms[name]=learn(data,offers)[0]
        sets[scenario]=arms
    return dict(seed=seed,source=source,sets=sets)
if __name__=='__main__':
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv)>1 else 4) as ex:
        for row in ex.map(trial,range(331000,331064)):print(json.dumps(row),flush=True)
