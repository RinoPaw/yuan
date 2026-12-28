from bounds import *
import resource, math
src=inspect.getsource(Plane).replace('class Plane(Lean):','class Hold(Lean):')
assert src.count('        a,b,c=np.unravel_index')==1
src=src.replace('        a,b,c=np.unravel_index','        val[:n-5]=np.inf\n        a,b,c=np.unravel_index')
exec(src,models.__dict__)
def clip(z):return min(1.,max(-1.,float(z)))
def freeze(b):
    p=Plane('hybrid')
    p.split,p.cut,p.left,p.right=b.split,b.cut,b.left,b.right
    p.past=[None] if b.past else []
    return p
class Keeper:
    def __init__(self):
        self.q=Plane('hybrid');self.saved=None;self.diff=0.
    def step(self,x,F,o,branch=False):
        q=self.q;old=self.saved
        h=float(q.predict(F)[0]);s=float(old.predict(F)[0]) if old else h
        use=int(old is not None and self.diff<=0.)
        chosen=s if use else h
        self.diff+=(clip(s)-o)**2-(clip(h)-o)**2
        nc=q.changes
        hist=q.past
        before=(q.split,q.cut,q.left,q.right)
        q.observe(x,o)
        alt=None;drops=q.changes-nc
        if drops:
            if old is None or self.diff>0:
                v=Plane('hybrid');v.split,v.cut,v.left,v.right=before;v.past=[None]
                self.saved=v
            self.diff=0.
            if branch:
                assert hist[-1][-1]==o and len(hist)>len(q.past)
                z=models.Hold('hybrid');z.past=hist.copy();z.fit()
                assert z.changes==0
                z.__class__=Plane;alt=z
        assert not self.saved or len(self.saved.past)==1
        return (h,chosen,s,use,drops,len(q.past)),alt
def single(i,log):
    seed=61241001+i;r=np.random.default_rng(seed)
    T=int(r.integers(72,121));X=r.uniform(-1.,1.,(T+120,2));N=r.normal(size=T+120)
    rg=np.random.default_rng(seed*43);u=rg.uniform(.25,.75)
    w=rg.choice([-1,1],2)*[u,1-u];f=X@w
    ax=i%2;d=(-1)**((i//2)%2);c=np.random.default_rng(seed*83).uniform(-.35,.35)
    F=y.features(X)
    initial=[Keeper(),Lean('lean'),Five(),Periodic()]
    for t in range(T):
        obs=clip(f[t]+.035*N[t])
        initial[0].step(X[t],F[t:t+1],obs)
        for q in initial[1:]:q.observe(X[t],obs)
    for k in ['stable','noise','shrink','flip','patch','delay']:
        K,L,V,P=copy.deepcopy(initial)
        start=12 if k=='delay' else 0
        Y=f[T:].copy()
        if k in ['patch','delay']:
            Y[start:]*=np.where(d*(X[T+start:,ax]-c)>0,-1.,1.)
        if k=='shrink':Y*=.5
        if k=='flip':Y*=-1
        O=np.clip(Y+(.14 if k=='noise' else .035)*N[T:],-1,1)
        al=None;trigger=-1;ledger=0.;data=[]
        for j,o in enumerate(O):
            t=j+T;x=X[t];feature=F[t:t+1]
            prior=time.process_time_ns()
            (h,b,s,use,cut,n),fork=K.step(x,feature,o,trigger<0 and start<=j<start+60)
            elapsed=(time.process_time_ns()-prior)/1e6
            a=h;follow=h;recut=0
            if al is not None and j<=trigger+48:
                a=float(al.predict(feature)[0]);follow=a if ledger<0 else h
                ledger+=(clip(a)-o)**2-(clip(h)-o)**2
                old=al.changes;al.observe(x,o);recut=al.changes-old
            if fork is not None:
                trigger=j;al=fork
            basic=[]
            for q in (L,V,P):
                basic.append(float(q.model.predict(feature)[0]));q.observe(x,o)
            data.append([float(Y[j]),float(o),h,b,s,*basic,a,follow,use,cut,n,recut,elapsed])
        assert np.all(np.isfinite(data))
        log.write(json.dumps([seed,k,T,start,trigger,data],separators=(',',':'))+'\n')
if __name__=='__main__':
    with gzip.open(sys.argv[1]+'.jsonl.gz','xt',compresslevel=1) as log:
        for i in range(int(sys.argv[2])):
            single(i,log)
            if i%4==0:
                print(i,time.ctime(),time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
    print('done',time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
