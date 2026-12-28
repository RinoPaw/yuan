import numpy as np,csv,gzip
I=np.random.default_rng(5501).integers(256,size=(20000,256))
def ci(z,p=.00625):
    return np.round([z.mean(),*np.quantile(z[I].mean(1),[p,1-p])],6)
if __name__=='__main__':
    with gzip.open('B.csv.gz','rt') as f:
        r=csv.reader(f);next(r);A=np.array(list(r),float).reshape(256,432,-1)
    s,t,d,e,q,y,m,coin,act,late,base,go,slow,g,g2,consume,rand=A.transpose(2,0,1)
    assert (act.sum(1)==rand.sum(1)).all()
    assert np.allclose(g,np.where(act,go,base))
    print('main',g.mean(),act.mean(),consume.mean())
    for name,v in [('home',base),('always',go),('period',np.where(t%2==0,go,base)),('eq',base+act.mean(1,keepdims=True)*(go-base)),('draw',np.where(rand,go,base)),('empty',np.where(q==0,go,base)),('lateSame',np.where(act,slow,base)),('lateFit',g2)]:
        print(name,round(v.mean(),6),ci((g-v).mean(1)))
    for name,k in [('first',t<36),('last',t>=216),('q0',q==0),('q2',q==2),('q5',q==5),('e3',e==3),('e7',e==7),('e11',e==11)]:
        print(name,*[round(v[k].mean(),6) for v in [act,g,g-base,g-go]])
