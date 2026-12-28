from summary import *
o=table('newpaired')
z=[]
for seed in range(61242001,61242049):
    r=[x for x in o if int(x['seed'])==seed and x['kind']!='noise']
    assert len(r)==5
    z.append(np.mean([float(x['blendm24'])-float(x['hybridm24']) for x in r]))
v=np.array(z)
print('without noise',v.mean(),np.quantile(v[Study(48).idx].mean(axis=1),[.025,.975]))
import json,gzip
for name in ['scored','new','action']:
    n=0
    for t in map(json.loads,gzip.open(name+'.jsonl.gz','rt')):
        n+=1;assert len(t[-1])==120
    print(name,n)
    assert n==(432 if name=='action' else 288)
