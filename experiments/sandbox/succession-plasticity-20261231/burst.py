"""B2: same marginal reliability, clustered misses. Fit nothing on test outcomes."""
import random,statistics
from common import *
import plasticity as B
N=96

def weather(d,n):
    # State (number of delivered updates, whether last feedback was lost)
    if d==0:return 1.
    q={(0,1):.2,(1,0):.8}
    for j in range(1,n):
        r={}
        for (k,prev),p in q.items():
            a=.8 if prev else .05
            for x,h in [((k,1),a),((k+1,0),1-a)]:
                r[x]=r.get(x,0)+p*h
        q=r
    return sum(v for (k,_),v in q.items() if k>=d)

def main(out):
    out.mkdir()
    with (out/'burst.csv').open('x',newline='') as f,archive(out/'events.jsonl.gz') as log:
        tab=Table(f)
        for fam,topo in B.FAMILIES.items():
            for seed in range(440000,440000+N):
                rng=random.Random('yuan-b2-v1-'+str(seed))
                labels=rng.sample(range(8),8)
                targets=list(rng.choice([(1,2),(2,1)]))+[rng.randint(1,3) for _ in range(2)]
                targets += [rng.randint(1,3),rng.randint(2,3),rng.randint(1,3),rng.randint(1,3)]
                tasks=[(c,labels[a],labels[(a+j)%8]) for c,a in zip(B.CUES,targets) for j in range(1,8)]
                jobs=[]
                for k in B.LOSSES:
                    b,rows,edges,m=B.setup(labels,topo,targets,k)
                    assert m['old'] and (not jobs or jobs[0][1]==m)
                    ds=[B.dist(edges,a,v) for c,a,v in tasks]
                    plans={}
                    for n in (5,8):
                        B.TICKS=n
                        plans[n]=dict(iid=[B.chance(d) for d in ds],burst=[weather(d,n-1) for d in ds],
                                      reach=[int(d<n) for d in ds])
                    jobs.append((b,m,k,plans,rows))
                coins=random.Random('b2-coins-'+str(seed))
                masks=[]
                for _ in tasks:
                    z=[coins.random()<.2]
                    for j in range(7):z.append(coins.random()<(.8 if z[-1] else .05))
                    masks.append(z)
                dump(log,['world',fam,seed,labels,targets,tasks,masks])
                B.TICKS=8
                for b,m,k,plans,rows in jobs:
                    traces=[B.intervene(b,x,z)[1] for x,z in zip(tasks,masks)]
                    dump(log,['body',k,rows,plans,traces])
                    for n,preds in plans.items():
                        hit=[t[n-1][1] for t in traces]
                        assert all(t[4][1]<=t[7][1] for t in traces)
                        r=dict(family=fam,world=seed,skip=k,n=n,hits=sum(hit))
                        for name,p in preds.items():
                            r[name+'_forecast']=statistics.mean(p)
                            r[name+'_mae']=abs(statistics.mean(p)-statistics.mean(hit))
                            r[name+'_brier']=statistics.mean((h-v)**2 for h,v in zip(hit,p))
                        tab.put(r)
                if seed%32==31:print(fam,seed,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
