from pathlib import Path
import csv
import numpy as np
root=Path(__file__).resolve().parent
rows=list(csv.DictReader((root/'routing.csv').open()))
data={}
for r in rows:
    d=data.setdefault(r['method'],{})
    assert int(r['map']) not in d
    d[int(r['map'])]=r
def get(method,metric):
    return np.array([float(data[method][s][metric]) for s in range(261480,261736)])
for m in data:
    print(m,*(round(get(m,k).mean().item(),2) for k in ('total','back','n')))
idx=np.random.default_rng(20261224).integers(256,size=(20000,256),dtype=np.int32)
res=[]
def pair(model,control):
    line=[model,control]
    for k in ['total','back','early','late']:
        a,b=get(model,k),get(control,k)
        x=a-b
        wins=int((x>1e-7).sum());losses=int((x< -1e-7).sum())
        lo,hi=np.quantile(x[idx].mean(axis=1),[.025,.975])
        res.append([model,control,k,len(x),a.mean(),b.mean(),x.mean(),wins,len(x)-wins-losses,losses,lo,hi])
        line.append(f'{x.mean():+.2f} [{lo:.2f},{hi:.2f}] {wins}/256' if k in ('total','back') else f'{x.mean():+.2f}')
    print(*line)
for m in ('nomem','fixed11off','batch13','batch29'):
    pair('fast_'+m,m)
    pair('fast_'+m,'slow_'+m)
for m in ('yuan','now29','fast_fixed11off','fast_batch13','fast_batch29'):
    pair('fast_nomem',m)
for m in ('nomem','batch13','batch29'):
    pair('yuan',m)
with (root/'routing_paired.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('model,control,metric,maps,model_mean,control_mean,mean_delta,wins,ties,losses,low95,high95'.split(','))
    w.writerows(res)
