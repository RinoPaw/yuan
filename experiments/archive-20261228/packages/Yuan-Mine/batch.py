from networks import *
import replay_structure as tr
def delayed(start,n,p0,recipe):
    # Same exogenous stream. Hold all labels in escrow until a full batch succeeds.
    opt,lr,window,steps=recipe
    p=p0[np.arange(n)%len(p0)].copy()
    m=np.zeros_like(p);v=m.copy()
    attempts=np.zeros((n,2));succ=attempts.copy();sealed=np.array([False,False,True,True]);ix=np.arange(n)
    hist=np.zeros((n,window,2));quality=np.zeros((n,window));count=np.zeros(n,dtype=int)
    rewards=[]; age=np.zeros((n,1))
    for X,d,T,dice,fp in zip(*tape(start,n)):
        pred=forward(p,X)[0]
        ready=((attempts>=2)&(succ>=attempts*.75)).all(axis=1)
        scores=y.utilities(pred,d,sealed)
        choice=np.where(fp>=0,fp,np.where(ready[:,None]|~sealed,scores,-np.inf).argmax(1))
        s=sealed[choice];tried=np.column_stack([s,s&(dice[:,0]<.9)])
        attempts+=tried;succ+=tried&(dice<.9)
        ok=~s|(dice<.9).all(1); t=T[ix,choice]
        rewards.append(ok*(5+4*t+3*s)-d[ix,choice]-.65*s)
        good=ix[ok];j=count[good]%window
        hist[good,j]=X[good,choice[good]];quality[good,j]=t[good];count[good]+=1
        active=ix[ok&(count%12==0)]
        if len(active)==0:continue
        w=np.minimum(count[active],window)[:,None]
        wt=(np.arange(window)<w)/w
        # No change to actions between arrivals. Optimize independent MLPs.
        a=p[active];mm=m[active];vv=v[active];tm=age[active];hx=hist[active];qy=quality[active]
        for _ in range(steps):
            g=grads(a,hx,qy,wt)
            tm+=1
            a,mm,vv=adam(a,g,mm,vv,tm,lr)
        p[active]=a;m[active]=mm;v[active]=vv;age[active]=tm
    return np.array(rewards).T
def grid(args):
    # Synchronize on number of samples, not the encounter clock.
    h,rec=args
    return [h,*rec,float(delayed(83230001,48,np.load(f'p{h}.npy'),rec).sum(1).mean())]
def test(args):
    h,rec=args
    a=delayed(83250001,192,np.load(f'p{h}.npy'),rec)
    save(a,83250001,f"batch{h}")
def field(s):
    rows=tr.single(s)
    return [r for r in rows if r[1] in ('yuan','full','nomem','allnomem')]
def real(h):
    r=json.load(open('selected.json'))[str(h)]
    base=np.load(f'p{h}.npy')
    save(play(83250001,192,base,r),83250001,f'immediate{h}')
    save(play(83250001,192,base,('freeze',0,1,0)),83250001,f'frozen{h}')
if __name__=='__main__':
    recipes=[('adam',lr,w,s) for lr in [.01,.03,.08] for w in [12,36] for s in [4,12,48,96]]
    with Pool(6) as pool:
        ds=pool.map(grid,[(h,r) for h in [4,7] for r in recipes],chunksize=1)
        with open('groupdev.csv','w') as f:
            w=csv.writer(f);w.writerow(['h','optimizer','lr','buffer','steps','net']);w.writerows(ds)
        top={h:max([r for r in ds if r[0]==h],key=lambda r:r[-1])[1:-1] for h in [4,7]}
        print(top,flush=True)
        Path('batchselected.json').write_text(json.dumps(top))
        calls=[pool.apply_async(test,((h,r),)) for h,r in top.items()]+[pool.apply_async(real,(h,)) for h in top]
        z=pool.map(field,range(83250001,83250193))
        for c in calls:c.get()
        with open('groupstruct.csv','w') as f:
            wr=csv.writer(f);wr.writerow('seed,method,net,A1,B,A2,C,grow,prune,recall,mean_active,mean_keep,peak_keep,events'.split(','));wr.writerows(sum(z,[]))
