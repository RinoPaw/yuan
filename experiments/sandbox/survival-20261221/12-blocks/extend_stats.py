from extend import *
import csv
R=dict(map(json.loads,gzip.open('extend.jsonl.gz','rt')))
assert list(R)==list(range(354300,354324))
Z=[];V=[]
for s,r in R.items():
    for k in Dnames:
        assert len(r[k])==36
        for j,q in enumerate(r[k]):
            seen=r[k][j-1][4] if j else []
            offer={n for n in seen if n>=3}
            if k=='extend':offer|={n+1 for n in seen if n<4}
            if k in ('open','extend'):assert q[3]==sorted(offer)
            if k=='replay':assert q[3]==R[s^1]['extend'][j][3]
idx=np.random.default_rng(3421).integers(0,12,(20000,12))
for part in ['all','first9','last9']:
    data={}
    for k in Dnames:
        A=[v[k] for v in R.values()]
        if part=='first9':A=[r[:9] for r in A]
        if part=='last9':A=[r[-9:] for r in A]
        data[k]=np.array([[p[:3] for p in r] for r in A]).mean(axis=1)
        Z.append([part,k,*data[k].mean(axis=0),sum(4 not in r[-1][4] for r in A)])
    for k in ['open','fixed','replay']:
        for j,m in enumerate(['mse','hit','work']):
            X=(data['extend'][:,j]-data[k][:,j]).reshape(12,2).mean(1)
            V.append([part,k,m,X.mean(),*np.quantile(X[idx].mean(1),[.025,.975])])
for n,h,t in [('extendmeans','part arm mse hit work streams_without_order4',Z),('extendeffects','part ref metric delta lo hi',V)]:
    with open(n+'.csv','x') as f:
        w=csv.writer(f);w.writerow(h.split());w.writerows(t)
