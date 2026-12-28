import numpy as np,gzip,json
from summary import *
ref={}
for i,m,k,L in map(json.loads,gzip.open('../07-general/additive/sample.jsonl.gz','rt')):
    if m in ['lean','hybrid'] and k=='patch':ref[i,m]=L
for j,(i,m,k,L) in enumerate(map(json.loads,gzip.open('../07-general/reduced.jsonl.gz','rt'))):
    if j>=3*96*5 and k=='patch':ref[i,'five']=L
count=0
for i,m,L in map(json.loads,gzip.open('replay.jsonl.gz','rt')):
    if m in ['lean','hybrid','five']:
        old=ref.pop((i,m))
        assert all(v[:4]==u[:4] for v,u in zip(L,old,strict=True)),(i,m)
        count+=len(L)
assert not ref
print('steps',count)
a=table('replay');S=Study(96);D={}
for m in ['hybrid','time','type','axis','edge','truth','lean','five','periodic']:
    D[m]=S.vector([r for r in a if r['model']==m],m,'n12 n24 n48 n60 last net life mse cpu resets'.split())
for x,y in [('hybrid','five'),('time','hybrid'),('type','time'),('axis','type'),('edge','axis'),('edge','hybrid'),('truth','edge'),('truth','hybrid'),('time','five'),('hybrid','periodic')]:
    for k in ['n12','n24','n48','net','life','mse','cpu']:
        S.compare(x+'-'+y,D[x][k],D[y][k],k)
S.save()
