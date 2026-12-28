from equal16 import *
def readf(path):
    with gzip.open(path+'.csv.gz','rt') as f:
        r=csv.reader(f);next(r);return np.array(list(r),float)
D=readf('D').reshape(256,2,2,2,2,15,12)[:,:,:,:,1]
Z=readf('E').reshape(2,256,2,2,2,15,15)
assert np.array_equal(D[...,[6,8,9]],Z[0,...,5:8])
I=np.random.default_rng(544).integers(256,size=(20000,256))
def ci(z):
    return np.round([z.mean(),*np.quantile(z[I].mean(1),[.0125,.9875])],6)
with open('Emeans.csv','x') as f:
    w=csv.writer(f);w.writerow(['new','rep','h','noise','K',*names])
    for new,r,h,j in np.ndindex(2,2,2,2):
        A=Z[new,:,r,h,j]
        chosen=A[:,:,11:]
        K=A[:,0,10]
        assert np.all(K[:,None]==chosen.sum(1))
        ok=A[:,:,5]==A[:,:,6]
        Y=np.column_stack([(ok[:,:,None]*chosen).sum(1),ok.mean(1)*K])
        w.writerow([new,r,h,A[0,0,3],K.sum(),*Y.sum(0)])
        if new and not r and h and not j:
            for i in range(1,5):print(names[i],ci((Y[:,0]-Y[:,i])/15))
print('D replay ok')
