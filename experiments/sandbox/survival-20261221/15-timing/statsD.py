from jitter import *
I=np.random.default_rng(71).integers(128,size=(20000,128))
def ci(x):
    return np.round([x.mean(),*np.quantile(x[I].mean(1),[.0125,.9875])],6)
with gzip.open('D.csv.gz','rt') as f:
    r=csv.reader(f);next(r)
    a=np.array(list(r),float).reshape(128,3,2,2,24,16)
assert np.all(np.diff(a[...,5],axis=4)>0)
assert np.all(a[:,:,:,:,13,5]==56)
for j in range(3):
    v=a[:,j,:,:,13:]
    z=np.where(v[...,9:]==0,v[...,7:8],v[...,8:9])
    w=z.mean((1,3))
    for b in (0,1):
        p=w[:,b]
        print(47+j,b,'means',p.mean(0).round(5),'oracle',v[:,:,b,:,7:9].max(-1).mean().round(5))
        print('direct & bit - ridge',ci(p[:,1]-p[:,0]),ci(p[:,4]-p[:,0]),'mismatch',np.sum(v[:,:,b,:,10]!=v[:,:,b,:,13]))
    print('gain change',ci(w[:,1,1]-w[:,1,0]-w[:,0,1]+w[:,0,0]))
