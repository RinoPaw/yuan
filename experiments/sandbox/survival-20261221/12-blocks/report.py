import numpy as np
import json,gzip
from collections import Counter
from labdata import stream
from planner import ARMS

def read(path,start,count,arms):
    with gzip.open(path,'rt') as f:rows=[json.loads(l) for l in f]
    assert [r[0] for r in rows]==list(range(start,start+count))
    for seed,lib,*_,tasks in rows:
        assert len(tasks)==36
        for (kind,cycle,cap,terms,logs),(data,meta) in zip(tasks,stream(seed)):
            assert (kind,cycle,cap,list(map(tuple,terms)))==(*meta[:2],data[2],meta[2])
            assert set(logs)==set(arms)
            for key,(m,e,h,c,a,ms) in logs.items():
                assert 60<=sum(c)<=cap and len(a)==9 and set(a)<=set('01234F9')
                assert np.isfinite([m,e,ms]).all() and h in [0,1]
    return rows

def stats(log):
    m,e,h,c,a,ms=log
    return [m,e,h,sum(c),ms,sum(x not in '09' for x in a),a.count('F'),a.count('9'),*c]
def vec(rows,k,f=lambda t:True):
    return np.array([np.mean([stats(t[-1][k]) for t in r[-1] if f(t)],axis=0) for r in rows])
def compare(rows,k,b):
    diff=vec(rows,k)-vec(rows,b)
    ix=np.random.default_rng(128).integers(len(rows),size=(20000,len(rows)))
    print(k,'minus',b)
    for i,lab in [(0,'MSE'),(2,'hit'),(3,'work'),(4,'ms')]:
        x=diff[:,i]
        print(lab,'%+.7g [%+.7g,%+.7g]'%(x.mean(),*np.percentile(x[ix].mean(axis=1),[2.5,97.5])))
def report(rows,arms,focus):
    print('libs',Counter(str(r[1]) for r in rows).most_common(10))
    print('arm mse early hit work ms bought full skipped fit base routing binds extra audit')
    for k in arms:print(k,' '.join('%.6g'%v for v in vec(rows,k).mean(axis=0)))
    for k in arms:
        if k!=focus:compare(rows,focus,k)
    for i,values in [(0,[0,1,2]),(1,[0,3]),(2,[900,1800,3600])]:
        for value in values:
            print(('difficulty','cycle','budget')[i],value,'mse hit work bought full')
            for k in arms:
                s=vec(rows,k,lambda t:t[i]==value).mean(axis=0)
                print(k,' '.join('%.6g'%v for v in s[[0,2,3,5,6]]))
    for k in arms:print(k,Counter(a for r in rows for t in r[-1] for a in t[-1][k][4]))
if __name__=='__main__':report(read('main.jsonl.gz',351000,48,ARMS),ARMS,'tier')
