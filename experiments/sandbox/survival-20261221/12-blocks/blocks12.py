import gzip,time,json,sys,resource
import numpy as np
from planner import Player,groups,shapes,Policy,materialize
from blocks import extract,factors,abstract,product
from stop import factory
from acquire import acquire
from labdata import stream
from run import trial
arms=('basic','warmFull','warmGateRandom','warmGateFull','coldFull','coldGateRandom','coldGateFull')
def frontier(lib):
    return tuple(sorted(x for x in lib if not any(x!=z and x in shapes(z) for z in lib)))
def menu(p,lib):
    p.menu=groups(lib,6)
    p.entire=-1 if -1 in p.menu else next(iter(p.menu),None)
def init(name,seed,lib):
    if name=='basic':return Policy('basic',seed,())
    m=name[4:]
    p=factory(m[0].lower()+m[1:],seed,lib if name.startswith('warm') else ())
    assert not p.learn
    p.heads={}
    return p
def series(seed):
    t0=time.process_time_ns()
    lib,spent=acquire(seed)
    warm=(time.process_time_ns()-t0)*1e-6
    pp={a:init(a,seed,lib) for a in arms}
    mem={a:() for a in arms}
    allmem={a:set() for a in arms}
    seq=[];rng=np.random.default_rng([seed,3354])
    for it,(data,(kind,cycle,terms,target)) in enumerate(stream(seed)):
        item={}
        for a in rng.permutation(arms).tolist():
            pol=pp[a];cold=a.startswith('cold')
            start=time.process_time_ns()
            if cold:menu(pol,mem[a])
            pred,g,cost,calls,ms=trial(pol,data)
            if cold:
                adds=set(extract(tuple(product(t) for t in g)))
                mem[a]=frontier(set(mem[a])|adds)
            cpu=(time.process_time_ns()-start)/1e6
            if cold:
                allmem[a].update(adds)
                assert groups(allmem[a],6)==groups(mem[a],6)
            err=(pred-target)**2
            key=abstract(product(terms[0]))
            offered=any(key in parts for parts in pol.menu.values())
            item[a]=[float(err.mean()),float(err[:30].mean()),int(set(g)==set(terms)),sum(cost),calls,cpu,ms,offered,mem[a],len(allmem[a]),g]
        seq.append([kind,cycle,data[2],terms,item])
    return [seed,lib,spent,warm,seq]
if __name__=='__main__':
    with gzip.open(sys.argv[1]+'.jsonl.gz','xt') as out:
        for i in range(int(sys.argv[2]),int(sys.argv[3])):
            print(json.dumps(series(i),separators=(',',':'),allow_nan=False),file=out,flush=True)
            print(i,time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
