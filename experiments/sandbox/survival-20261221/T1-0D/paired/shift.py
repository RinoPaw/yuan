from planner import *
def fork(d,e,n,seed,t=512):
    a=tape([d],n,t,seed)
    b=tape([e],n,t,seed)
    cut=np.random.default_rng([seed,0]).integers(192,321,n)
    return np.where(np.arange(t)>=cut[:,None],b,a),cut

def track(X,seed,mode,oracle=None):
    # Posterior over no change yet vs a past change in the alignment probability.
    n,t=X.shape
    idx=np.arange(n)
    Wt=np.zeros((n,t));Wt[:,0]=1
    wins=np.zeros((n,t+1));tries=np.zeros_like(wins)
    result=np.empty((n,t,3),np.int8)
    prob=np.zeros_like(Wt)
    rc=[np.random.default_rng([seed,4,i]) for i in range(n)]
    r=[np.random.default_rng([seed,133,i]) for i in range(n)]
    for j in range(t):
        if mode=='mix':
            if j:
                Wt[:,j]=Wt[:,0]/(2*(t-1)-j+1)
                Wt[:,0]-=Wt[:,j]
            w=Wt[:,:j+1]
            a=1+wins[:,[j]]-wins[:,:j+1]
            b=1+tries[:,[j]]-tries[:,:j+1]-a+1
            mu=a/(a+b)
            h=(w*mu).sum(1)
            c=(np.cumsum(w,axis=1)<np.array([ri.random() for ri in rc])[:,None]).sum(1)
            alpha=a[idx,c];beta=b[idx,c]
            prob[:,j]=1-w[:,0]
        else:
            start=0
            if mode=='oracle':start=np.where(j>=oracle,oracle,0)
            if mode=='window':start=max(0,j-32)
            alpha=1+wins[:,j]-wins[idx,start]
            beta=2+tries[:,j]-tries[idx,start]-alpha
            h=alpha/(alpha+beta)
        active=np.abs(2*np.array([ri.beta(ai,bi) for ri,ai,bi in zip(r,alpha,beta)])-1)>.24
        e=X[:,j];u=e[active]
        g=np.ones(n,dtype=int)
        g[active]=np.where(h[active]>=.5,1,-1)*Z[u]*S[u]*V[u]
        y=np.zeros(n,dtype=int)
        y[active]=Z[u]*S[u]*V[u]==T[u]
        wins[:,j+1]=wins[:,j]+y
        tries[:,j+1]=tries[:,j]+active
        result[:,j,0]=active;result[:,j,1]=g
        result[:,j,2]=S[e]+g*T[e]
        if mode=='mix':
            lik=np.where(y[:,None],mu,1-mu)
            w*=np.where(active[:,None],lik,1.)
            w/=w.sum(1,keepdims=True)
    return result,prob
