"""Evidence lifetime. Python + NumPy. Only evaluation reads the hidden stream."""
from pathlib import Path
import sys, time, resource
import numpy as np
S=256
T=512
world=['keep','mild','swap','back','spike','rise']
W=S*len(world)
win=[8,16,32,64,128,256]
base=2-2*np.cos(.19)+.05

def generate():
    rng=np.random.default_rng(5122626122602)
    src=np.load('../evidence-range-20261226/original/world.npz')
    ac,go=src['ac'],src['go']
    def repeat(x): return np.tile(x,(1,6)+(1,)*(x.ndim-2))
    rot=rng.integers(0,8,S,dtype=np.int8)
    slow=rng.integers(0,2,S,dtype=np.int8)
    tau0=rng.integers(160,240,S)
    ix=np.zeros((T,S),np.int8)
    h=S//2
    ix[0,:h]=rng.integers(8,size=h)
    for t in range(1,T):
        ix[t,:h]=(ix[t-1,:h]+(rng.random(h)<.4)*rng.integers(1,8,h))%8
    shift=rng.integers(0,48,h)
    phase=shift+np.arange(T)[:,None]
    starts=rng.integers(0,2,(13,h))
    axis=(starts[phase//48,np.arange(h)]+(phase%48>=36))%2
    ix[:,h:]=np.where(phase%48<24,2*rng.integers(0,4,(T,h))+1,2*axis+4*rng.integers(0,2,(T,h)))
    order=repeat((ix+rot)%8)
    n=repeat(rng.choice(np.array([1,4],np.int8),size=(T,S)))
    clock=np.arange(T)[:,None]
    event=np.argmax((clock>=tau0)&(ix%2==1),0)
    assert (event>=tau0).all()
    tau=np.r_[np.tile(tau0,4),event,event]
    kind=np.repeat(np.arange(6),S)
    slow=np.tile(slow,6)
    rot=np.tile(rot,6)
    u=rng.random((T,S,2))
    eps=rng.normal(0,.04,size=(T,S,3,2)).astype(np.float32)
    assert np.abs(eps).max()<np.abs(ac[ac!=0]).min()
    swapped=((kind==2)|((kind==3)&(clock<tau+144)))&(clock>=tau)
    hs=np.where(kind==1,.005,.08*swapped)
    hf=np.where(kind==1,.025,.08*(~swapped))
    hs[(kind>=4)&(clock==tau)]=1.
    hs[(kind==5)&(clock>tau)]=.08
    prob=np.where(slow[None,:,None]==np.arange(2),hs[:,:,None],hf[:,:,None])
    state=(1-2*(np.cumsum(repeat(u)<prob,axis=0)%2)).astype(np.int8)
    return dict(ac=ac,go=go,order=order,n=n,kind=kind,slow=slow,tau=tau,rot=rot,
                prob=prob,state=state,eps=eps,u=u)

def actual(z):
    ix=(z['order']-z['rot'])%8
    a=z['ac'][ix]; g=z['go'][ix]
    used=a!=0
    last=np.ones((W,2),np.int8)
    observed=np.zeros_like(z['state'])
    for t in range(T):
        cmd=a[t]*last
        reading=cmd*z['state'][t]+np.tile(z['eps'][t,:,0,:],(6,1))
        observed[t]=np.sign(cmd*reading).astype(np.int8)
        assert (observed[t][used[t]]==z['state'][t][used[t]]).all()
        last[used[t]]=observed[t][used[t]]
    return a,g,observed

def pack(observed):
    # The kth column denotes one actuator in one stream. Invisible observations are
    # omitted. All decoders agree on the same factual signed work observation.
    raw=observed.reshape(T,-1)
    valid=raw!=0
    after=valid.cumsum(0)
    before=after-valid
    L=int(after.max())
    col=np.arange(raw.shape[1])
    t,j=np.where(valid)
    acts=np.ones((L+1,len(col)),np.int8)
    acts[after[t,j],j]=raw[t,j]
    y=np.zeros_like(acts,dtype=np.int16)
    y[1:]=acts[1:]!=acts[:-1]
    y[np.arange(L+1)[:,None]>after[-1]]=0
    last=acts[before,col]
    err=valid&(last!=raw)
    return before,y,last.reshape(T,W,2),err.reshape(T,W,2)

def learner(y):
    # Time index in the returned tables is the number of axis observations used.
    L,D=y.shape
    C=y.cumsum(axis=0,dtype=np.int32)
    tab={}
    sample=np.arange(L)[:,None]
    tab['freq']=C/np.maximum(1,sample)
    tab['smooth']=(C+.5)/(sample+1)
    for k in win:
        tab['win%d'%k]=(C-C[np.maximum(0,np.arange(L)-k)])/np.maximum(1,np.minimum(sample,k))
        out=np.zeros((L,D))
        rho=2.**(-1/k)
        e=0.; total=0.
        for i in range(1,L):
            e=rho*e+y[i]; total=rho*total+1
            out[i]=e/total
        tab['exp%d'%k]=out
    return tab

def mixture(y,pre):
    # pre is used after predictions only to measure old evidence's direct share.
    L,D=y.shape
    C=y.cumsum(axis=0,dtype=np.int32)
    pred,raw,blind,old_share,meanlen=[np.zeros((L,D)) for _ in range(5)]
    pred[0]=.5
    P=np.zeros((L,D))
    stamp=time.process_time()
    for i in range(1,L):
        # Rows represent possible starting points in observation order.
        r=np.arange(i,0,-1)[:,None].astype(float)
        mass=P[:i]
        mass[:-1]*=(i-1)/i
        mass[-1]=1/i
        hits=C[i-1]-C[:i]
        p=(hits+.5)/r
        mass*=np.where(y[i],p,1-p)
        mass/=mass.sum(0)
        if i%64==0 or i==L-1:
            assert np.allclose(mass.sum(0),1.,atol=1e-12,rtol=0)
            stamp2=time.process_time()
            print('observation',i,'CPU since prior mark',round(stamp2-stamp,4),flush=True)
            stamp=stamp2
        hits+=y[i]
        empirical=hits/r
        raw[i]=(mass*empirical).sum(0)
        blind[i]=empirical.mean(0)
        pred[i]=(i*(mass*((hits+.5)/(r+1))).sum(0)+.5)/(i+1)
        old_share[i]=(mass*np.maximum(0,r-np.maximum(i-pre,0))/r).sum(0)
        meanlen[i]=(mass*r).sum(0)
    return {'mix':raw,'blind':blind,'full':pred},old_share,meanlen

def privileged(z,observed,err):
    # Diagnostics only. No privileged estimate enters the main table.
    rate=np.zeros((T,W,2)); reset=np.zeros_like(rate)
    e=np.zeros((W,2),int); count=e.copy()
    surv=np.ones((W,2))
    k=z['kind']
    for t in range(T):
        reset_now=(((k==2)|(k==3)|(k==5))&(t==z['tau']))|((k==3)&(t==z['tau']+144))
        e[reset_now]=0; count[reset_now]=0
        reset[t]=e/np.maximum(1,count)
        surv*=1-2*z['prob'][t]
        rate[t]=(1-surv)*.5
        valid=observed[t]!=0
        surv[valid]=1.
        e+=err[t];count+=valid
    return rate,reset

def run(path):
    z=generate()
    a,g,seen=actual(z)
    np.savez(path/'world.npz',**z,seen=seen)
    pre,y,last,err=pack(seen)
    col=np.arange(2*W)
    event_count=pre[np.repeat(z['tau'],2),col]
    tab=learner(y)
    mixed,old,span=mixture(y,event_count)
    def at(x):
        return x[pre,col].reshape(T,W,2)
    tab.update(mixed)
    mixq=at(tab['mix'])
    np.savez(path/'diagnosis.npz',old=at(old),span=at(span),mixq=mixq,last=last,err=err,
             used_before=pre.reshape(T,W,2).astype(np.int16))
    del mixed,old,span
    prevtime=np.maximum.accumulate((seen!=0)*(np.arange(T)+1)[:,None,None],0)
    prevtime=np.concatenate((np.zeros_like(prevtime[:1]),prevtime[:-1]))
    E=np.concatenate([np.zeros_like(err[:1],int),err.cumsum(0)[:-1]])
    local=(np.arange(1,T+1)[:,None,None]-prevtime)*(E/np.maximum(1,prevtime))
    rate,reset=privileged(z,seen,err)
    other={'local':local,'never':0.,'always':1.,'reset':reset,'rate':rate}
    pol=list(tab)+list(other)
    # bit fields per feedback timing, uncertainty decisions and wrong reason diagnostics.
    flags=np.zeros((T,W,2),np.uint32); wrong_reason=np.zeros_like(flags)
    rep=np.stack([np.ones_like(z['n']),z['n']],2)
    charge=4*np.abs(a*g)
    loss=(charge*err).sum(2,keepdims=True)*rep
    diag=(a!=0).all(2)
    exactly=diag&(err.sum(2)==1)
    print('policies',pol,flush=True)
    assert len(pol)<=32
    for j,k in enumerate(pol):
        q=at(tab[k]) if k in tab else other[k]
        term=charge*np.minimum(.5,q)
        ask=(term.sum(2,keepdims=True)*rep>.10)
        off=((term*~err).sum(2,keepdims=True)*rep>.10)&((term*err).sum(2,keepdims=True)*rep<=.10)
        wrong=ask&exactly[:,:,None]&off
        flags|=ask.astype(np.uint32)<<j
        wrong_reason|=wrong.astype(np.uint32)<<j
        relative=np.arange(128)[:,None]+z['tau']
        costs=np.where(ask,.10,loss)
        mu=costs[relative,np.arange(W)].mean((0,2)).reshape(6,S).mean(1)
        print(k,'primary extra',round(mu[:4].mean(),6),mu.round(5).tolist(),flush=True)
    np.savez(path/'decisions.npz',world=np.array(world),pol=np.array(pol),flags=flags,
             wrong_reason=wrong_reason,loss=loss,base=base)
if __name__=='__main__':
    start=time.process_time()
    folder=Path(sys.argv[1]);folder.mkdir()
    print(sys.version,np.__version__)
    run(folder)
    print('CPU',time.process_time()-start,'peak KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
