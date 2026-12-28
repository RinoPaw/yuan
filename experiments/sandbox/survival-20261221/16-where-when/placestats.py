from place16 import *
with gzip.open('B.csv.gz','rt') as f:
    r=csv.reader(f);next(r);A=np.array(list(r),float)
I=np.random.default_rng(314).integers(256,size=(20000,256))
for m in (0,1):
    for e in (0,.01,.03):
        a=A[(A[:,1]==m)&(A[:,2]==e)]
        z=(a[:,6:9]==a[:,4:5]).reshape(256,-1,3).mean(1)
        h=z[:,2]-z[:,0]
        print(m,e,len(a),z.mean(0),h.mean(),np.quantile(h[I].mean(1),[.0125,.9875]),np.median(a[:,5]))
