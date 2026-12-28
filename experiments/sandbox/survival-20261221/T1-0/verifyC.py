from contrast import *
from math import lgamma
def ci(x):
    rng=np.random.default_rng(15488)
    t=np.array([x[rng.integers(0,len(x),(500,len(x)))].mean(1) for _ in range(40)])
    return np.array([x.mean(),*np.quantile(t,[.05/16,1-.05/16])]).round(6)
def verify_likelihood(b,l):
    # independent evidence from an unordered count table
    m=b[:,:,1]==3
    counts=np.array([np.bincount(r[a],minlength=16) for r,a in zip(b[:,:,0],m)])
    merged=np.stack([counts[:,[k,k^5,k^10,k^15]].sum(1) for k in range(4)],1)
    lg=np.vectorize(lgamma)
    check=(lg(merged+4)-lgamma(4)).sum(1)-lg(counts+1).sum(1)-m.sum(1)*np.log(4)
    assert np.max(np.abs(check-l))<1e-8
def diagnostics():
    for env in [.3,.1,0.,'direct']:
        f=np.load('C'+str(env)+'.npz')
        b=f['mix']
        verify_likelihood(b,f['logodds'])
        p=1/(1+np.exp(-np.clip(f['logodds'],-700,700)))
        v=stats(b)[:,0]
        assert np.allclose(stats(f['blind'])[:,0],(S[b[:,:,0]]+T[b[:,:,0]]).mean(1))
        print('ENV',env,'P',np.round(p.mean(),5),'frac P>.5',np.mean(p>.5))
        for k in ('joint','blind'):
            print('mix minus',k,ci(v-stats(f[k])[:,0]))
        for k in ('joint','sym','mix','blind','fixed22','all'):
            a=f[k]
            assert np.array_equal(a[:,:,0],b[:,:,0])
            t=a[:,:,1]
            amount=(t%2+t//2)
            raw=((a[:,:,2:]==W[a[:,:,0]][:,:,[1,3]]).sum(-1)*2-2-.12*amount)
            assert np.allclose(raw.mean(1),stats(a)[:,0])
            print(k,round(raw.mean(),5),'single rate/cost',round((amount==1).mean(),4),round(.12*(amount==1).mean(),4),'double rate',round((t==3).mean(),4))
if __name__=='__main__':diagnostics()
