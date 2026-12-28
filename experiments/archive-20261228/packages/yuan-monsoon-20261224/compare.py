"""Paired means by map. All CIs are pointwise exploratory bootstrap intervals."""
from pathlib import Path
from collections import defaultdict
import csv
import numpy as np
root=Path(__file__).resolve().parent
data=list(csv.DictReader((root/'scores.csv').open()))
groups=defaultdict(dict)
for row in data:
    subsets=groups[row['set']]
    method=row['method']
    d=subsets.setdefault(method,{})
    assert row['map'] not in d
    d[row['map']]=row
    assert abs(sum(float(row[k]) for k in ('firstA','firstB','back'))-float(row['total']))<1e-7
    assert abs(sum(float(row[k]) for k in ('backEarly','backLater'))-float(row['back']))<1e-7
out=[]
def test(name,x,ref,met):
    t=x[ref]; other=x[met]
    maps=sorted(t)
    assert maps==sorted(other)
    n=len(maps)
    assert n==(256 if name=='fresh' else 8)
    def get(group,k):return np.array([float(group[i][k]) for i in maps])
    rng=np.random.default_rng(20261224)
    idx=rng.integers(n,size=(20000,n),dtype=np.int32)
    row=[ref+' vs '+met]
    for k in ('total','back','firstA','firstB','backEarly','backLater','backA','backB'):
        a,b=get(t,k),get(other,k)
        delta=a-b
        q=np.quantile(delta[idx].mean(axis=1),[.025,.975]) if n>8 else [None,None]
        wins=int((delta>1e-7).sum()); losses=int((delta< -1e-7).sum())
        out.append([name,ref,met,k,n,a.mean(),b.mean(),delta.mean(),wins,n-wins-losses,losses,*q])
        interval=' [{:.2f},{:.2f}]'.format(*q) if n>8 and k in ('back','total') else ''
        row.append(f'{delta.mean():+.2f}'+(f' ({wins}/{n})' if k in ('back','total') else '')+interval)
    print(*row)
for name,x in groups.items():
    print(name,'total, back, A, B, backEarly, backLater, backA, backB')
    for method in ('batch13','batch29','now29','nomem','no_prune','fixed11','given5'):
        test(name,x,'yuan',method)
    test(name,x,'fixed11','fixed11off')
    test(name,x,'nomem','fixed11off')
    for method in x:
        a=x[method].values()
        print(method,'avg. total,back,samples,grow,prune,recall,backRecall,backRecall changed inputs',*(round(np.mean([float(r[k]) for r in a]).item(),2) for k in ('total','back','n','grow','prune','recall','backRecall','graphChangesOnReturnRecall')))
with (root/'paired.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('set,model,control,metric,maps,model_mean,control_mean,mean_delta,wins,ties,losses,low95,high95'.split(','))
    w.writerows(out)
