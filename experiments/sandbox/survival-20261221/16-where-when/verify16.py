from clock16 import *
def readf(n):
    with gzip.open(n+'.csv.gz','rt') as f:
        rows=csv.reader(f);next(rows);return np.asarray(list(rows),float)
a=readf('A').reshape(2,128,3,2,2,24,19)
assert np.all(a[...,6:9]<a[...,4:5])
old=readf('../15-timing/D').reshape(128,3,2,2,24,16)
assert np.array_equal(a[0,...,:7],old[...,:7])
assert np.array_equal(a[0,...,10:14],old[...,7:11])
for rec in a[:,::16].reshape(-1,24,19):
    s,u,c,jit=map(int,rec[0,:4])
    T=rec[:,5].astype(int)
    X=np.stack([ecoD.plot(s,j,(c>>j)&1,u,set([0,*T]))[0][1:,:2] for j in (0,1)],1)
    for i in range(13,24):
        day=np.arange(T[0],T[i]+1)
        V=np.stack([np.interp(day,T[:i+1],x) for x in X[:i+1,:,0].T],1)
        best=min(range(1,len(V)),key=lambda k:np.mean((V[k:]-V[:-k])**2))
        assert best==rec[i,9]
print('A replay 36864 rows, direct interpolation checks',a[:,::16].reshape(-1,24,19).shape[0]*11)
B=readf('B')
for n in ['A','B','C','D','E','sensors']:
    print(n,readf(n).shape)
D=readf('D')
for s,group in [(0,D[D[:,4]==0]),(1,D[D[:,4]==1])]:
    assert np.all(group[:,7].reshape(-1,15).sum(1)==15-5*s)
print('archive counts OK')
