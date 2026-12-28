from bounds import *
def one(i,log):
    seed=60129001+i;rng=np.random.default_rng(seed)
    T=int(rng.integers(72,121))
    X=rng.uniform(-1,1,(T+60,2));noise=rng.normal(size=T+60)
    rg=np.random.default_rng(seed*43);u=rg.uniform(.25,.75)
    w=rg.choice([-1,1],2)*[u,1-u];f=X@w
    ax=i%2;d=(-1)**((i//2)%2);c=np.random.default_rng(seed*83).uniform(-.35,.35)
    probe=rng.uniform(-1,1,(128,2));mask=d*(probe[:,ax]-c)>0
    assert mask.any() and not mask.all()
    z=probe@w;P=y.features(probe)
    F=y.features(X)
    for m,b in [('lean',Lean('lean')),('hybrid',Plane('hybrid')),('five',Five()),('periodic',Periodic())]:
        for t in range(T):b.observe(X[t],np.clip(f[t]+.035*noise[t],-1,1))
        for kind in ['stable','noise','shrink','flip','patch','delay']:
            q=copy.deepcopy(b);L=[];t0=time.process_time()
            for t in range(T,T+60):
                k=t-T
                patch=kind=='patch' or (kind=='delay' and k>=12)
                mul={'shrink':.5,'flip':-1.}.get(kind,1.)
                target=f[t]*(-1 if patch and d*(X[t,ax]-c)>0 else mul)
                obs=np.clip(target+(.14 if kind=='noise' else .035)*noise[t],-1,1)
                hat=float(q.model.predict(F[t:t+1])[0])
                pred=q.model.predict(P)
                errs=(pred-(np.where(mask,-z,z) if patch else z*mul))**2
                old=q.split;nc=q.changes
                q.observe(X[t],obs)
                L.append([float((hat-target)**2),float((np.clip(hat,-1,1)-target)**2),float(errs[~mask].mean()),float(errs[mask].mean()),int(old<0 and q.split>=0),int(q.changes-nc),int(old!=q.split),old])
            cpu=time.process_time()-t0
            log.write(json.dumps([seed,m,kind,T,L],allow_nan=False,separators=(',',':'))+'\n')
            a=np.array(L);s=12 if kind=='delay' else 0
            row=dict(seed=seed,method=m,kind=kind,cpu=cpu,starts=a[:,4].sum(),discard=a[:,5].sum(),axis_changes=a[:,6].sum(),split_steps=sum(a[:,7]>=0))
            for n in (12,24,48):
                row['window'+str(n)]=a[:n,0].mean()
                for j,label in enumerate(['raw','clipped','unchanged','changed']):
                    row[label+str(n)]=a[s:s+n,j].mean()
            yield row
if __name__=='__main__':
    out=[]
    with gzip.open('stream.jsonl.gz','xt',compresslevel=2) as f:
        for i in range(48):
            out.extend(one(i,f))
            if i%8==0:print(i,time.ctime(),flush=True)
    export('stream',out)
    S=Study(48);D={}
    for k in ['stable','noise','shrink','flip','patch','delay']:
        for m in ['hybrid','lean','five','periodic']:
            D[k,m]=S.vector([r for r in out if (r['kind'],r['method'])==(k,m)],k+'-'+m,list(out[0])[3:])
        for p in ['raw12','raw24','raw48','clipped48','unchanged48']:
            S.compare(k+'-hybrid-five',D[k,'hybrid'][p],D[k,'five'][p],p)
    S.save()
