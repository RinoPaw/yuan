from place16 import *
def samples(s,rep):
    r=np.random.default_rng([s,1])
    t=r.uniform(0,2*np.pi,5)*(1-rep)
    q=np.column_stack([np.cos(t),np.sin(t)])*4
    P=np.concatenate((sites,sites+q,sites-q))
    n=len(P)
    y=np.r_[r.permutation(n),r.permutation(n)]
    t=r.uniform(0,2*np.pi,n*2)
    v=np.column_stack([np.cos(t),np.sin(t)])*(3*np.sqrt(r.random((n*2,1))))
    pos=P[y]-v
    d=np.diff(pos,axis=0,prepend=pos[:1])
    eps=r.standard_normal(d.shape)*np.linalg.norm(d,axis=1)[:,None]
    if not rep:
        a=sample(s,1)
        assert all(np.array_equal(w,z) for w,z in zip(a,(y,d,eps,v)))
    snap=[]
    for i,p in enumerate(pos):
        views=P-p
        sel=(np.linalg.norm(views,axis=1)<=12)&(np.arange(n)!=y[i])
        others=views[sel]-v[i]
        snap.append(r.permutation(others))
    return d,eps,v,snap,np.argsort(y[:n])[y[n:]]
def gap(A,B):
    if not len(A) or not len(B):return 0.
    dist=((A[:,None,:]-B[None,:,:])**2).sum(-1)
    return dist.min(0).sum()+dist.min(1).sum()
def appearance(snap,n):
    return np.around([[gap(a,b) for b in snap[:n]] for a in snap[n:]],9)
def experiment(s,rep,f):
    d,err,v,snap,ans=samples(s,rep)
    n=len(ans)
    for hidden in (0,1):
        masked=[x[hidden:] for x in snap]
        G=appearance(masked,n)
        for e in (.01,.03):
            p=np.cumsum(d+err*e,axis=0)+v
            L=((p[n:,None,:]-p[None,:n,:])**2).sum(-1)
            a,b,c=[np.argmin(V,axis=1) for V in (L,G,L+G)]
            for i,r in enumerate(ans):
                f.writerow([s,rep,hidden,e,i,r,a[i],b[i],c[i],len(masked[n+i]),len(masked[r]),G[i,r],L[i,r]])
if __name__=='__main__':
    with gzip.open('C.csv.gz','xt') as o:
        f=csv.writer(o)
        f.writerow('s repeated hidden error i truth place geo both seen oldSeen geoCost posCost'.split())
        for s in range(375000,375256):
            for rep in (0,1):experiment(s,rep,f)
    print('CPU',time.process_time())
