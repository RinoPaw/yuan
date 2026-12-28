from grow import *
import csv
R=list(map(json.loads,gzip.open('grow.jsonl.gz','rt')))
assert [r[0] for r in R]==list(range(354200,354224))
def write(fn,rows):
    with open(fn+'.csv','x') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
sums=[];effects=[];hits=[]
idx=np.random.default_rng(3421).integers(0,24,(20000,24))
for s,lib,spent,ms,seq in R:
    for k in ['cold','open']:
        for deg in [3,4]:
            first=next((i for i,r in enumerate(seq,1) if any(sum(t)==deg for t in r[-1][k][5])),37)
            hits.append(dict(seed=s,arm=k,degree=deg,first=first))
write('first',hits)
for part in ['all','first9','last9','first18','last18','order3','order4','simple']:
    D={}
    for a in names:
        M=[]
        for seed,lib,spent,ms,rows in R:
            vals=[r[-1][a] for i,r in enumerate(rows) if {'all':True,'first9':i<9,'last9':i>=27,'first18':i<18,'last18':i>=18,'order3':r[0]==1,'order4':r[0]==2,'simple':r[0]==0}[part]]
            M.append(np.mean([list(v[:5])+[v[3]+(ms/36 if a=='warm' else 0)] for v in vals],0))
        D[a]=np.array(M)
        keys='mse hit work cpu offer total'.split()
        sums.append(dict(part=part,arm=a,**dict(zip(keys,D[a].mean(0)))))
    for b in ['cold','warm','fixed']:
        for j,key in enumerate(keys):
            v=D['open'][:,j]-D[b][:,j]
            lo,hi=np.quantile(v[idx].mean(1),[.025,.975])
            effects.append(dict(part=part,ref=b,metric=key,delta=v.mean(),lo=lo,hi=hi))
write('growmeans',sums);write('groweffects',effects)
for a in ('cold','open'):
    for d in (3,4):
        v=np.array([t['first'] for t in hits if t['arm']==a and t['degree']==d])
        print(a,d,np.median(v),sum(v>36))
