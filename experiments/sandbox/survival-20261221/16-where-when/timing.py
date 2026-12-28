import numpy as np,csv,gzip,time,resource
from testC2 import e,lags,predict
labels=['now','delay','receipt','shift','early1','early2','early3','ridge','ridgeDelay']
def world(s,u,c):
    P=[e.plot(s,j,(c>>j)&1,u) for j in (0,1)]
    v=np.stack([r[0] for r in P],axis=1)
    x,y=v[:,:,:2],v[:,:,2]
    days=np.stack([r[1] for r in P],axis=1)
    def ripe(g,b,a):return (g==100)*6*b*np.minimum(1.,2*(1.-a/6))
    z=np.maximum(ripe(*days[:,:,3:6].transpose(2,0,1)),ripe(*days[:,:,6:].transpose(2,0,1)))
    assert np.allclose(z[3::4],y[1:])
    return x,y,z,lags(x),np.random.default_rng([s,41]).integers(2,size=25)
def vote(p,coin):return int(coin) if p[0]==p[1] else int(p[1]>p[0])
def step(x,y,z,l,tie):
    H=[[0],[0]]
    for t in range(1,25):
        k=t-l[t]
        P=np.zeros((9,2))
        for j,h in enumerate(H):
            for delay in (0,1):
                hh=[i for i in h if i==0 or i<t-delay]
                fallback=predict('mean',x,y,t,j,hh)
                P[7+delay,j]=predict('ridge',x,y,t,j,hh)
                P[delay,j]=y[k,j] if k in hh else fallback
                i=k-1 if k>1 else (0 if k==0 else -1)
                P[3-delay,j]=y[i,j] if i in hh else fallback
            for p in (1,2,3):
                P[3+p,j]=z[4*k-p-1,j] if 0<k<=12 and k in h else P[0,j]
        a=[vote(p,tie[t]) for p in P]
        H[a[7]].append(t)
        yield [t*4,l[t],int(tie[t]),*x[t].ravel(),*y[t],*P.ravel(),*a,*y[t,a]]
def generate():
    with gzip.open('A.csv.gz','xt',compresslevel=2) as f:
        w=csv.writer(f)
        w.writerow('s u c day lag tie te qe tw qw ye yw'.split()+[m+p for m in labels for p in ['E','W']]+[m+'A' for m in labels]+labels)
        for s in range(369000,369128):
            for u in [47,48,49]:
                for c in [1,2]:
                    w.writerows([s,u,c,*row] for row in step(*world(s,u,c)))
    print(time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__':generate()
