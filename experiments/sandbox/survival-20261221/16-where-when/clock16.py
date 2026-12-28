from timing import *
import ecoD
def actual(X,T):
    days=np.arange(T[0],T[-1]+1)
    V=np.array([np.interp(days,T,h) for h in X.T])
    n=len(days);q=(V*V).sum(0).cumsum()
    dot=sum(np.correlate(v,v,'full')[n:] for v in V)
    err=(q[:-1][::-1]+q[-1]-q[:-1]-2*dot)/np.arange(n-1,0,-1)
    return 1+int(err.argmin())
def augmented(U,Y,v):
    if not len(Y):return 0.
    scale=np.ptp(U,axis=0);scale[scale==0]=1.
    mu=U.mean(0);V=(U-mu)/scale
    coef=np.linalg.solve(V.T@V+np.eye(U.shape[1]),V.T@(Y-Y.mean()))
    return np.clip(Y.mean()+((v-mu)/scale)@coef,0,6)
def one(s,u,c,jit):
    T=np.arange(0,97,4)
    if jit:
        d=np.random.default_rng([s,91]).integers(-1,2,25)
        d[[0,12,14,24]]=0
        T+=d
    v=np.stack([ecoD.plot(s,j,(c>>j)&1,u,set(T))[0] for j in (0,1)],1)
    X,Y=v[:,:,:2],v[:,:,2]
    tie=np.random.default_rng([s,41]).integers(2,size=25)
    L=lags(X);H=[[0],[0]];last=[0,None]
    B=np.zeros((25,2,6));B[:,:,:2]=X
    for t in range(1,25):
        lag=actual(X[1:t+1,:,0],T[1:t+1]) if t>1 else 999
        def near(k):
            if k>T[t]:return -1
            return int(np.abs(T[:t]-(T[t]-k)).argmin())
        keys=t-L[t],near(lag),near(u)
        P=[]
        for j,h in enumerate(H):
            f=last[j]
            B[t,j,2]=T[t]-T[t-1]
            if f is not None:B[t,j,3:]=[1,t-f,T[t]-T[f]]
            b=predict('ridge',X,Y,t,j,h)
            p=[b]+[Y[i,j] if i in h else b for i in keys]
            for aux in [[2],[3,4],[3,5]]:
                V=B[:,j][:,[0,1]+aux]
                p.append(augmented(V[h[1:]],Y[h[1:],j],V[t]))
            P.append(p)
        votes=[vote(a,tie[t]) for a in zip(*P)]
        a=votes[0]
        yield [s,u,c,jit,t,T[t],*keys,lag,*Y[t],*votes]
        H[a].append(t)
        if Y[t,a]>0:last[a]=t
if __name__=='__main__':
    with gzip.open('../15-timing/D.csv.gz','rt') as old,gzip.open('A.csv.gz','xt',compresslevel=2) as f:
        r=csv.reader(old);next(r)
        w=csv.writer(f);w.writerow('s u c jitter t day k kt ko lag ye yw ridge index time known gap ordinal elapsed'.split())
        for b in (372000,373000):
            for s in range(b,b+128):
                for u in (47,48,49):
                    for c in (1,2):
                        for j in (0,1):
                            for z in one(s,u,c,j):
                                if b==372000:
                                    orig=list(map(float,next(r)))
                                    assert orig[:11]==z[:7]+z[10:14]
                                w.writerow(z)
                if s%16==15:print(s,time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
        assert next(r,None) is None
