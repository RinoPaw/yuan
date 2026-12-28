import sys
sys.path.insert(0,'ref')
from contrast import *
def tape(env,n,t,seed):
    rng=np.random.default_rng(seed)
    Y=[]
    for start in env:
        Y.append(make(start,n,t,int(rng.integers(2**31))))
    return np.hstack(Y)
def physical(d):
    if d=='direct':
        return np.where(S==Z,.8,.2)*np.where(T==V,.8,.2)/4
    return law(d)
def value(g,p):
    return payoff(g)@p-.12*P.sum(1)
def report(x,m=1):
    x=x.reshape(len(x),-1).mean(1)
    r=np.random.default_rng(900956)
    a=np.array([x[r.integers(0,len(x),(400,len(x)))].mean(1) for _ in range(50)])
    return np.round([x.mean(),*np.quantile(a,[.025/m,1-.025/m])],6)
