import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import json,sys
from time import perf_counter
from concurrent.futures import ProcessPoolExecutor
from agent import *
from streams import D,N,stream

def task(shelf,data,cap,engine=Online,record_base=False):
    X,labels=data
    start=perf_counter()
    m=engine(X.shape[1],shelf,cap,len(X))
    p=[];trace=[]
    for j,(x,label) in enumerate(zip(X,labels),1):
        p.append(m.predict(x))
        m.feedback(x,label)
        if j%m.every==0:
            trace.append([j,[factors(e) for e in m.g[1:]]])
    lost=shelf.finish(m.g)
    ms=1000*(perf_counter()-start)
    log=dict(trace=trace,calls=m.calls,after=shelf.snapshot(),lost=lost,
          evals=m.evals,binds=m.binds,fit=m.fit,extra=m.extra,skip=m.skip,work=m.work,ms=ms)
    if record_base:log["nbase"]=getattr(m,"nbase",0)
    return np.array(p),log

def evaluate(p,r,meta):
    phase,tag,truth,y=meta
    err=(p-y)**2
    hit=len(y)+1
    for j,terms in reversed(r['trace']):
        if set(terms)!=set(truth):break
        hit=j
    r.update(early=float(err[:30].mean()),loss=float(err.mean()),late=float(err[-18:].mean()),
        steps=hit,correct=int(hit<=len(y)))
    return r

def run_seed(seed,cap=3600,policies=POLICIES,shelftype=Shelf):
    rng=np.random.default_rng([seed,996])
    agents={k:shelftype(k,seed) for k in policies}
    seq=[]
    for data,meta in stream(seed):
        result={}
        for k in rng.permutation(policies).tolist():
            p,r=task(agents[k],data,cap)
            result[k]=evaluate(p,r,meta)
        seq.append(dict(phase=meta[0],tag=meta[1],truth=meta[2],arms=result))
    return dict(seed=seed,cap=cap,tasks=seq)

def emit(fn,start,count):
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv)>1 else 4) as ex:
        for row in ex.map(fn,range(start,start+count)):
            print(json.dumps(row,allow_nan=False,separators=(',',':')),flush=True)
if __name__=='__main__':emit(run_seed,341000,48)
