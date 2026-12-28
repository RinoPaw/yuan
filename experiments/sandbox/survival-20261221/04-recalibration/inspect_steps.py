import csv,json,gzip,numpy as np
from summary import export
df={};summ=[];audit=[]
for r in csv.DictReader(open('cal.csv')):
    df[int(r['seed']),r['model'],r['mode'],r['kind']]=float(r['net'])
for line in gzip.open('cal.jsonl.gz','rt'):
    seed,m,a,k,T=json.loads(line)
    assert abs(sum(r[0] for r in T)-df[seed,m,a,k])<1e-7
    if m!='Y' or not ((a=='plain' and k in 'ABC') or (a=='scale' and k in ('sameC','sameB','sameA'))):continue
    scene=k[-1]
    if a=='plain':
        if scene=='A':plain={}
        plain[scene]=T
        continue
    prev=plain[scene]
    assert prev[0][:3]==T[0][:3]
    assert all(t[8]==u[8] for t,u in zip(T,prev))
    def E(L):return (np.array([r[0] for r in L])-5.25).cumsum()+24
    e,z=E(T),E(prev)
    def death(x):
        h=np.nonzero(x<=0)[0]
        return int(h[0])+1 if len(h)>0 else 0
    first=next((i+1 for i,v in enumerate(T) if v[4]<0),0)
    summ.append(dict(seed=seed,scene=scene,first_negative_after=first,coef=T[first-1][4] if first else '',diff=e[-1]-z[-1],plain_exit=death(z),scale_exit=death(e)))
    if scene=='C':
        for i,(t,p) in enumerate(zip(T,prev)):
            audit.append(dict(seed=seed,t=i+1,explore=t[8],original_action=p[1],scale_action=t[1],original_net=p[0],scale_net=t[0],original_budget=z[i],scale_budget=e[i],new_coefficient=t[4] if t[3] else '',source_slot=t[5] if t[3] else '',feature_mask=t[6]))
export('timing',summ);export('C-ledger',audit)
for scene in 'ABC':
    arr=[r for r in summ if r['scene']==scene]
    neg=[r['first_negative_after'] for r in arr if r['first_negative_after']]
    print(scene,len(neg),np.median(neg) if neg else None)
    if scene=='C':
        for i in [0,1]:
            group=[r for r in arr if (r['plain_exit']>0)==(i==0) and (r['scale_exit']>0)==(i==1)]
            print(len(group),min(group,key=lambda r:abs(r['diff']-13.61)))
