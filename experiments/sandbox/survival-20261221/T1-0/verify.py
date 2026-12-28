from online import *
from collections import Counter
import itertools as it
def truth(d):
    # separate enumeration of S1, S2, latent direction, independent flips
    y=Counter()
    for (s,t,r,x,z) in it.product((-1,1),repeat=5):
        seq=(s*r*x,s,t*r*z,t)
        y[seq]+=(.5+x*d)*(.5+z*d)/8
    return np.array([y[tuple(w)] for w in W])
def compare(a,b):
    x=a-b
    rng=np.random.default_rng(799721)
    y=np.array([x[rng.integers(0,len(a),(500,len(a)))].mean(1) for _ in range(40)])
    print(np.round([x.mean(),*np.quantile(y,[.05/12,1-.05/12]),x.std(ddof=1)],6))
def baseline():
    for d,late,one in [(.3,0,0),(.3,1,0),(.3,0,1),(.1,0,0),(0.,0,0)]:
        p=truth(d)
        assert np.allclose(law(d),p)
        for c in (.12,.18,.24):
            a=choose(p[None],c,late,one)
            assert np.isclose(score(p[None],a,p,c,late,one),0 if one or late else max(0,4*d*d-2*c)).all()
            if not late and not one and d==.3:print('oracle',c,a)
    print('oracle OK')
    for late in [0,1]:
        for i,(a,b) in enumerate(P):
            for j in (0,1):
                visible=[k for k,ok in enumerate((a,j and not late,j and b,False)) if ok]
                for left in range(16):
                    for right in range(16):
                        if np.array_equal(W[left,visible],W[right,visible]):
                            assert np.array_equal(K[late][:,32*i+j*16+left],K[late][:,32*i+j*16+right])
    print('hidden-bit invariance OK')
    f=np.load('A.npz')
    for d in (.3,.1):
        for key in f.files:
            if not key.startswith(str(d)+'_512_joint_'): continue
            v=f[key]
            print(key[10:],d,v[1].mean().round(6),np.bincount(v[0].astype(int),minlength=4))
        raw=f[f'{d}_512_joint_same_0.12_0_0'][1]
        for arm in (['zero','broken'] if d==.3 else ['zero']):
            print('A',d,arm);compare(raw,f[f'{d}_512_{arm}_same_0.12_0_0'][1])
def online():
    for d in (.3,.1,0.):
        f=np.load('B'+str(d)+'.npz')
        raw=stats(f['sample'])[:,0]
        if d:
            for arm in (['greedy','fixed22'] if d==.3 else ['greedy']):
                print('B',d,arm);compare(raw,stats(f[arm])[:,0])
        b=f['sample']
        X=b[:,:,0];mask=b[:,:,1]==3
        H=np.stack([np.bincount(x[m],minlength=16) for x,m in zip(X,mask)])+1
        print('end',d,np.bincount(choose(H),minlength=4),'min pairs',mask.sum(1).min())
        assert np.allclose(stats(b)[:,0],((W[X][:,:,[1,3]]==b[:,:,2:]).sum(2)*2-2-.12*(b[:,:,1]//2+b[:,:,1]%2)).mean(1))
if __name__=='__main__':baseline();online()
