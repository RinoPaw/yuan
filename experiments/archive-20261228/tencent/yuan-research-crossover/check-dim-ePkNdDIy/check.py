import json, time
import numpy as np
from bench_dim_scale import run_one,YuanMinimalV2,DictOnlineBaseline
def one(seed,D,algo):
    m=YuanMinimalV2(D) if algo=='yuan' else DictOnlineBaseline(D,2)
    obs=m.observe
    lat=[]
    def measure(x,y):
        t=time.perf_counter()
        obs(x,y)
        lat.append(1000*(time.perf_counter()-t))
    m.observe=measure
    o=run_one(m,D,seed)
    hits=[int(o['p'+str(i)]<0.02) for i in (1,2,3)]
    print(json.dumps(dict(seed=seed,D=D,model=algo,hits=hits,all3=int(all(hits)),update_ms_p99=float(np.percentile(lat,99)),update_ms_max=max(lat),**o)),flush=True)
if __name__=='__main__':
    for seed in range(5000,5004): one(seed,64,'yuan')
    for seed in range(13000,13032):
        for D in ([16,32,64] if seed%2==0 else [64,32,16]):
            one(seed,D,'yuan')
    for seed in range(13000,13008):
        for D in [32,64]: one(seed,D,'d2')
