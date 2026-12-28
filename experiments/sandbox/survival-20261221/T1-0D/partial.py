from shared import *
# Spread visible cell uniformly ONLY inside its own marginal.
def increment(a):
    bits=5+8*P[a,0]+2*P[a,1]
    z=np.arange(16)&bits
    return (z[:,None]==z[None,:])/(16/2**int(bits).bit_count())
inc=np.stack([increment(a) for a in range(4)])
def replay(X,A,d,old=None):
    n,t=X.shape; I=np.arange(n); p=physical(d)
    H=np.ones((n,16));L=np.zeros(n)
    M=np.ones((4,n,16))
    R=np.empty((n,t,7))
    for j in range(t):
        a=A[:,j]
        w=(1/(1+np.exp(-np.clip(L,-700,700))))[:,None]
        G=pool(H)
        B=w*G+(1-w)*H
        g=rules(B)
        e=X[:,j]
        if old is not None:assert np.array_equal(g[I,a,:,e],old[:,j,2:])
        # C same guess rule, swap schedule on identical history
        vals=value(g,p)
        R[:,j,:5]=np.stack([vals[I,a],vals[I,choose(B)],vals[:,0],vals[:,3],vals.mean(1)],1)
        # Unpooled comparison. Only use that schedule's projection.
        plain=rules(H)[I,a]
        part=np.where((M[a,I]@K[0]).reshape(n,4,2,16)[I,a]>=0,1.,-1.)
        for k,pred in enumerate((plain,part)):
            R[:,j,5+k]=(pred[:,0]*S+pred[:,1]*T)@p-.12*P[a].sum(1)
        for k in range(4):
            sel=I[(a&k)==k]
            M[k,sel]+=inc[k,e[sel]]
        sel=I[a==3];f=e[sel]
        L[sel]+=np.log(G[sel,f]/H[sel,f])
        H[sel,f]+=1
    return R.mean(1)
if __name__=='__main__':
    st=time.process_time();out={}
    for d in [.3,.1,0.,'direct']:
        Y=np.load('../T1-0/C'+str(d)+'.npz')['mix']
        old=replay(Y[:,:,0],Y[:,:,1],d,Y)
        X=tape([d],512,512,806001)
        rng=np.random.default_rng(1425)
        A=rng.choice(4,X.shape,p=[.25,.35,.35,.05])
        test=replay(X,A,d)
        for label,v in [('old',old),('new',test)]:
            out[label+str(d)]=v
            print(label,d,v.mean(0).round(6),'part-full',report(v[:,6]-v[:,5],8),flush=True)
    with open('D1.npz','xb') as f:np.savez_compressed(f,**out)
    print('done',time.process_time()-st)
