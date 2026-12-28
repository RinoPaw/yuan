"""Ex ante sensing schedules. Columns are visible cue, guessed target, then repeat.
A paid cue is seen before the guess. Correct/incorrect feedback identifies the binary target.
The policy never sees future or unpaid columns. Exact integration only for evaluation.
"""
import numpy as np
from itertools import product
W=np.array(list(product([-1,1],repeat=4)))
Z,S,V,T=W.T
P=np.array(list(product([0,1],repeat=2))) # 00,01,10,11
def law(d,redraw=False):
    # simulator only
    q=[.5-d,.5+d]
    a=np.zeros(16)
    for p in q:
        for r in q if redraw else [p]:
            a+=np.where(Z==S,p,1-p)*np.where(V==T,r,1-r)/4
    return a/a.sum()
def draw(r,n,t,d,reset=False):
    # Independent physics generator; bit packing for sparse cell counts.
    s=r.integers(2,size=(n,t,2),dtype=np.int8)
    direction=r.integers(2,size=(n,t,2 if reset else 1),dtype=np.int8)
    match=r.random((n,t,2))<.5+(direction*2-1)*d
    z=np.where(match,s,1-s)
    return 8*z[:,:,0]+4*s[:,:,0]+2*z[:,:,1]+s[:,:,1]
def hist(A):
    return (A[:,:,None]==np.arange(16)).sum(1)
def kernels(late=False):
    # score difference between + and - guesses in each visible cell
    R=[]
    for a,b in P:
        for stage,cols in enumerate(([0] if a else [],([0] if a else [])+([] if late else [1])+([2] if b else []))):
            same=(W[:,None,cols]==W[None,:,cols]).all(-1)
            R.append(same*W[None,:,2*stage+1])
    return np.concatenate(R,0).T.astype(float)
K=[kernels(False),kernels(True)]
def rules(counts,late=False):
    n=len(counts)
    score=counts@K[int(late)]
    # tie convention +1
    return np.where(score>=0,1.,-1.).reshape(n,4,2,16)
def payoff(g):
    return g[:,:,0]*S+g[:,:,1]*T
def choose(counts,c=.12,late=False,one=False):
    g=rules(counts,late)
    y=g[:,:,0]*S if one else payoff(g)
    val=(y*counts[:,None,:]).sum(2)/counts.sum(1)[:,None]-c*P.sum(1)
    if one:val[:,[1,3]]=-10
    return (val-val.max(1,keepdims=True)>=-1e-12).argmax(1)
def score(counts,a,truth,c=.12,late=False,one=False):
    g=rules(counts,late)[np.arange(len(a)),a]
    return (g[:,0]*S+(0 if one else g[:,1]*T))@truth-c*P[a].sum(1)
