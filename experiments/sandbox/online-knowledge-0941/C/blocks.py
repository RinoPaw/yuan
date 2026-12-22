"""A stripped experimental learner using Yuan's canonical multiplication and NIG.
Only raw input symbols, multiplication, and a linear readout. No target laws here."""
import math
import numpy as np
from collections import Counter
from itertools import combinations_with_replacement, permutations
from functools import lru_cache,reduce
from yuan_dyn import canon_mul,eval_exprs,nig_log_evidence,mdl_prior,expr_depth

BIAS=('bias',)
def leaf(i):return ('in',int(i))

@lru_cache(None)
def product(indices):
    return reduce(canon_mul,map(leaf,indices))

def factors(e):
    if e[0]=='in':return (e[1],)
    if e[0]=='mul':return factors(e[1])+factors(e[2])
    raise ValueError(e)

def abstract(e):
    """For a product the sorted argument multiplicities are its anonymous syntax."""
    return tuple(sorted(Counter(factors(e)).values(),reverse=True))

def extract(expressions):
    return tuple(sorted({abstract(e) for e in expressions if expr_depth(e)>1}))

@lru_cache(None)
def bind(shape,d):
    # Arguments with identical multiplicity can swap without changing the term.
    return tuple(sorted({product(tuple(sorted(i for i,k in zip(p,shape) for _ in range(k))))
                         for p in permutations(range(d),len(shape))}))

@lru_cache(None)
def degree(d,k):
    return tuple(product(x) for x in combinations_with_replacement(range(d),k))

def propose(library,d,rng=None):
    out=[]
    for shape in library:
        bound=bind(shape,d)
        if rng is None:out.extend(bound)
        else:
            pool=degree(d,sum(shape))
            out.extend(pool[i] for i in rng.choice(len(pool),len(bound),replace=False))
    return tuple(sorted(set(out)))

def design(g,X):
    return eval_exprs(g,X,None,None)

@lru_cache(None)
def penalty(g,d):
    return mdl_prior(g,d,temporal=False)

class Builder:
    """Incremental batch refits. Greedy add, remove or replace one complete term."""
    def __init__(self,d,offers=(),every=6,depth=3):
        self.d=d;self.every=every;self.depth=depth
        self.base=degree(d,1)+degree(d,2)
        self.offers=tuple(offers)
        self.g=(BIAS,);self.w=np.zeros(1)
        self.x=[];self.y=[];self.evals=0;self.trace=[]

    def predict(self,x):
        return float((design(self.g,x[None,:])@self.w)[0])

    def observe(self,x,y):
        self.x.append(x.copy());self.y.append(y)
        X=np.array(self.x);Y=np.array(self.y)
        if len(Y)%self.every==0:self.search(X,Y)
        self.w=nig_log_evidence(design(self.g,X),Y)[1]

    def search(self,X,y):
        # Marginal evidence for a single added column follows from the Schur
        # complement. This scores many candidates together, not extra training.
        g=self.g
        pool=set(self.base)|set(self.offers)
        for term in g[1:]:
            if expr_depth(term)<self.depth:
                for i in range(self.d):pool.add(canon_mul(term,leaf(i)))
        candidates=sorted(pool-set(g))
        Z=design(candidates,X)
        penalties=np.array([penalty((c,),self.d) for c in candidates])
        best=nig_log_evidence(design(g,X),y)[0]-penalty(g,self.d)
        winner=g
        for i in range(len(g)):
            sub=g if i==0 else g[:i]+g[i+1:]
            F=design(sub,X)
            ev,w,P,s2=nig_log_evidence(F,y)
            sc=ev-penalty(sub,self.d)
            if sc>best:best,winner=sc,sub
            # Use the original Yuan NIG defaults for every model, even with a macro.
            lam,a0,b0=nig_log_evidence.__defaults__
            a=a0+len(y)/2
            cross=F.T@Z
            denom=lam+np.sum(Z*Z,axis=0)-np.sum(cross*((P/s2)@cross),axis=0)
            gain=((y-F@w)@Z)**2/denom
            bn=np.maximum(s2*a-gain/2,b0)
            scores=sc+.5*np.log(lam/denom)-a*np.log(bn/(s2*a))-penalties
            self.evals+=len(scores)+1
            j=int(np.argmax(scores))
            if scores[j]>best:
                best,winner=float(scores[j]),sub+(candidates[j],)
        if winner!=g:
            self.trace.append([len(y),[factors(e) for e in winner[1:]],
                               any(e in self.offers and e not in g for e in winner[1:])])
        self.g=winner
