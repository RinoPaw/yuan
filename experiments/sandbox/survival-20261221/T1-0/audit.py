from contrast import *
from math import log
# Compare with optimal guesses for exactly the same paid schedule.
def split(env,A):
    n,t,_=A.shape
    H=np.ones((n,16));L=np.zeros(n)
    truth=law(env) if env!='direct' else np.where(S==Z,.8,.2)*np.where(T==V,.8,.2)/4
    potential=payoff(rules(truth[None]))[0]@truth-.12*P.sum(1)
    best=potential.max()
    R=np.zeros((n,t,4))
    for j in range(t):
        e,a,g,h=A[:,j].T
        G=pool(H);p=1/(1+np.exp(-np.clip(L,-700,700)))
        gr=rules(H+p[:,None]*(G-H))
        # calculate instead in original order to preserve ties
        gr=rules(p[:,None]*G+(1-p[:,None])*H)
        assert (gr[np.arange(n),a,:,e]==A[:,j,2:]).all()
        net=payoff(gr)[np.arange(n),a]@truth-.12*P[a].sum(1)
        assert (net<=potential[a]+1e-10).all()
        R[:,j]=np.stack((net,best-potential[a],potential[a]-net,a==3),1)
        ii=np.where(a==3)[0]
        L[ii]+=np.log(G[ii,e[ii]]/H[ii,e[ii]])
        H[ii,e[ii]]+=1
    print(env, 'best/sched',potential.round(4),'expected | schedule loss | guess loss | both')
    for sl in [slice(None),slice(0,48),slice(-48,None)]:
        print(R[:,sl].mean((0,1)).round(6))
    return R.mean(1)
out={}
for d in [.3,.1,0.,'direct']:
    out[str(d)]=split(d,np.load('C'+str(d)+'.npz')['mix'])
with open('audit.npz','xb') as f:np.savez_compressed(f,**out)
