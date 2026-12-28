import numpy as np, time,json,resource
from bench_seconds import eval_rule,YuanMinimalV2,DictOnlineBaseline
from pathlib import Path
def trial(seed,D,model):
    T=3600
    r=np.random.default_rng(seed)
    rng=np.random.default_rng(seed+100)
    dist=r.uniform(.2,1.4,4)
    coins=r.random(T);picks=r.integers(0,4,T)
    model_cls={'Yuan':YuanMinimalV2, 'D2':DictOnlineBaseline}[model]
    m=model_cls(D)
    buf=[];slots=[];stats=[];s=[];rss=[]
    t0=time.perf_counter()
    for j in range(T):
        X=rng.uniform(-1,1,(4,32))[:,:D].copy()
        rule=['R_d1','R_d2','R_neg'][(j//300)%3]
        y=np.clip(eval_rule(rule,X),-1,1)
        p=np.clip(m.predict(X),-1,1)
        k=picks[j] if coins[j]<.18 else int(np.argmax(5+4*p-dist))
        obs=np.clip(y[k]+rng.normal(0,.035),-1,1)
        m.observe(X[k],obs)
        s.append((np.mean((p-y)**2),5+4*obs-dist[k]))
        if (j+1)%900==0:
            stats.append(time.perf_counter()-t0)
            buf.append(len(m.buf_x));slots.append(len(m.bank))
            rss.append(int(Path('/proc/self/statm').read_text().split()[1]))
    arr=np.array(s).reshape(-1,300,2)
    return dict(seed=seed,D=D,model=model,sec=stats[-1],chunk=np.diff([0]+stats).tolist(),mse=float(arr[:,:,0].mean()),net=float(arr[:,:,1].mean()),late=float(arr[:,150:,0].mean()),ev=m.cand_evals,slots=slots,buf=buf,rss_pages=rss,by_cycle=arr.reshape(4,-1,2).mean(axis=1).tolist())
if __name__=='__main__':
    for i,seed in enumerate(range(9200,9204)):
        for d in ([16,32] if i<2 else [32,16]):
            for m in (['D2','Yuan'] if i%2 else ['Yuan','D2']):
                print(json.dumps(trial(seed,d,m)),flush=True)

