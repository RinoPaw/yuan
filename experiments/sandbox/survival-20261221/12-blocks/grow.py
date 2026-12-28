from blocks12 import *
from planner import GIVEN
names=('cold','open','warm','fixed')
def grow(seed):
    t0=time.process_time_ns();lib,spent=acquire(seed);ms=(time.process_time_ns()-t0)/1e6
    ps={k:init('warmGateRandom',seed,{'cold':(),'open':(),'warm':lib,'fixed':GIVEN}[k]) for k in names}
    books={k:() for k in names}
    seq=[];rng=np.random.default_rng([seed,777])
    for it,(data,(kind,cycle,terms,truth)) in enumerate(stream(seed)):
        item={}
        for a in rng.permutation(names).tolist():
            pol=ps[a];t0=time.process_time_ns()
            if a in ('open','cold'):menu(pol,books[a])
            p,g,cost,calls,_=trial(pol,data)
            if a in ('open','cold'):
                adds=extract(tuple(product(t) for t in g))
                if a=='open':adds={(1,)*sum(q) for q in adds}
                books[a]=frontier(set(books[a])|set(adds))
            cpu=(time.process_time_ns()-t0)/1e6
            assert sum(cost)<=data[2]
            key=abstract(product(terms[0]))
            offered=any(key in parts for parts in pol.menu.values())
            item[a]=[float(np.mean((p-truth)**2)),int(set(g)==set(terms)),sum(cost),cpu,offered,books[a],calls]
        seq.append([kind,cycle,data[2],terms,item])
    return [seed,lib,spent,ms,seq]
if __name__=='__main__':
    with gzip.open('grow.jsonl.gz','xt') as f:
        for i in range(354200,354224):
            print(json.dumps(grow(i),separators=(',',':'),allow_nan=False),file=f,flush=True)
            print(i,time.process_time(),flush=True)
