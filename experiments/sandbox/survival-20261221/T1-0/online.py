from core import *
import time
def live(seed,n,t,d,mode,reset=False,c=.12):
    # A schedule is drawn before each segment. Only paired records update the joint.
    env=np.random.default_rng(seed)
    r=np.random.default_rng([seed,7])
    tape=draw(env,n,t,d,reset)
    H=np.ones((n,16))
    arms=np.ones((n,4,2))
    ix=np.arange(n)
    out=np.empty((n,t,4),dtype=np.int8)
    for j in range(t):
        if mode=='sample':
            a=choose(r.standard_gamma(H),c)
        elif mode=='greedy':
            a=choose(H,c)
        elif mode=='fixed22':
            a=np.where(r.random(n)<.22,r.integers(4,size=n),choose(H,c))
        elif mode=='random':
            a=r.integers(4,size=n)
        elif mode=='bandit':
            a=(4*r.beta(arms[:,:,0],arms[:,:,1])-2-c*P.sum(1)).argmax(1)
        elif mode=='pair':
            a=np.where(j<64,3,choose(H,c))
        else:raise ValueError(mode)
        # Compress guesses for every visible cell before reading a simulator row
        g=rules(H)
        event=tape[:,j]
        guesses=g[ix,a,:,event]
        rewards=guesses*W[event][:,[1,3]]
        ok=(rewards.sum(1)+2)/2
        arms[ix,a,0]+=ok
        arms[ix,a,1]+=2-ok
        mask=a==3
        H[ix[mask],event[mask]]+=1
        out[:,j,0]=event
        out[:,j,1]=a
        out[:,j,2:]=guesses
    return out,H
def stats(A,c=.12):
    event,a,g,h=A.transpose(2,0,1)
    raw=g*S[event]+h*T[event]-c*P[a].sum(-1)
    return np.array([raw.mean(1),raw[:,:48].mean(1),raw[:,-48:].mean(1),(a==3).sum(1),P[a].sum((1,2))]).T
if __name__=='__main__':
    start=time.process_time()
    for d in (.3,.1):
        for mode in ['sample','greedy','bandit','fixed22','pair']:
            v,h=live(79129,96,512,d,mode)
            print(d,mode,stats(v).mean(0).round(4),round(stats(v)[:,0].std(),4))
    print('CPU',time.process_time()-start)
