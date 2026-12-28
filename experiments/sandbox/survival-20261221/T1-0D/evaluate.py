from planner import *
import resource
from functools import lru_cache
def check():
    @lru_cache(None)
    def br(h,k,n):
        if not h:return 0
        p=(k+1)/(n+2)
        return max(br(h-1,k,n),abs(2*p-1)-.24+p*br(h-1,k+1,n+1)+(1-p)*br(h-1,k,n+1))
    for h in range(1,12):
        for prev in (0,4):
            assert np.allclose([br(h,k,prev) for k in range(prev+1)],bellman(h,prev=prev)[1])
    print('blind continuation checked')
if __name__=='__main__':
    check()
    r={}
    for a in (1.,.5,4.):
        for t in (1,2,3,4,12,48,128,512):
            policy,v=bellman(t,prior=a)
            results=[]
            for d in (.3,.1,0.):
                est=exact(policy,d)
                results.append(np.r_[est[0]/t,est[1:]])
            print('exact',a,t,round(v[0]/t,5),np.round(results,5).flatten(),flush=True)
    policy,v=bellman(512)
    for d in (.3,.1,0.):
        X=tape([d],1024,512,806002)
        for key in ('dp','ts','now','warm','all'):
            y=run(X,key,policy,806002)
            r[str(d)+key]=y
            print('on',d,key,np.round([net(y).mean(),y[:,:,0].sum(1).mean(),net(y)[:,:48].mean(),net(y)[:,-48:].mean()],6))
        r[str(d)+'X']=X
        for key in ('now','ts','warm','all'):
            print('dp minus',d,key,report(net(r[str(d)+'dp'])-net(r[str(d)+key]),12))
    with open('D2.npz','xb') as f:np.savez_compressed(f,**r)
    print('END',time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
