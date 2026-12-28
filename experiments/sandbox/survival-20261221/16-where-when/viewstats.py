from place16 import *
with gzip.open('C.csv.gz','rt') as f:
    r=csv.reader(f);next(r);D=np.array(list(r),float).reshape(256,2,2,2,15,-1)
I=np.random.default_rng(940).integers(256,size=(20000,256))
for rep in [0,1]:
    for hid in [0,1]:
        for j in [0,1]:
            A=D[:,rep,hid,j]
            H=(A[...,6:9]==A[...,5:6])
            x=H.mean(1)
            z=x[:,2]-x[:,0]
            print(rep,hid,j,H.sum((0,1)),x.mean(0).round(5),np.round([z.mean(),*np.quantile(z[I].mean(1),[.0125,.9875])],6),int((H[...,0]&~H[...,2]).sum()),int((~H[...,0]&H[...,2]).sum()))
