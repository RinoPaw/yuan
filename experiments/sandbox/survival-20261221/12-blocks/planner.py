"""A decision sees only data already observed. A tier is materialized only on purchase."""
import math
from functools import lru_cache
from collections import Counter
import numpy as np
from blocks import (BIAS,leaf,bind,degree,abstract,canon_mul,factors,expr_depth,
                    penalty,nig_log_evidence,design)
from agent import score_columns

ARMS=('basic','full','once','random','binary','pooled','tier')
GIVEN=((1,1,1),(1,1,1,1))
LEARN=('binary','pooled','tier')

@lru_cache(None)
def shapes(template):
    # Merge equal input slots, retaining all partitions including the original.
    found={template}
    for i,a in enumerate(template):
        for j in range(i):
            merged=[b for n,b in enumerate(template) if n not in (i,j)]
            merged.append(a+template[j])
            found.update(shapes(tuple(sorted(merged,reverse=True))))
    return frozenset(found)

def size(p,d):
    return math.perm(d,len(p))//math.prod(math.factorial(n) for n in Counter(p).values())

def groups(lib,d):
    pool=sorted(p for p in set().union(*(shapes(k) for k in lib)) if len(p)<=d)
    out={k:tuple(p for p in pool if len(p)==k) for k in sorted(set(map(len,pool)))}
    if len(out)>1:out[-1]=tuple(pool)
    return out

def materialize(parts,d):
    return set().union(*(bind(p,d) for p in parts))

class Head:
    # Recursive Bayesian linear regression. Same NIG defaults as the graph scorer.
    def __init__(self,n):
        lam,self.a,self.b=nig_log_evidence.__defaults__
        self.V=np.eye(n)/lam
        self.mu=np.zeros(n)
    def draw(self,x,rng):
        scale=self.b/rng.gamma(self.a)
        return float(self.mu@x+rng.normal()*np.sqrt(max(0,scale*(x@self.V@x))))
    def update(self,x,y):
        v=self.V@x
        z=1+x@v
        delta=y-self.mu@x
        self.mu+=v*(delta/z)
        self.V-=np.outer(v,v)/z
        self.a+=.5
        self.b+=delta**2/(2*z)

class Policy:
    def __init__(self,arm,seed,lib=GIVEN,d=6):
        self.arm=arm
        self.rng=np.random.default_rng([seed,725])
        self.menu=groups(lib,d)
        self.entire=-1 if -1 in self.menu else next(iter(self.menu),None)
        self.heads={k:Head(1 if arm=='pooled' else 4) for k in self.menu}
        self.learn=arm in LEARN
    def actions(self,n):
        if self.arm=='basic' or (self.arm=='once' and n!=12):return []
        if self.arm in ('full','binary','once'):
            return [] if self.entire is None else [self.entire]
        return list(self.menu)
    def choose(self,prices,state):
        if not prices:return 0
        if self.arm in ('full','once'):return self.entire
        if self.arm=='random':return int(self.rng.choice([0,*prices]))
        if self.arm=='pooled':state=state[:1]
        val={0:0.}
        for k,cost in prices.items():
            val[k]=self.heads[k].draw(state,self.rng)/cost
        return max(val,key=val.get)
    def feedback(self,k,state,reward):
        if self.arm=='pooled':state=state[:1]
        self.heads[k].update(state,reward)

def score(subs,opts,X,y,d,incumbent=None):
    Z=design(opts,X)
    penalties=np.array([penalty((e,),d) for e in opts])
    best,g=incumbent if incumbent is not None else (-math.inf,None)
    for sub in subs:
        base,scores=score_columns(sub,X,y,Z,penalties,d)
        if incumbent is None and base>best:best,g=base,sub
        j=int(scores.argmax())
        if scores[j]>best:best,g=float(scores[j]),sub+(opts[j],)
    return best,g

class Player:
    def __init__(self,policy,cap,d,horizon):
        self.policy=policy
        self.cap,self.d,self.h=cap,d,horizon
        self.g=(BIAS,)
        self.w=np.zeros(1)
        self.X=np.empty((horizon,d)); self.Y=np.empty(horizon)
        self.n=0
        self.cost=Counter(fit=horizon)
        self.calls=[]
        self.pending=None
        self.base=set(degree(d,1)+degree(d,2))
    @property
    def left(self):return self.cap-sum(self.cost.values())
    def checkpoint(self):
        d,n,pol=self.d,self.n,self.policy
        X,y=self.X[:n],self.Y[:n]
        old=self.g
        basic=self.base.copy()
        for t in old[1:]:
            if expr_depth(t)<3:
                basic.update(canon_mul(t,leaf(i)) for i in range(d))
        opts=sorted(basic-set(old))
        subs=[old]+[old[:i]+old[i+1:] for i in range(1,len(old))]
        bill=len(subs)*(1+len(opts))
        if bill>self.left:
            self.calls.append(9)
            return
        self.cost['base']+=bill
        base=score(subs,opts,X,y,d)
        self.g=base[1]
        self.w=nig_log_evidence(design(self.g,X),y)[1]
        actions=pol.actions(n)
        if actions and hasattr(pol,'admit'):
            if self.left<1:return self.calls.append(0)
            self.cost['routing']+=1
            if not pol.admit(n,y,design(self.g,X),self.w):
                self.calls.append(0)
                return
        if not actions or self.left<len(actions):
            self.calls.append(0)
            return
        self.cost['routing']+=len(actions)
        # Only already generated terms are inspected. No input assignments yet.
        exclude=basic|set(old[1:])
        counts=Counter(abstract(t) for t in exclude)
        prices={}
        for k in actions:
            total=sum(size(p,d) for p in pol.menu[k])
            new=total-sum(counts[p] for p in pol.menu[k])
            # Additional fit and the recomputed submodel intercept scores,
            # plus a feedback update and two forecasts per observation if learning.
            cost=total+len(subs)*(new+1)+1+(13 if pol.learn else 0)
            if new and cost<=self.left:prices[k]=cost
        res=y-design(self.g,X)@self.w
        state=np.array([1.,float(res@res)/max(float(y@y),1e-30),n/self.h,self.left/self.cap])
        k=pol.choose(prices,state)
        self.calls.append(k)
        if k==0:return
        before=self.left
        pool=materialize(pol.menu[k],d)
        new=sorted(pool-exclude)
        self.cost['bind']+=len(pool)
        self.cost['extra']+=len(subs)*(1+len(new))
        s,g=score(subs,new,X,y,d,base)
        if g==self.g:
            if pol.learn:
                self.cost['routing']+=1
                pol.feedback(k,state,0.)
        else:
            if pol.learn:
                self.pending=(k,state,self.g,self.w,n)
                self.cost['audit']+=13
            self.cost['fit']+=1
            self.g=g
            self.w=nig_log_evidence(design(g,X),y)[1]
            if pol.learn:self.pending+=(self.g,self.w.copy())
        assert 0<before-self.left<=prices[k]
    def step(self,x,y):
        pred=float((design(self.g,x[None,:])@self.w)[0])
        self.X[self.n]=x;self.Y[self.n]=y
        self.n+=1
        n=self.n
        if n%6==0 and self.pending:
            # Both models were frozen before this chunk. Feedback comes before next routing.
            k,state,g,w,start,h,u=self.pending
            assert n-start==6
            X,Y=self.X[start:n],self.Y[start:n]
            a=Y-design(g,X)@w
            b=Y-design(h,X)@u
            self.policy.feedback(k,state,float((a@a-b@b)/max(a@a+b@b,1e-30)))
            self.pending=None
        if n%6==0 and n<self.h:
            self.checkpoint()
            if self.calls[-1]!=9:
                assert self.left>=0
                return pred
        self.w=nig_log_evidence(design(self.g,self.X[:n]),self.Y[:n])[1]
        return pred
