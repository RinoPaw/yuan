from shared import *
def bellman(h,fee=.24,prior=1.,prev=0):
    # Under stationary model, no new evidence if declining, so stopping suffices.
    take=np.zeros((h,h+prev+1),bool)
    v=np.zeros(prev+h+1)
    for j in range(h-1,-1,-1):
        n=prev+j
        mu=(np.arange(n+1)+prior)/(n+2*prior)
        val=np.abs(2*mu-1)-fee+mu*v[1:]+(1-mu)*v[:-1]
        take[j,:n+1]=val>1e-12
        v=np.maximum(val,0.)
    return take,v
def exact(take,strength,fee=.24):
    # True physical law used only to grade the policy under a fixed condition
    g=4*strength**2
    p=(1+g)/2
    mass=np.ones(1);reward=count=0.
    for j,dec in enumerate(take):
        w=mass*dec[:j+1]
        count+=w.sum()
        reward+=w@(g*np.where(2*np.arange(j+1)>=j,1,-1)-fee)
        mass=np.r_[w*(1-p),0]+np.r_[0,w*p]
    return np.array([reward,count,mass.sum()])
def run(X,mode,policy,seed,prior=1,pre=None):
    n,t=X.shape
    r=np.random.default_rng([seed,133])
    if pre is None:
        k=np.zeros(n,dtype=int);m=k.copy()
    else:
        k=pre.copy();m=np.full(n,policy.shape[1]-t-1)
    active=np.ones(n,bool)
    Y=np.zeros((n,t,3),np.int8)
    for j in range(t):
        mu=(2*k-m)/(m+2*prior)
        if mode=='dp':
            active&=policy[j,k]
        elif mode=='ts':
            active=np.abs(2*r.beta(k+prior,m-k+prior)-1)>.24
        elif mode=='warm':
            active=(j<64)|(np.abs(mu)>.24)
        elif mode=='now':
            active=np.abs(mu)>.24
        elif mode=='all':pass
        else:raise ValueError(mode)
        # First guess +1. At second guess only Z,S,V are accessible when active.
        e=X[:,j]
        b=np.ones(n,dtype=int)
        u=e[active]
        b[active]=Z[u]*S[u]*V[u]*np.where(mu[active]>=0,1,-1)
        Y[:,j,0]=active
        Y[:,j,1]=b
        Y[:,j,2]=S[e]+b*T[e]
        k[active]+=(Z[u]*S[u]*V[u]==T[u])
        m+=active
    return Y
def net(Y):
    return Y[:,:,2]-.24*Y[:,:,0]
