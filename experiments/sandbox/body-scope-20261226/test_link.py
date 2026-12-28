"""Plan 00. Arrays use row-vectors. One batched entry per independent development situation."""
from pathlib import Path
from itertools import product
import time,resource,json,sys,csv
import numpy as np

N=256
PROFILES=np.array([[1,1],[1,-1],[1,0],[0,1],[0,0]],float)
GRIPS=('parallel','opposed','left','right','drop')
def unit(t):
    return np.stack([np.cos(t),np.sin(t)],axis=-1)
def rotation(t):
    return np.stack([unit(t),unit(t+np.pi/2)],axis=-2)
def transpose(x):return x.swapaxes(-2,-1)
def io():
    # Separate deterministic development streams, no project runs or formal seeds used.
    roots=np.random.SeedSequence([981731,627317,203413,67481]).spawn(4)
    world,perm,err,noise=[np.random.default_rng(s) for s in roots]
    P=np.eye(4)[np.array([perm.permutation(4) for _ in range(N)])]
    R,C,Z=[rotation(world.uniform(0,2*np.pi,N)) for _ in range(3)]
    C=C@np.diag([1.,.7])@rotation(world.uniform(0,2*np.pi,N))
    same=np.concatenate([R,R],axis=-1)
    split=np.concatenate([R,-R],axis=-1)
    old=transpose(P)@np.concatenate([same,split],axis=1)
    new=np.concatenate([PROFILES[None,:,i,None,None]*Z[:,None] for i in (0,1)],axis=-1)
    M=np.concatenate([np.eye(2),-np.eye(2)],axis=0)
    keys=np.array(list(product(range(4),repeat=4)))
    # Initial action operators are standard basis vectors in a permuted interface.
    prefix=M@P[:,:2]
    return dict(P=P,R=R,C=C,Z=Z,prefix=prefix,old=old,new=new,keys=keys,M=M,
                sx=err.normal(size=(N,8,4)),sy=noise.normal(size=(N,8,2)),
                sf=err.normal(size=(N,4,4)))
def choose(prefix,keys,method):
    if method=='repeat':return prefix.copy()
    if method=='uniform':return np.eye(4)[keys]
    if method=='cycle':return np.broadcast_to(np.eye(4),(N,4,4)).copy()
    assert method=='cover'
    # General action novelty on four equally long commands; no object feedback used.
    U=prefix.copy()
    for _ in range(4):
        penalties=np.sum(np.square(U@np.eye(4)),axis=1)
        cmd=np.eye(4)[penalties.argmin(axis=-1)]
        U=np.concatenate([U,cmd[:,None]],axis=1)
    return U[:,4:]
def slide(x,w,C):
    return (w*x[...,:2]+(1-w)*x[...,2:])@C
def fit(U,X,Y,M,F):
    # Inputs are recorded movements; neither w, new coupling type nor true plant are arguments.
    BF=np.linalg.pinv(M)@F
    B0=np.linalg.pinv(U)@X
    B=np.linalg.pinv(X)@Y
    xl,xr=X[...,:2],X[...,2:]
    vl,vr=np.linalg.pinv(xl)@Y,np.linalg.pinv(xr)@Y
    gap=(np.square(xl@vl-Y)-np.square(xr@vr-Y)).sum(axis=(1,2))
    wt=np.where(abs(gap)<1e-12,.5,(gap<0).astype(float))[:,None,None,None]
    base=U[:,:2,:] # first two commanded axes
    return dict(joint=BF@B[:,None],single=wt*(BF[...,:2]@vl[:,None])+(1-wt)*(BF[...,2:]@vr[:,None]),
       pooled=((BF[...,:2]+BF[...,2:])*.5)@(np.linalg.pinv((xl+xr)*.5)@Y)[:,None],
       direct=np.repeat((base@np.linalg.pinv(U)@Y)[:,None],len(GRIPS),axis=1),
       stale=np.repeat((base@B0@B)[:,None],len(GRIPS),axis=1))
G=unit(np.arange(8)*np.pi/4+.19)
A=np.vstack([unit(np.arange(8)*np.pi/4),[0.,0.]])
def costs(y):
    return np.square(y[...,None,:,:]-G[:,None,:]).sum(axis=-1)+.05*np.square(A).sum(axis=-1)
def eval_arrays(truth,pred):
    y=A@truth
    c=costs(y)
    results={}
    for label,m in pred.items():
        z=A@m
        g=costs(z).argmin(axis=-1)
        chosen=np.take_along_axis(c,g[...,None],axis=-1)[...,0]
        reg=chosen-c.min(axis=-1)
        err=np.square((z-y)[...,:8,:]).sum(axis=-1).mean(axis=-1)
        free=chosen-.05*(g!=8)
        results[label]=(np.stack([err,reg.mean(-1),(reg<1e-10).mean(-1),(g==8).mean(-1),
                                free.mean(-1),chosen.mean(-1)],axis=-1),g.astype('u1'))
    return results
def summarise(arr):
    avg=arr.mean(axis=0)
    avg[0]=np.sqrt(avg[0])
    return dict(zip(('vector_rmse','regret','optimal','idle','unpriced','cost'),avg))

def write(path,rows):
    with path.open('x',newline='') as fo:
        w=csv.DictWriter(fo,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main(out):
    out.mkdir()
    data=io()
    P,C,M=data['P'],data['C'],data['M']
    np.savez_compressed(out/'inputs.npz',**data,A=A,G=G)
    assert np.max(abs(data['prefix']@data['old']-M@np.concatenate([data['R'],data['R']],axis=-1)))<1e-12
    results=[];idx=[];truths=[];raw=[];scores=[];choices=[];ranges=[]
    for policy in ('repeat','uniform','cycle','cover'):
        extras=choose(data['prefix'],data['keys'],policy)
        for n in (2,4):
            U=np.concatenate([data['prefix'],extras[:,:n]],axis=1)
            X=U@data['old']
            ranks=np.linalg.matrix_rank(X)
            counts=np.bincount(ranks,minlength=5)
            ranges.append(dict(policy=policy,n=n,rank2=counts[2],rank3=counts[3],rank4=counts[4]))
            for sigma in (0.,.04):
                obs=X+sigma*data['sx'][:,:n+4]
                free=M@data['new']+sigma*data['sf'][:,None]
                for w in (0.,1.,.5):
                    Y=slide(X,w,C)+sigma*data['sy'][:,:n+4]
                    if policy=='repeat':assert np.array_equal(Y,slide(X,1.-w,C)+sigma*data['sy'][:,:n+4])
                    predictions=fit(U,obs,Y,M,free)
                    for swap in ([0,1] if w!=.5 else [0]):
                        truth=slide(data['new'],1.-w if swap else w,C[:,None])
                        for model,(summary,g) in eval_arrays(truth,predictions).items():
                            meta=dict(index=len(idx),policy=policy,n=n,sigma=sigma,w=w,swap=swap,model=model)
                            idx.append(meta);raw.append(predictions[model]);scores.append(summary);choices.append(g);truths.append(truth)
                            for j,grip in enumerate(GRIPS):
                                results.append(dict(**meta,grip=grip,**summarise(summary[:,j])))
    write(out/'rank.csv',ranges);write(out/'labels.csv',idx);write(out/'by_grip.csv',results)
    np.savez_compressed(out/'trials.npz',prediction=raw,truth=truths,metrics=scores,choice=choices)
    paired=[]
    for row in idx:
        if row['w']==1.:continue
        keys=('policy','n','sigma','swap','model')
        h={k:row[k] for k in keys}
        js=[r['index'] for r in idx if all(r[k]==row[k] for k in keys) and (r['w']==.5)==(row['w']==.5)]
        a=np.stack([scores[i] for i in js]).mean(axis=0)
        for j,grip in enumerate(GRIPS+('all',)):
            v=a[:,j] if j<5 else a.mean(axis=1)
            z=dict(**h,link='share' if row['w']==.5 else 'one',grip=grip,**summarise(v))
            paired.append(z)
            if grip=='opposed' and z['policy']=='repeat' and z['link']=='one':
                assert z['optimal']<=.5+1e-10
    write(out/'summary.csv',paired)
    print('axis ranks',ranges)
    print('format policy,n,sigma,model,vector_rmse,regret,optimal,idle')
    for z in paired:
        if z['grip']=='opposed' and z['link']=='one' and z['swap']==0 and (z['model']=='joint' or (z['policy']=='cover' and z['n']==4)):
            print(z['policy'],z['n'],z['sigma'],z['model'],*[round(z[k],6) for k in ('vector_rmse','regret','optimal','idle')])
    print('models',len(idx),'cpu',time.process_time(),'rss_kib',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__':main(Path(sys.argv[1]))
