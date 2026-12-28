from run import *
class Blend(Plane):
    """One old formula, two running sums. Same observations as Plane."""
    def __init__(self):
        super().__init__('hybrid')
        self.saved=None
        self.B=self.D=0.
    def alpha(self):
        return min(1.,max(0.,self.B/self.D)) if self.D else .5
    def predict(self,F):
        h=np.clip(super().predict(F),-1,1)
        if self.saved is None:return h
        s=np.clip(self.saved.predict(F),-1,1)
        return h+self.alpha()*(s-h)
    def observe(self,xz,target):
        if self.saved is not None:
            F=y.features(xz[None,:])
            h=clip(super().predict(F)[0])
            d=clip(self.saved.predict(F)[0])-h
            self.B+=d*(target-h);self.D+=d*d
        before=(self.split,self.cut,self.left,self.right)
        nc=self.changes
        super().observe(xz,target)
        if self.changes>nc:
            if self.saved is None or self.D>2*self.B:
                self.saved=Plane('hybrid')
                self.saved.split,self.saved.cut,self.saved.left,self.saved.right=before
                self.saved.past=[None]
            self.B=self.D=0.
def verify():
    count=0
    for l,z in zip(gzip.open('new.jsonl.gz','rt'),gzip.open('weights.jsonl.gz','rt'),strict=True):
        s,k,T,_,_,A=json.loads(l)
        if s not in (61242001,61242048):continue
        iseed,kind,W=json.loads(z);assert (s,k)==(iseed,kind)
        rng=np.random.default_rng(s);assert T==rng.integers(72,121)
        X=rng.uniform(-1,1,(T+120,2));g=rng.normal(size=T+120)
        rg=np.random.default_rng(s*43);u=rg.uniform(.25,.75);w=rg.choice([-1,1],2)*[u,1-u]
        b=Blend();F=y.features(X)
        for i,x in enumerate(X):
            if i<T:o=clip(x@w+.035*g[i])
            else:
                t=i-T;h=clip(A[t][2]);v=clip(A[t][4]);o=A[t][1]
                assert abs(b.predict(F[i:i+1])[0]-(h+W[t]*(v-h)))<1e-9
                count+=1
            b.observe(x,o)
    assert count==1440;print('matches',count)
