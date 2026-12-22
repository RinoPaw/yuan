import time,json,hashlib
import numpy as np
from env_lab import CausalStreamState,build_episode_data,eval_physics
from yuan_dyn import YuanAtomicHead,fmt_expr
from baselines import RLSLinearHead,Poly2DictHead
def stream(seed,wrong,N):
    rng=np.random.default_rng(seed)
    X=build_episode_data(rng,N+32,n_opts=1)[:,0,:]
    cs=CausalStreamState(10)
    _,dx,mx=map(np.asarray,zip(*(cs.step(x) for x in X)))
    wdx=dx.copy(); wmx=mx.copy()
    rr=np.random.default_rng(wrong)
    for t in range(2,len(X)):
        j=int(rr.integers(max(1,t-32),max(2,t-1))) if t>2 else 1
        wdx[t]=X[t]-X[j-1]; wmx[t]=mx[j]
    y,_=eval_physics('headwind',X,dx,mx)
    return tuple(a[32:] for a in (X,dx,mx,wdx,wmx,y))
all_rows=[]
for i in range(1,17):
    key=f'LEO-20261222-0926/A/headwind/dev/{i:02d}'
    seed=int(hashlib.sha256(key.encode()).hexdigest()[:16],16)
    s=np.random.SeedSequence(seed).spawn(5)
    train=stream(s[0],s[3],160); test=stream(s[1],s[4],120)
    y=train[-1]+np.random.default_rng(s[2]).normal(0,.03,160)
    row={'i':i,'dev_root':seed}
    for name,head,pair in (
      ('yuan_time',YuanAtomicHead(10,temporal=True),(1,2)),
      ('yuan_no',YuanAtomicHead(10,temporal=False),(1,2)),
      ('yuan_wrong',YuanAtomicHead(10,temporal=True),(3,4)),
      ('rls_time',RLSLinearHead(10,temporal=True),(1,2)),
      ('poly2_time',Poly2DictHead(10,temporal=True),(1,2))):
        start=time.perf_counter()
        for x,dx,mx,z in zip(train[0],train[pair[0]],train[pair[1]],y):
            head.observe(x,dx,mx,z)
        p=head.predict(test[0],test[pair[0]],test[pair[1]])
        mse=float(np.mean(np.square(p-test[-1])))
        row[name]={'mse':mse,'ms':1000*(time.perf_counter()-start),'temporal':bool(head.has_temporal_node()),'expr':[fmt_expr(e) for e in head.active_exprs()]}
    row['joint']=row['yuan_time']['mse'] <= .9*min(row['yuan_no']['mse'],row['yuan_wrong']['mse'])
    print(json.dumps(row),flush=True); all_rows.append(row)
summary={'joint':sum(r['joint'] for r in all_rows),'median_mse':{k:float(np.median([r[k]['mse'] for r in all_rows])) for k in ('yuan_time','yuan_no','yuan_wrong','rls_time','poly2_time')},
'median_rel_gain':{k:float(np.median([1-r['yuan_time']['mse']/r[k]['mse'] for r in all_rows])) for k in ('yuan_no','yuan_wrong','rls_time','poly2_time')}}
print(json.dumps(summary),flush=True)

