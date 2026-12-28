from core import *
R=list(csv.DictReader(open('B.csv')))
assert len(R)==64*8*6*4
I=boot(64)
SS=[];C=[]
from collections import defaultdict
G=defaultdict(dict)
keys='hit offered oracle loss steps cost unique length degree cpu'.split()
for r in R:
    o=G[r['kind'],r['method'],int(r['cap']),int(r['budget'])]
    o[int(r['seed']),int(r['k'])]=[float(r[m]) for m in keys]
for pat in ('distinct','repeat'):
 for lim in [36,500,6,18]:
    for ks in [(3,4),(5,6),(3,),(4,),(5,),(6,)]:
        D={}
        for h in ('random','evidence','mag'):
            for cap in [0,1]:
                a=G[pat,h,cap,lim]
                v=np.array([[a[s,k] for k in ks] for s in range(362000,362064)]).mean(axis=1)
                D[h,cap]=v
                SS.append(dict(kind=pat,budget=lim,orders=''.join(map(str,ks)),method=h,cap=cap,**dict(zip(keys,v.mean(0)))))
            if len(ks)==2:
                for base in ('cap','random','evidence') if h=='mag' else ('cap',):
                    if base!='cap' and (base,0) not in D:continue
                    for i,key in enumerate(keys[:4]):
                        d,lo,hi=ci(D[h,0][:,i]-(D[h,1] if base=='cap' else D[base,0])[:,i],I)
                        C.append(dict(kind=pat,budget=lim,orders=''.join(map(str,ks)),method=h,ref=base,metric=key,delta=d,lo=lo,hi=hi))
write('Bmeans',SS);write('Beffects',C)
