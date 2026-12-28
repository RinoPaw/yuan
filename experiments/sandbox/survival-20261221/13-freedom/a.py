from core import *
def one(seed):
    r=np.random.default_rng(seed)
    a,b,c,d,*_=map(int,r.permutation(D))
    target=tuple(sorted([a,b,c]))
    srcs={'share':tuple(sorted([a,b,d])),'ind':tuple(sorted(map(int,r.permutation(D)[:3])))}
    perm=r.permutation(D).tolist()
    for fam in ['even','sign']:
        draw=lambda:r.uniform(-1.1,1.1,(60,D)) if fam=='even' else r.choice([-1.,1.],(60,D))
        old=draw();eps=.04*r.normal(size=60);z=columns(old,source)
        A=draw();f=value(A,target);X=A[:30];y=f[:30]+.04*r.normal(size=30)
        F=columns(X,base);q=score(F,y,base);active=choose(base,q)
        ps=[base[i] for i in r.permutation(np.arange(6,27)) if base[i]!=active]
        raw=dict(zip(base,q));absco=dict(zip(base,mag(F,y)))
        alt=ps[0]
        for kind,s0 in srcs.items():
            s=choose(source,score(z,value(old,s0)+eps,source))
            def part(t):
                allowed=set(it.combinations(sorted(t),2))
                return max((p for p in ps if p in allowed),key=raw.get,default=alt)
            arms=dict(winner=active if len(active)==2 else (),paid=active if len(active)==2 else alt,
               random=alt,rej=max(ps,key=raw.get),abs=max(ps,key=absco.get),
               old=part(s),shuffle=part([perm[j] for j in s]))
            for name,p in arms.items():
                ops=children(p) if p else []
                win=active
                if ops:
                    sc=score(columns(X,ops),y,ops);best=int(sc.argmax())
                    if sc[best]>raw.get(active,0.):win=ops[best]
                loss=test(win,X,y,A[30:],f[30:])
                yield dict(seed=seed,fam=fam,kind=kind,method=name,target=target,src=s0,sourcehit=int(s0==s),
                  parent=p,active=active,winning=win,extra=len(ops),offer=int(target in ops),hit=int(win==target),mse=loss)
if __name__=='__main__':
    t=time.process_time();rows=[r for i in range(361000,361128) for r in one(i)]
    assert all(r['extra']==6 for r in rows if r['method']!='winner')
    write('A',rows)
    print(len(rows),time.process_time()-t,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
