"""Group repeated measurements at world level before computing uncertainty."""
import csv,statistics as st
from pathlib import Path
from collections import defaultdict
base=Path(__file__).resolve().parent
def load(s):
    with (base/('autonomy_'+s+'.csv')).open() as f:
        return [{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)]
def save(s,rows):
    with (base/('autonomy_'+s+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
worlds=[];raw=defaultdict(list);table=[];sizes=[]
def record(s,a,z,k,u,rows,cols):
    assert rows
    v={c:st.mean(r[c] for r in rows) for c in cols}
    for c,val in v.items():
        raw[s,a,k,u,c].append(val)
        worlds.append(dict(test=s,bath=a,seed=z,arm=k,lag=u,metric=c,mean=val))
def summarize(s,a,k,u,c,x):
    assert len(x)==24
    d=2.06865761042*st.stdev(x)/len(x)**.5;v=st.mean(x)
    table.append(dict(test=s,bath=a,arm=k,lag=u,metric=c,mean=v,lo=v-d,hi=v+d,positive=sum(t>0 for t in x)))
def diff(x,y):return [i-j for i,j in zip(x,y,strict=True)]
times=(0,512,2048,8192,32768,262144,1048576)
for a in [1,3]:
    for z in range(12623001,12623025):
        rows=[]
        with (base/f'autonomy_C_{z}_{a}.csv').open() as f:
            for r in csv.DictReader(f):
                rows.append({k:float(x) if k in ['den','Y','K'] else int(x) for k,x in r.items()})
        assert len(rows)==16*5*7==len({(r['t'],r['u'],r['kind']) for r in rows})
        for r in rows:
            assert r['seed']==z and r['arm']==a and r['E']==r['E0']+r['external']+r['bath']+r['heat']
            assert 0<=r['survivors']<=r['M0'] and r['den']>0
            r['turnover']=int(not r['survivors']);r['net']=r['fwd']-r['rev'];r['dose']=int(r['changed']>0)
            if not r['u']:
                if r['kind']==0:assert r['Y']==1
                if r['kind'] in [1,2,3]:assert r['A']==0 and r['Y']==0
        for u in times:
            for k in range(5):
                q=[r for r in rows if r['kind']==k and r['u']==u];assert len(q)==16
                record('C',a,z,k,u,q,'M0 A0 accepted changed dose Y K survivors turnover M A AA Ktotal net'.split())
for (s,a,k,u,c),x in raw.items():
    summarize(s,a,str(k),u,c,x)
    if k in [2,3,4]:
        j=k-1 if k!=4 else 0
        delta=diff(raw[s,a,j,u,c],x)
        summarize(s,a,f'{j}-{k}',u,c,delta)
        if a==1:summarize(s,13,f'{j}-{k}',u,c,diff(delta,diff(raw[s,3,j,u,c],raw[s,3,k,u,c])))
save('worlds_c',worlds);save('summary_c',table)
for a in (1,3):
    for u in times:
        print(a,u,'Y,K',*[round(st.mean(raw['C',a,k,u,c]),5) for c in ['Y','K'] for k in [0,1,2,3,4]],'turnover',*[round(st.mean(raw['C',a,k,u,'turnover']),4) for k in range(5)])
    print('changed sites, nonzero fraction',[(round(st.mean(raw['C',a,k,0,'changed']),3),round(st.mean(raw['C',a,k,0,'dose']),4)) for k in [2,3,4]])
for r in table:
    if (r['metric'],r['arm']) not in [('Y','1-2'),('Y','2-3'),('K','0-4')]:continue
    if r['lag']==2048 or (r['bath']==1 and r['lag'] in [512,8192,32768,1048576]):
        print(r['bath'],r['lag'],r['metric'],r['arm'],*(round(r[k],6) for k in ('mean','lo','hi')))

