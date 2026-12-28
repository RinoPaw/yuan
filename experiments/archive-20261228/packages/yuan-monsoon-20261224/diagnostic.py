from pathlib import Path
import csv
import numpy as np
root=Path(__file__).resolve().parent
rows=list(csv.DictReader((root/'recall.csv').open()))
print(len(rows),'events',sum(int(r['nextN'])>0 for r in rows),'extend into next season')
allrows=[]
for key,group in [('all',rows),('firstHalf',[r for r in rows if int(r['position'])<=12]),('secondHalf',[r for r in rows if int(r['position'])>12])]:
    print(key,'events',len(group))
    n=256
    idx=np.random.default_rng(20261224).integers(n,size=(20000,n),dtype=np.int32)
    for part in ['same','next','both']:
        fields=[part] if part!='both' else ['same','next']
        def aggr(col):
            a=np.zeros(n)
            for r in group:
                a[int(r['map'])-261224]+=sum(float(r[f+col]) for f in fields)
            return a
        net=aggr('Net')
        steps=aggr('N')
        diff=aggr('ChoicesChanged')
        lo,hi=np.quantile(net[idx].mean(axis=1),[.025,.975])
        allrows.append([key,part,len(group),int(steps.sum()),int(diff.sum()),net.mean(),lo,hi,net.sum()/max(1,steps.sum())])
        print(part,*(round(float(v),4) for v in allrows[-1][3:]))
with (root/'diagnostic.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('which_recalls,horizon,events,steps,different_actions,mean_delta_per_map,low95,high95,mean_delta_per_step'.split(','))
    w.writerows(allrows)
