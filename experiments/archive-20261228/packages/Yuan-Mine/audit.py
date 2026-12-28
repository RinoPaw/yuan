import csv, json
from pathlib import Path
import numpy as np
rows=[r for r in csv.DictReader(open('groupstruct.csv')) if r['method']=='yuan']
z=np.array([[float(r[k]) for k in ['grow','prune','recall','mean_active','mean_keep','peak_keep']] for r in rows])
def arr(path,n):
    return np.array([list(map(float,[r[k] for k in ['net','A1','B','A2','C']])) for r in csv.DictReader(open(path)) if r['method']==n])
ya=arr('groupstruct.csv','yuan');idx=np.random.default_rng(900956).integers(192,size=(20000,192))
for file,m in [('groupstruct.csv','nomem'),('network-batch7.csv','batch7'),('network-immediate7.csv','immediate7'),('network-frozen7.csv','frozen7'),('network-ablations.csv','no_prune')]:
    d=ya-arr(file,m)
    print(m,[(round(float(v.mean()),2),np.quantile(v[idx].mean(1),[.025,.975]).round(2).tolist()) for v in d.T])
print(z.mean(0),z.max(0),np.sum((z[:,:3]>0).all(axis=1)))
