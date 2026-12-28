from testC2 import *
A=np.full((128,2,2,len(names),24,5),np.nan)
I=np.random.default_rng(3124).integers(128,size=(20000,128))
with gzip.open('C2.csv.gz','rt') as f:
    for r in csv.DictReader(f):
        s,u,c,d,k,n,a=[int(r[z]) for z in 's period c d lag reads a'.split()]
        g,ye,yw,pe,pw=[float(r[z]) for z in 'gain ye yw pe pw'.split()]
        assert g==[ye,yw][a] and [pe,pw][a]==max(pe,pw)
        A[s-367000,int(u!=48),c-1,names.index(r['m']),d//4-1]=[g,n/2,k,max(ye,yw),u]
assert np.isfinite(A).all()
def effect(z):
    return np.round([z.mean(),*np.quantile(z[I].mean(1),[.0125,.9875])],6)
for b in range(2):
    V=A[:,b,:,:,13:,:]
    print('variable',b,'shape',V.shape)
    Z=V.mean((1,3))
    print('lag counts',np.unique(V[:,0,0,:,2],return_counts=True),'oracle',Z[:,0,3].mean())
    for j,m in enumerate(names):
        print(m,*Z[:,j,:2].mean(0).round(5),'auto-minus',effect(Z[:,0,0]-Z[:,j,0]))
    print('temp-matched',effect(Z[:,6,0]-Z[:,7,0]))
    for u in np.unique(V[...,4]):
        w=Z[V[:,0,0,0,4]==u,:,0]
        print(int(u),len(w),w.mean(0).round(3))
