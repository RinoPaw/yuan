"""Secondary analysis of archived 11C. Python 3.10+, NumPy 2.3.5. No policy rollout."""
from pathlib import Path
import sys,json,hashlib,numpy as np
assert __debug__
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'yuan-research-notes/context-match-20261226'
path=root/'results/mine.npz'
assert hashlib.sha256(path.read_bytes()).hexdigest()=='252b1009ca271bad9f215cb604938841f8d31683c81a52d09c0d7fb845cb1125'
N=144;T=360;ix=np.arange(N)
with np.load(path,allow_pickle=False) as f:
    act=f['learn_pick']; y=f['learn_seen']; stored=f['learn_p']
assert act.shape==y.shape==(N,T) and stored.shape==(N,T,4)
def coordinates(s):
    # Advance the archived development input stream exactly as in inputs.py.
    # Only the visible coordinates are returned. No hidden values or phase labels.
    g=np.random.default_rng(s);q=[]
    for _ in range(T):
        q.append(g.uniform(-1,1,(4,2)))
        g.uniform(.2,1.4,4);g.normal(0,.035,4);g.random(2);g.random();g.integers(4)
    return q
X=np.repeat(np.array([coordinates(61243001+i) for i in range(48)]),3,axis=0)
def fit(x,y):
    z=x.transpose(0,2,1)
    return np.linalg.solve(z@x+np.eye(3),z@y[:,:,None])
def predict(x,h,v,n,d,e):
    valid=np.arange(36)[None,:]<n[:,None]
    design=np.concatenate([np.ones((N,36,1)),h],axis=2)*valid[:,:,None]
    tests=np.concatenate([np.ones((N,4,1)),x],axis=2)
    base=(tests@fit(design,v))[:,:,0].clip(-1,1)
    weight=fit(d,e)
    dist=np.where(valid[:,None,:,None],(h[:,None,:,:]-x[:,:,None,:])**2,np.inf)
    def retrieved(L):
        subset=dist[:,:,:L]
        hit=np.concatenate((subset.sum(3).argmin(2)[:,:,None],subset.argmin(2)),axis=2)
        feedback=v[ix[:,None,None],hit]
        z=np.where((n>0)[:,None,None],feedback-base[:,:,None],0.)
        return (base+(z@weight)[:,:,0]).clip(-1,1),z
    long,z=retrieved(36);short,_=retrieved(12)
    return long,short,base,z
def replay(Y):
    h=np.zeros((N,36,2));v=np.zeros((N,36));n=np.zeros(N,int)
    d=np.zeros((N,36,3));e=np.zeros((N,36))
    errs=np.zeros((N,T,2));switch=np.zeros((N,T),bool)
    pred=np.empty((N,T,4));maxdev=0.
    for t in range(T):
        p,s,b,z=predict(X[:,t],h,v,n,d,e)
        maxdev=max(maxdev,abs(stored[:,t]-p).max())
        recent=errs[:,max(0,t-12):t].sum(axis=1)
        flag=recent[:,1]<recent[:,0]
        switch[:,t]=flag
        a=act[:,t]
        lp,sp,bp=(w[ix,a] for w in (p,s,b))
        pred[:,t]=np.stack((lp,sp,bp,np.where(flag,sp,lp)),axis=1)
        obs=Y[:,t];u=np.where(np.isfinite(obs))[0]
        errs[u,t]=(pred[u,t,:2]-obs[u,None])**2
        for col in (h,v,d,e):col[u,1:]=col[u,:-1]
        n[u]=np.minimum(n[u]+1,36)
        h[u,0]=X[u,t,a[u]];v[u,0]=obs[u]
        d[u,0]=z[u,a[u]];e[u,0]=obs[u]-bp[u]
    assert np.isfinite(pred).all() and maxdev<1e-10, maxdev
    return switch,pred,float(maxdev)
switch,pred,dev=replay(y)
# Re-evaluate independence of decisions from the current and future labels,
# holding archived predictions out of the decision rule.
assert np.ptp(switch[:,:241].reshape(48,3,241),axis=1).max()==0 if switch.dtype!=np.bool_ else np.all(switch[:,:241].reshape(48,3,241)==switch[::3,None,:241])
loss=(pred-y[:,:,None])**2
for t in range(360):
    hist=np.nansum(loss[:,max(0,t-12):t,:2],axis=1)
    assert np.all(switch[:,t]==(hist[:,1]<hist[:,0]))
def estimate(x):
    assert len(x)==48 and np.isfinite(x).all()
    m=x.mean(); half=2.011740514*np.std(x,ddof=1)/np.sqrt(len(x))
    return [round(float(a),8) for a in [m,m-half,m+half]]+[int(sum(x<0)),int(sum(x==0)),int(sum(x>0))]
out={'numpy':np.__version__,'n_prediction_checks':int(stored.size),'max_delta':dev,'outcomes':{}}
for k in [24,12,120]:
    seg=slice(240,240+k)
    err=loss[:,seg].reshape(48,3,k,4)
    obs=np.isfinite(err[:,:,:,0]);assert obs.any(axis=-1).all()
    rate=switch[:,seg].reshape(48,3,k)
    avg=np.nanmean(err,axis=2)
    block={}
    for i,case in enumerate(['all','noise','patch','flip']):
        a=avg.mean(1) if not i else avg[:,i-1]
        mask=obs if not i else obs[:,i-1]
        use=rate if not i else rate[:,i-1]
        block[case]={'missing':int((~mask).sum()),'use_short':round(float(use.mean()),7),
          'means_L_S_B_gate':a.mean(0).round(8).tolist(),
          'gate_minus_ref':{name:estimate(a[:,3]-a[:,j]) for j,name in enumerate(['long','short','base'])}}
    out['outcomes'][k]=block
print(json.dumps(out,separators=(',',':')))
