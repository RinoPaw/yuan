import numpy as np,gzip,csv
from collections import Counter
from ecology import plot
from testC2 import e
for s in (0,366000,367000):
    for j in (0,1):
        a,b=plot(s,j,0)
        assert np.array_equal(a,e.plot(s,j,0,48)[0])
        if not s and j==0:assert np.allclose(b[0],[10.5,24.71,3.5,0,0,0,79,.65,0])
with gzip.open('C2.csv.gz','rt') as f:
    n=0;avail=set();temp=[]
    for r in csv.DictReader(f):
        d=int(r['d']);t=d//4;n+=1
        if t==1:
            avail={(0,0),(0,1)}
            temp=[]
        temp.append(np.array([float(r['te']),float(r['tw'])]))
        if r['m']=='auto':
            if t==1:assert int(r['reads'])==0
            else:
                v=np.array(temp)
                k=min(range(1,t),key=lambda j:np.mean((v[:-j]-v[j:])**2))
                assert int(r['lag'])==k and sum((t-k,i) in avail for i in (0,1))==int(r['reads'])
        avail.add((t,int(r['a'])))
    assert n==128*2*2*8*24
print('C2',n)
A=Counter()
with gzip.open('D.csv.gz','rt') as f:
    n=0
    for r in csv.DictReader(f):
        n+=1
        for a,g in [('a','gain'),('auto','autoGain'),('offset','offGain')]:
            assert r[g]==r[['ye','yw'][int(r[a])]]
        if int(r['d'])>=56:A[int(r['u'])]+=float(r['autoGain'])-float(r['gain'])
assert n==128*9*2*24
print('D',n,[round(A[j]/2816,6) for j in sorted(A)])
