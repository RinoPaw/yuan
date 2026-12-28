from content import *
import ecoD
def sample(s,u,c,J):
    dates=np.arange(0,97,4)
    if J:
        change=np.random.default_rng([s,91]).integers(-1,2,size=25)
        change[[0,12,14,24]]=0
        dates+=change
    v=np.stack([ecoD.plot(s,j,(c>>j)&1,u,set(dates))[0] for j in (0,1)],axis=1)
    x,y=v[:,:,:2],v[:,:,2]
    if not J:
        assert np.array_equal(v,np.stack([e.plot(s,j,(c>>j)&1,u)[0] for j in (0,1)],axis=1))
    tie=np.random.default_rng([s,41]).integers(2,size=25)
    r=np.random.default_rng([s,55]).random((25,2))
    l=lags(x)
    H=[[0],[0]]
    for t in range(1,25):
        k=t-l[t]
        p=[]
        for j,h in enumerate(H):
            b=predict('ridge',x,y,t,j,h)
            if k not in h:p.append([b]*7);continue
            m=y[k,j]
            alt=y[h[1+int(r[t,j]*(len(h)-1))],j] if len(h)>1 else b
            p.append([b,m,0 if m==0 else b,m if m>0 else b,6 if m>0 else 0,b,alt])
        a=[vote(v,tie[t]) for v in zip(*p)]
        if k>0:a[5]=int(k in H[0])
        yield [s,u,c,J,t,dates[t],k,*y[t],*a]
        H[a[0]].append(t)
if __name__=='__main__':
    with gzip.open('D.csv.gz','xt') as f:
        w=csv.writer(f);w.writerow('s u c jitter t day k ye yw'.split()+names[:7])
        for s in range(372000,372128):
            for u in [47,48,49]:
                for c in (1,2):
                    for j in (0,1):w.writerows(sample(s,u,c,j))
    print(time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
