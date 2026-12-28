import numpy as np,gzip,csv
with gzip.open('A.csv.gz','rt') as f:
    r=csv.reader(f);cols=next(r)
    A=np.array(list(r),float).reshape(2,128,3,2,2,24,-1)
I=np.random.default_rng(99).integers(128,size=(20000,128))
def ci(v):
    return np.round([v.mean(),*np.quantile(v[I].mean(1),[.00625,.99375])],6)
with open('Ameans.csv','x') as f:
    w=csv.writer(f);w.writerow(['batch','jitter','period',*cols[12:],'lagExact','indexExact','timeExact','oracle'])
    for b in range(2):
        for mix in [0,1]:
            z=A[b,:,:,:,mix,13:]
            g=np.where(z[...,12:]==0,z[...,10:11],z[...,11:12])
            a=g.mean((1,2,3))
            print(b,mix,'means',a.mean(0).round(5))
            for k,u in enumerate([47,48,49]):
                d=z[:,k]
                w.writerow([b,mix,u,*g[:,k].mean((0,1,2)),(d[...,9]==u).mean(),(d[...,6]==d[...,8]).mean(),(d[...,7]==d[...,8]).mean(),d[...,10:12].max(-1).mean()])
            if mix:
                for j,k in [(2,1),(2,0),(6,5),(6,0),(3,0),(4,0)]:
                    print(cols[12+j],cols[12+k],ci(a[:,j]-a[:,k]))
