from place16 import *
with gzip.open('D.csv.gz','rt') as f:
    r=csv.reader(f);next(r);D=np.array(list(r),float).reshape(256,2,2,2,2,15,-1)
I=np.random.default_rng(402).integers(256,size=(20000,256))
def ci(z):
    return np.round([z.mean(),*np.quantile(z[I].mean(1),[.0125,.9875])],6)
with open('Dmeans.csv','x') as f:
    w=csv.writer(f)
    w.writerow('repeated hidden error removed method correct wrong blank known unknown unknownWrong coverage precision recall falseRead net025 net1 net3'.split())
    for r,h,j,m in np.ndindex(2,2,2,2):
        a=D[:,r,h,j,m]
        A=a[...,8:].astype(int);V=a[...,6:7].astype(int);K=a[...,7].astype(bool)
        assert np.all(K.sum(1)==15-5*m)
        assert np.all(A[...,3]==np.where(A[...,0]==A[...,1],A[...,0],-1))
        assert np.all((A==V)<=K[...,None])
        C=A==V;W=(A>=0)&~C
        x=C.sum((0,1));y=W.sum((0,1));n=K.size
        U=(C.astype(float)-W).mean(1)
        for i,name in enumerate(['place','geo','sum','agree']):
            q=int(W[~K,i].sum())
            w.writerow([r,h,a[0,0,3],m,name,x[i],y[i],n-x[i]-y[i],K.sum(),n-K.sum(),q,(x[i]+y[i])/n,x[i]/(x[i]+y[i]),x[i]/K.sum(),q/(n-K.sum()) if m else '',*[(x[i]-b*y[i])/n for b in (.25,1,3)]])
        if m:
            print(r,h,j,x,y,U.mean(0).round(4),ci(U[:,3]-U[:,0]),ci(U[:,3]-U[:,2]))
