"""Bounded online template retention. This file has no access to task types or targets."""
from dataclasses import dataclass
from collections import Counter
from functools import lru_cache
import numpy as np
from blocks import (Builder,BIAS,leaf,canon_mul,factors,abstract,extract,design,
                    expr_depth,nig_log_evidence,penalty)
from blocks_open import fill

POLICIES=('empty','all','random','freq','credit')

@dataclass
class Entry:
    hits:int=0
    last:int=0
    mass:int=0
    gain:float=0.
    uses:int=0
    @property
    def score(self):
        return self.gain/max(self.mass,1)

def name(k):return ''.join(map(str,k))

class Shelf:
    def __init__(self,policy,seed,slots=2):
        self.policy,self.slots=policy,slots
        self.rng=np.random.default_rng([seed,151])
        self.book={}
        self.task=0

    def finish(self,g):
        self.task+=1
        if self.policy=='empty':return []
        for k in extract(g):
            m=self.book.setdefault(k,Entry())
            m.hits+=1
            m.last=self.task
        keys=sorted(self.book)
        if len(keys)<=self.slots or self.policy=='all':return []
        self.rng.shuffle(keys)
        if self.policy=='freq':
            keys.sort(key=lambda k:(self.book[k].hits,self.book[k].last),reverse=True)
        elif self.policy=='credit':
            keys.sort(key=lambda k:(self.book[k].score,self.book[k].last),reverse=True)
        for k in keys[self.slots:]:del self.book[k]
        return list(map(name,keys[self.slots:]))

    def snapshot(self):
        return {name(k):[v.hits,v.mass,round(v.gain,8),v.uses] for k,v in sorted(self.book.items())}

def score_columns(sub,X,Y,Z,penalties,d):
    F=design(sub,X)
    ev,w,P,s2=nig_log_evidence(F,Y)
    sc=ev-penalty(sub,d)
    lam,a0,b0=nig_log_evidence.__defaults__
    a=a0+len(Y)/2
    cross=F.T@Z
    denom=lam+np.sum(Z*Z,axis=0)-np.sum(cross*((P/s2)@cross),axis=0)
    gain=((Y-F@w)@Z)**2/denom
    bn=np.maximum(s2*a-gain/2,b0)
    return sc,sc+.5*np.log(lam/denom)-a*np.log(bn/(s2*a))-penalties

def decide(col,options,subs,omit=None):
    # Col 0 is the submodel itself. The rest add one column.
    if omit is not None:
        col=col.copy()
        col[:,1+omit]=-np.inf
    i,j=np.unravel_index(np.argmax(col),col.shape)
    return (subs[i] if j==0 else subs[i]+(options[j-1],)),(None if j==0 else options[j-1])

class Online(Builder):
    def __init__(self,d,shelf,cap=3600,horizon=60):
        super().__init__(d)
        self.shelf=shelf
        self.cap=cap
        self.horizon=horizon
        self.pending=None
        self.calls=[]
        self.skip=0
        self.binds=0
        self.extra=0
        self.fit=0
        self.columns={k:fill(k,d) for k in shelf.book}
        self.proposals=set().union(*self.columns.values())

    @property
    def work(self):
        return self.binds+self.extra+self.fit+self.evals

    def check(self,X,y):
        basic=set(self.base)
        for term in self.g[1:]:
            if expr_depth(term)<self.depth:
                for i in range(self.d):basic.add(canon_mul(term,leaf(i)))
        options=sorted((basic|self.proposals)-set(self.g))
        subs=[self.g]+[self.g[:i]+self.g[i+1:] for i in range(1,len(self.g))]
        price=len(subs)*(1+len(options))
        bind_price=sum(map(len,self.columns.values()))
        # Reserve one ordinary fit for every remaining label including this one.
        # Credit also reserves a second fit plus up to two forecasts per next label.
        reserve=self.horizon-len(y)+1
        audit=(1+2*min(self.every,self.horizon-len(y))) if self.shelf.policy=='credit' and self.columns and len(y)<self.horizon else 0
        if self.work+price+bind_price+reserve+audit>self.cap:
            self.skip+=1
            return
        self.binds+=bind_price
        self.evals+=price
        Z=design(options,X)
        pens=np.array([penalty((e,),self.d) for e in options])
        sc=np.empty((len(subs),1+len(options)))
        for i,sub in enumerate(subs):
            sc[i,0],sc[i,1:]=score_columns(sub,X,y,Z,pens,self.d)
        winner,term=decide(sc,options,subs)
        only=None
        if term and term not in basic:
            owners=[k for k,v in self.columns.items() if term in v]
            if len(owners)==1:only=owners[0]
        for k,v in self.columns.items():
            self.shelf.book[k].mass+=len(v)
        if only is not None:
            ent=self.shelf.book[only]
            ent.uses+=1
            event=[len(y),name(only),None]
            self.calls.append(event)
            if self.shelf.policy=='credit' and len(y)<self.horizon:
                others=basic.union(*(v for k,v in self.columns.items() if k!=only))
                omit=np.array([i for i,e in enumerate(options) if e not in others],dtype=int)
                alt,_=decide(sc,options,subs,omit)
                self.extra+=1
                alt_w=nig_log_evidence(design(alt,X),y)[1]
                self.pending=(only,alt,alt_w,event)
        self.g=winner

    def feedback(self,x,label):
        # Forecasts of the two audit copies were frozen before seeing this label.
        if self.pending is not None:
            key,alt,wa,log,g,w=self.pending
            e0=float((design(alt,x[None,:])@wa)[0]-label)
            e1=float((design(g,x[None,:])@w)[0]-label)
            gain=e0*e0-e1*e1
            self.shelf.book[key].gain+=gain
            log[2]=(log[2] or 0.)+gain
            self.extra+=2
        self.x.append(x.copy());self.y.append(label)
        X=np.array(self.x);Y=np.array(self.y)
        if len(Y)%self.every==0:
            self.pending=None
            self.check(X,Y)
        self.w=nig_log_evidence(design(self.g,X),Y)[1]
        self.fit+=1
        if self.pending is not None and len(self.pending)==4:
            self.pending+=self.g,self.w.copy()
        assert self.work<=self.cap
