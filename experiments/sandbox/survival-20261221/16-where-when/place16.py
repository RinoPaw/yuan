import csv,gzip,numpy as np,time
sites=np.array([[116.,64],[134.,56],[80.,72],[44.,64],[138.,22]])
def sample(s,m):
    r=np.random.default_rng([s,m])
    P=sites
    if m:
        t=r.uniform(0,2*np.pi,5)
        q=np.column_stack([np.cos(t),np.sin(t)])*4
        P=np.concatenate((sites,sites+q,sites-q))
    n=len(P)
    labels=np.r_[r.permutation(n),r.permutation(n)]
    t=r.uniform(0,2*np.pi,n*2)
    rel=np.column_stack([np.cos(t),np.sin(t)])*(3*np.sqrt(r.random((n*2,1))))
    pos=P[labels]-rel
    assert np.all(pos>0) and np.all(pos<[160,120])
    delta=np.diff(pos,axis=0,prepend=pos[:1])
    L=np.linalg.norm(delta,axis=1)
    err=r.standard_normal(delta.shape)*L[:,None]
    return labels,delta,err,rel,L.cumsum()
def read(archive,query):
    d=np.linalg.norm(query[:,None,:]-archive[None,:,:],axis=-1)
    ix=d.argmin(1)
    return ix,d[np.arange(len(query)),ix]
def trial(s,m,f,g):
    labels,d,eps,v,L=sample(s,m)
    n=len(labels)//2
    for i in range(2*n):g.writerow([s,m,i,labels[i],*d[i],*eps[i],*v[i]])
    target=np.argsort(labels[:n])[labels[n:]]
    for sigma in (0.,.01,.03):
        p=(d+sigma*eps).cumsum(0)
        out=[];dist=[]
        for x in (p,v,p+v):
            j,r=read(x[:n],x[n:])
            out.append(j);dist.append(r)
        if sigma==0:assert np.array_equal(out[2],target)
        travel=L[n:]-L[target]
        for j in range(n):f.writerow([s,m,sigma,j,target[j],travel[j],*[k[j] for k in out],*[k[j] for k in dist]])
if __name__=='__main__':
    with gzip.open('B.csv.gz','xt') as a,gzip.open('sensors.csv.gz','xt') as b:
        f=csv.writer(a);g=csv.writer(b)
        f.writerow('s dense error i answer travel body relative object rb rr ro'.split())
        g.writerow('s dense i truth dx dy noiseX noiseY rx ry'.split())
        for s in range(374000,374256):
            for m in [0,1]:trial(s,m,f,g)
    print('CPU',time.process_time())
