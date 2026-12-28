from calibrate import *
names=['ridge','direct','empty','positive','bit','other','random','original']
def run(s,u,c,w):
    x,y,z,l,tie=world(s,u,c)
    r=np.random.default_rng([s,55]).random((25,2))
    @lru_cache(None)
    def compute(t,j,h):
        k=t-l[t]
        b=predict('ridge',x,y,t,j,h)
        if k not in h:
            return [b]*7+[predict('mean',x,y,t,j,h)]
        a=y[k,j]
        alt=y[h[1+int(r[t,j]*(len(h)-1))],j] if len(h)>1 else b
        return [b,a,0 if a==0 else b,a if a>0 else b,6 if a>0 else 0,b,alt,a]
    for i,m in enumerate(names):
        H=[(0,),(0,)]
        for t in range(1,25):
            k=t-l[t]
            idx=[j for j in (0,1) if k in H[j]]
            q=idx[0] if len(idx)==1 else -1
            lo,hi=[compute(t,j,h) for j,h in enumerate(H)]
            votes=[int(tie[t]) if a==b else int(b>a) for a,b in zip(lo,hi)]
            if q>=0:votes[5]=1-q
            a=votes[i]
            w.writerow([s,u,c,m,4*t,k,q,y[k,q] if q>=0 else -1,*y[t],a,y[t,a],*votes])
            H[a]+= (t,)
if __name__=='__main__':
    with gzip.open('C.csv.gz','xt',compresslevel=1) as f:
        w=csv.writer(f)
        w.writerow('seed u c method day k q old ye yw action gain'.split()+names)
        for s in range(371000,371128):
            for u in U:
                for c in [1,2]:run(s,u,c,w)
            if (s-371000)%16==15:print(s,time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
