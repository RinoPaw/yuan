import numpy as np, gzip, json, lzma, hashlib, pathlib, itertools, sys
from run_stage2 import build_shuffled_pool, SIGMA_OBS, SCHEDULE
from env_lab import eval_physics, CausalStreamState
from env_stage2 import update_energy
def external(seed):
    rng=np.random.default_rng(seed*131+19)
    pools,h=build_shuffled_pool(rng,640,'hazard')
    rng.normal(0,SIGMA_OBS,640)
    nc=rng.normal(0,SIGMA_OBS,640)
    if seed<90000000: route=np.repeat(SCHEDULE,160)
    else:
        order=list(itertools.permutations(SCHEDULE[:3]))[(seed-91527001)%6]
        route=np.repeat(order+order[:1],np.random.default_rng(seed*937).permutation([110,140,180,210]))
    return pools,h,nc,route
def process(name,pack=False):
    raw=name+'.jsonl.gz'
    payload=name+'.arc'
    if pack:
        with gzip.open('../evidence/'+raw,'rt') as f: rows=[json.loads(line) for line in f]
        al=np.concatenate([np.asarray(r[3]) for r in rows])
        meta=[r[:3] for r in rows]
        ctl=al[:,2]+al[:,7]*8+al[:,8]*16
        assert ctl.max()<256
        with lzma.open(payload,'wb',preset=3) as f:
            f.write((json.dumps(meta)+'\n').encode())
            f.write(ctl.astype('u1').tobytes())
            f.write(np.diff(al[:,11:13].T,axis=1,prepend=0).astype('<i4').tobytes())
            f.write(al[:,9].astype('<f8').tobytes())
    with lzma.open(payload,'rb') as f:
        meta=json.loads(f.readline())
        n=sum(m[2][1] for m in meta)
        ctl=np.frombuffer(f.read(n),dtype='u1')
        counts=np.frombuffer(f.read(n*8),dtype='<i4').reshape(2,n).cumsum(axis=1)
        bound=np.frombuffer(f.read(),dtype='<f8')
        assert len(bound)==n
    cache={}
    a=0
    sha=hashlib.sha256()
    with gzip.open(raw,'xb',compresslevel=3) as f:
        for idx,(label,seed,metrics) in enumerate(meta):
            if seed not in cache: cache[seed]=external(seed)
            xs,h,nc,route=cache[seed]
            cs=CausalStreamState()
            E=2.5
            steps=[]
            for t in range(metrics[1]):
                tab=int(ctl[a]); j=tab%8
                x=xs[t]
                d,c=eval_physics(route[t],*cs.peek_features(x))
                cs.step(x[j])
                steps.append([t+1,float(E),j,float(x[j,0]),float(d[j]),float(c[j]),float(h[t,j]),float((tab>>3)&1),tab>>4,float(bound[a]),float(nc[t]),int(counts[0,a]),int(counts[1,a])])
                E,alive=update_energy(E,c[j]+nc[t],0.65,5.0)
                a+=1
            if pack:
                orig=rows[idx][3]
                assert steps==orig,(idx,seed,label,next((s,o) for s,o in zip(steps,orig) if s!=o))
            line=(json.dumps([label,seed,metrics,steps])+'\n').encode()
            sha.update(line)
            f.write(line)
    assert a==n
    print(name,n,sha.hexdigest(),flush=True)
if __name__=='__main__':
    for name in sys.argv[2:]: process(name,sys.argv[1]=='pack')
