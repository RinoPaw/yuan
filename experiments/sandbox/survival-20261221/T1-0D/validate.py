from shift import *
from math import lgamma
def audit1():
    data=np.load('D1.npz')
    for d in (.3,.1,0.):
        for label in ['old','new']:
            assert np.allclose(data[label+str(d)][:,5],data[label+str(d)][:,6])
    assert np.allclose(data['old0.3'][:,0],np.load('../T1-0/audit.npz')['0.3'][:,0])
    for bits in (5,7,13):
        for a in range(16):
            same=(np.arange(16)&bits)==(a&bits)
            assert np.isclose(law(.1)[same].sum(),law(.3)[same].sum())
    print('D1 marginal and C audit agree')
def audit2():
    f=np.load('D2.npz')
    for d in (.3,.1,0.):
        x=f[str(d)+'X']
        for mode in ('dp','ts','now','warm','all'):
            b=f[str(d)+mode];active=b[:,:,0]
            k=np.cumsum((Z[x]*S[x]*V[x]*T[x])*active,1)
            sign=np.where(np.roll(k,1,1)<0,-1,1);sign[:,0]=1
            assert np.array_equal(b[:,:,1],np.where(active,sign*Z[x]*S[x]*V[x],1))
            assert np.array_equal(b[:,:,2],S[x]+b[:,:,1]*T[x])
        b=f[str(d)+'dp']
        assert np.all(np.diff(b[:,:,0])<=0)
        val=exact(bellman(512)[0],d)[0]/512
        y=net(b).mean(1)
        print(d,'MC vs exact',y.mean(),val,'SE',y.std(ddof=1)/np.sqrt(len(y)))
    print('D2 guesses and rewards agree')
def logev(k,n):
    return lgamma(1+k)+lgamma(1+n-k)-lgamma(2+n)
def audit3():
    count=0
    for code in ('31','33','13','11'):
        f=np.load('D3'+code+'.npz')
        ctrl=np.load('D3'+code[0]*2+'.npz')
        x=f['seedX'];c=f['cut'];before=np.arange(512)<c[:,None]
        for k in f.files:
            if k!='cut':assert np.array_equal(f[k][before],ctrl[k][before]),k
        for k in ['mix','base','window','dp','oracle']:
            b=f[k]
            assert np.array_equal(b[:,:,2],S[x]+b[:,:,1]*T[x])
        y=f['mix'];post=f['prob']
        for i in (0,24,68,338,511):
            e=x[i]
            n=np.r_[0,y[i,:,0].cumsum()]
            h=np.r_[0,(y[i,:,0]*(Z[e]*S[e]*V[e]==T[e])).cumsum()]
            for j in (1,12,c[i],c[i]+47,511):
                logL=[logev(h[s],n[s])+logev(h[j]-h[s],n[j]-n[s]) for s in range(1,j+1)]
                weights=np.exp(np.array(logL)-logev(h[j],n[j])).sum()
                assert abs(post[i,j]-weights/(1022-j+weights))<1e-10
                count+=1
    print('D3 pre-change matched and verified',count,'posterior checks')
audit1();audit2();audit3()
