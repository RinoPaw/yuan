from blocks import product,BIAS,penalty,nig_log_evidence,design
import numpy as np,itertools as it,time,math,csv,resource,sys,random
from functools import lru_cache
D=6
def terms(k):
    return list(it.combinations_with_replacement(range(D),k))
base=terms(1)+terms(2);source=base+terms(3)
def write(file,rows):
    with open(file+'.csv','x') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
@lru_cache(None)
def cost(a):
    return penalty((product(a),),D)
def columns(X,ops):
    return design(tuple(product(a) for a in ops),X)
def score(Z,y,ops):
    lam,a,b=nig_log_evidence.__defaults__
    n=len(y);r=n+lam;sy=y.sum();sx=Z.sum(0)
    delta=lam+(Z*Z).sum(0)-sx*sx/r
    xy=y@Z-sy*sx/r
    e=y@y-sy*sy/r;v=max(1e-9,b+.5*e)
    bn=np.maximum(1e-9,b+.5*(e-xy*xy/delta))
    return .5*np.log(lam/delta)-(a+n/2)*np.log(bn/v)-np.array([cost(t) for t in ops])
def mag(Z,y):
    x=np.abs(Z);x-=x.mean(0)
    t=np.abs(y);t-=t.mean()
    s=np.linalg.norm(x,axis=0)*np.linalg.norm(t)
    return np.divide(t@x,s,out=np.zeros(len(s)),where=s>0)
def choose(ops,sc):
    j=int(np.argmax(sc))
    return ops[j] if sc[j]>0 else ()
def test(op,X,y,Q,T):
    g=(BIAS,product(op)) if op else (BIAS,)
    w=nig_log_evidence(design(g,X),y)[1]
    return float(np.mean((design(g,Q)@w-T)**2))
def children(p):
    return [tuple(sorted((*p,j))) for j in range(D)]
def value(X,t):
    return X[:,t].prod(axis=1)
def boot(n):
    return np.random.default_rng(3421).integers(0,n,(20000,n))
def ci(v,I):
    return [round(float(x),7) for x in [v.mean(),*np.quantile(v[I].mean(axis=1),[.025,.975])]]
