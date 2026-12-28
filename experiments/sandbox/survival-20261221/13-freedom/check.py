from core import *
import gzip,json
rng=np.random.default_rng(1337);maxerr=0;checked=0
for length in [7,30,120]:
    X=rng.uniform(-1.1,1.1,(length,6));y=rng.normal(size=length)
    ops=base+terms(3)+[tuple(sorted(rng.integers(0,6,size=k).tolist())) for k in range(4,39)]
    scores=score(columns(X,ops),y,ops)
    bias=nig_log_evidence(design((BIAS,),X),y)[0]
    for a,v in zip(ops,scores):
        g=(BIAS,product(a))
        ans=nig_log_evidence(design(g,X),y)[0]-penalty(g,6)-bias
        maxerr=max(maxerr,abs(ans-v));checked+=1
assert maxerr<1e-8
print('score checks',checked,maxerr)
b={int(r['seed'])*10+int(r['k']):r for r in csv.DictReader(open('B.csv')) if r['method']=='mag' and r['cap']=='0' and r['kind']=='distinct' and r['budget']=='36'}
a=[v for v in csv.DictReader(open('C.csv')) if v['mode']=='replay' and v['method']=='orig']
assert len(a)==len(b)==256
for v in a:
    f=b[int(v['seed'])*10+int(v['order'])]
    assert v['hit']==f['hit'] and v['offered']==f['offered'] and abs(float(v['mse'])-float(f['loss']))<1e-10
print('replay',len(a))
