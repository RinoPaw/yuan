from content import *
F=np.full((128,9,2,11,len(names)),np.nan)
R=np.full_like(F,np.nan)
O=np.zeros(F.shape[:-1])
flip=np.zeros_like(F)
I=np.random.default_rng(3901).integers(128,size=(20000,128))
def ci(v):
    return np.array([v.mean(),*np.quantile(v[I].mean(1),[.0125,.9875])]).round(6)
with gzip.open('C.csv.gz','rt') as f:
    r=csv.reader(f);next(r)
    for i,L in enumerate(r):
        s,u,c,m=L[:4]
        t,k,q=map(int,L[4:7])
        old,ye,yw=map(float,L[7:10])
        v=[ye,yw]
        a=int(L[10]);g=float(L[11])
        if t==4:h={0:(-1,0.)}
        assert g==v[a] and a==int(L[12+names.index(m)])
        if k>0:assert h[k]==(q,old)
        h[t//4]=(a,g)
        if t<56:continue
        j=(int(s)-371000,U.index(int(u)),int(c)-1,t//4-14)
        R[j+(names.index(m),)]=g
        if m=='ridge':
            votes=np.array(L[12:],int)
            assert q>=0 and votes[5]==1-q
            assert votes[1]==votes[2 if old==0 else 3]
            assert votes[0]==votes[3 if old==0 else 2]
            F[j]=np.array(v)[votes];flip[j]=votes!=a;O[j]=old
print('checked',i+1)
mask=np.array(U)%4!=0
with open('Cmeans.csv','x') as f:
    w=csv.writer(f);w.writerow(['history','period',*names])
    for mode,Z in [('fixed',F),('rolling',R)]:
        assert np.isfinite(Z).all()
        for j,u in enumerate(U):w.writerow([mode,u,*Z[:,j].mean((0,1,2))])
        for key,S in [('all',Z),('odd',Z[:,mask]),('align',Z[:,~mask])]:
            v=S.mean((1,2,3));print(mode,key,v.mean(0).round(5))
            for z in ([0,2,3,4,5,6,7] if key=='all' else [0,5,6]):
                print('direct minus',names[z],ci(v[:,1]-v[:,z]))
delta=F[...,1]-F[...,0]
assert np.allclose(delta,F[...,2]+F[...,3]-2*F[...,0])
for flag in [O==0,O>0]:
    d=delta[flag]
    print('n/changes/wins/losses/net contribution',len(d),int(flip[...,1][flag].sum()),(d>0).sum(),(d<0).sum(),d.sum()/delta.size)
print('bit disagrees',np.sum(flip[...,4]!=flip[...,1]),'of',delta.size)
