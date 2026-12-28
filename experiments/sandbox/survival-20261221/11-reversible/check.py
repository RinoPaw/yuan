from run import *
import gc
jobs={}
for s,k,T,j,tr,L in map(json.loads,gzip.open('scored.jsonl.gz','rt')):
    if s in (61241001,61241002,61241047,61241048):
        r=np.random.default_rng(s);assert T==r.integers(72,121)
        X=r.uniform(-1,1,(T+120,2));g=r.normal(size=T+120)
        rg=np.random.default_rng(s*43);u=rg.uniform(.25,.75);w=rg.choice([-1,1],2)*[u,1-u]
        O=np.r_[np.clip(X[:T]@w+.035*g[:T],-1,1),np.array(L)[:,1]]
        jobs[s,k]=X,y.features(X),O,np.array(L)
print('jobs',len(jobs))
stats={'plain':[],'keep':[]}
for n,(X,F,O,A) in enumerate(jobs.values()):
    for m in (['plain','keep'] if n%2==0 else ['keep','plain']):
        q=Plane('hybrid') if m=='plain' else Keeper()
        t0=time.process_time_ns()
        if m=='plain':
            def step(t):
                h=q.predict(F[t:t+1])[0];q.observe(X[t],O[t]);return h
            pred=[step(t) for t in range(len(X))]
        else:pred=[q.step(X[t],F[t:t+1],O[t])[0][1] for t in range(len(X))]
        stats[m].append((time.process_time_ns()-t0)/len(X)/1e6)
        assert np.array_equal(pred[-120:],A[:,2 if m=='plain' else 3])
print('matches per policy',len(jobs)*120)
for m in stats:print(m,np.mean(stats[m]),np.median(stats[m]))
print('overhead',np.mean(stats['keep'])/np.mean(stats['plain'])-1)
