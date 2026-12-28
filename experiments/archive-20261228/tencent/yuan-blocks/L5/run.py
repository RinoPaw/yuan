import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import sys,json,gzip,time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from planner import ARMS,GIVEN,Policy,Player,factors
from labdata import stream

def trial(policy,data):
    X,Y,cap=data
    start=time.perf_counter()
    m=Player(policy,cap,X.shape[1],len(Y))
    if hasattr(policy,"finish"):m.cost["routing"]+=1
    p=np.array([m.step(x,y) for x,y in zip(X,Y)])
    if hasattr(policy,"finish"):policy.finish(m)
    ms=(time.perf_counter()-start)*1e3
    assert m.left>=0 and not m.pending and len(m.calls)==9
    cost=[m.cost[k] for k in ['fit','base','routing','bind','extra','audit']]
    return p,[factors(t) for t in m.g[1:]],cost,''.join('F' if k==-1 else str(k) for k in m.calls),ms

def batch(seed,arms=ARMS,lib=GIVEN,factory=Policy):
    agents={k:factory(k,seed,lib) for k in arms}
    rng=np.random.default_rng([seed,172])
    tasks=[]
    for data,(kind,cycle,terms,target) in stream(seed):
        results={}
        for arm in rng.permutation(arms).tolist():
            p,g,cost,calls,ms=trial(agents[arm],data)
            err=(p-target)**2
            results[arm]=[round(float(err.mean()),10),round(float(err[:30].mean()),10),
                          int(set(g)==set(terms)),cost,calls,round(ms,4)]
        tasks.append([kind,cycle,data[2],terms,results])
    return [seed,lib,tasks]
def execute(fn,start,count,path):
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv)>1 else 4) as pool,gzip.open(path,'wt') as f:
        for row in pool.map(fn,range(start,start+count)):
            print(json.dumps(row,separators=(',',':'),allow_nan=False),file=f,flush=True)
            if row[0]%8==7:print(row[0],flush=True)
if __name__=='__main__':execute(batch,351000,48,'main.jsonl.gz')
