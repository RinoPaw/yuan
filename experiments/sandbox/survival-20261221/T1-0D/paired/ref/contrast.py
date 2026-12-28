from online import *
def pool(H):
    # uniform label changes within columns of the same type, prior sum fixed
    return H.reshape(-1,4,4)[:,np.arange(4)[:,None],np.arange(4)[None,:]^np.arange(4)[:,None]].mean(1)[:,np.arange(16)//4^np.arange(16)%4]
def make(env,n,t,seed):
    if env=='direct':
        r=np.random.default_rng(seed)
        s=r.integers(2,size=(n,t,2),dtype=np.int8)
        z=np.where(r.random(s.shape)<.8,s,1-s)
        return 8*z[:,:,0]+4*s[:,:,0]+2*z[:,:,1]+s[:,:,1]
    return draw(np.random.default_rng(seed),n,t,env)
def play(X,mode,seed):
    n,t=X.shape
    rg=[np.random.default_rng([seed,7,i]) for i in range(n)]
    rm=[np.random.default_rng([seed,8,i]) for i in range(n)]
    ix=np.arange(n)
    H=np.ones((n,16))
    L=np.zeros(n)
    out=np.empty((n,t,4),dtype=np.int8)
    for j in range(t):
        p=1/(1+np.exp(-np.clip(L,-700,700)))
        mix=p if mode=='mix' else float(mode=='sym')
        G=pool(H)
        m=np.asarray(mix).reshape(-1,1)
        B=m*G+(1-m)*H
        if mode=='all':a=np.full(n,3)
        elif mode=='blind':a=np.zeros(n,dtype=int)
        elif mode=='fixed22':raise NotImplementedError
        else:
            Wdraw=np.array([ri.standard_gamma(row) for ri,row in zip(rg,H)])
            a=choose(np.where(np.array([ri.random() for ri in rm])[:,None]<m,pool(Wdraw),Wdraw))
        guess=rules(B)
        e=X[:,j]
        out[:,j,0]=e
        out[:,j,1]=a
        out[:,j,2:]=guess[ix,a,:,e]
        i=ix[a==3];f=e[i]
        L[i]+=np.log(G[i,f]/H[i,f])
        H[i,f]+=1
    return out,L
if __name__=='__main__':
    st=time.process_time()
    seed=805003
    assert np.array_equal(pool(np.arange(16)[None,:]),np.full((1,16),7.5))
    for env in [.3,.1,0.,'direct']:
        data={}
        X=make(env,512,512,seed)
        for mode in ('joint','sym','mix','blind','all','fixed22'):
            b,l=play(X,mode,seed)
            data[mode]=b
            if mode=='mix':data['logodds']=l
            print(env,mode,stats(b).mean(0).round(5),round(time.process_time()-st,3),flush=True)
        with open('C'+str(env)+'.npz','xb') as fp:np.savez_compressed(fp,**data)
    print('END')
