from statsB import *
def summary(A):
    s,t,d,e,q,y,m,coin,old,base,go,slow,oldgain,act,raw,g,rawgain,rand=A.transpose(2,0,1)
    assert (act.sum(1)==rand.sum(1)).all()
    assert np.allclose(g,np.where(act,go,base))
    print('main',g.mean(),act.mean())
    for name,v in [('home',base),('always',go),('period',np.where(t%2==0,go,base)),('eq',base+act.mean(1,keepdims=True)*(go-base)),('draw',np.where(rand,go,base)),('empty',np.where(q==0,go,base)),('old',oldgain),('raw',rawgain),('lateSame',np.where(act,slow,base))]:
        print(name,round(v.mean(),6),ci((g-v).mean(1)))
    for name,k in [('first',t<36),('last',t>=216),('q0',q==0),('q2',q==2),('q5',q==5),('e3',e==3),('e7',e==7),('e11',e==11)]:
        print(name,*[round(v[k].mean(),6) for v in [act,g,g-base,g-go]])
    print('sparse',sum(act.sum(1)<5),np.quantile(act.sum(1),[0,.25,.5,.75,1]))
if __name__=='__main__':
    summary(np.loadtxt('B2.csv.gz',skiprows=1,delimiter=',').reshape(256,432,-1))
