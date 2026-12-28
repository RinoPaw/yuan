import csv,json,gzip,numpy as np,collections
from summary import export
d='../07-general/'
rows={(r['mode'],r['scene'],int(r['seed'])):r for r in csv.DictReader(open(d+'additive/sample.csv'))}
T={}
for i,m,k,L in map(json.loads,gzip.open(d+'additive/sample.jsonl.gz','rt')):
    if m in ['lean','hybrid','plane'] and k in ['A','patch']:T[m,k,i]=L
for j,v in enumerate(map(json.loads,gzip.open(d+'reduced.jsonl.gz','rt'))):
    i,m,k,L=v
    if j>=3*96*5 and k in ['patch','A']:T['five',k,i]=L
keys=range(91483001,91483097)
check=[r for r in csv.DictReader(open(d+'reduced.csv')) if r['world']=='additive' and r['mode']=='five' and r['scene']=='patch']
assert len(check)==96
for r in check:assert abs(sum(v[0] for v in T['five','patch',int(r['seed'])])-float(r['net']))<1e-8
out=[]
for n in [0,12,24,36,48,60,90,119]:
 for m in ['lean','hybrid','plane']:
    for k in ['A','patch']:
        split=right=both=two=0
        for i in keys:
            axis,cut,j,h,*_=T[m,k,i][n][7];r=rows[m,k,i]
            split+=axis>=0
            right+=axis==int(r['axis'])
            both+=axis==int(r['axis']) and abs(cut-float(r['threshold']))<.1
            two+=int(j==h==0)
        out.append(dict(mode=m,scene=k,seen=n,split=split,axis=right if k=='patch' else '',close=both if k=='patch' else ''))
        if m=='hybrid' and k=='patch' or n==119:print(out[-1])
export('positions',out)
b=np.random.default_rng(3721).integers(0,96,(20000,96))
e=[]
for p,q in [(0,12),(0,24),(0,48),(0,60),(60,120),(0,120)]:
    def score(m,i):return sum(a[0] for a in T[m,'patch',i][p:q])
    v=np.array([score('hybrid',i)-score('five',i) for i in keys])
    lo,hi=np.quantile(v[b].mean(1),[.025,.975])
    e.append(dict(first=p+1,last=q,mean=v.mean(),lo=lo,hi=hi,wins=(v>0).sum()))
    print('net',p+1,q,v.mean(),lo,hi)
export('adaptation',e)
