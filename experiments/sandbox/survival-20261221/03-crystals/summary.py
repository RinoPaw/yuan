"""Paired analysis helpers. Each vector has one entry per independent seed."""
import csv,numpy as np,sys
def table(fn):
    with open(fn+'.csv') as f:return list(csv.DictReader(f))
def export(fn,rows):
    with open(fn+'.csv','x') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
class Study:
    def __init__(self,n):
        self.n=n
        self.idx=np.random.default_rng(3721).integers(0,n,(20000,n))
        self.pairs=[];self.desc=[];self.raw=[{'seed':i} for i in range(n)]
    def compare(self,key,x,y,metric):
        v=x-y
        assert len(v)==self.n and np.all(np.isfinite(v))
        l,h=np.quantile(v[self.idx].mean(axis=1),[.025,.975])
        self.pairs.append(dict(pair=key,metric=metric,mean=v.mean(),lo=l,hi=h,win=(v>0).sum(),tie=(v==0).sum(),loss=(v<0).sum(),min=v.min(),max=v.max()))
        for i,z in enumerate(v): self.raw[i][key+'_'+metric]=z
    def vector(self,seq,tag,cols):
        seq=sorted(seq,key=lambda r:int(r['seed']))
        assert len(seq)==self.n and len(set(r['seed'] for r in seq))==self.n
        ids=[int(r['seed']) for r in seq]
        if self.desc:assert [r['seed'] for r in self.raw]==ids
        else:
            for i,s in enumerate(ids):self.raw[i]['seed']=s
        values={c:np.array([float(r[c]) for r in seq]) for c in cols}
        self.desc.append(dict(group=tag,**{c:z.mean() for c,z in values.items()}))
        return values
    def save(self):
        export('means',self.desc);export('effects',self.pairs);export('paired-deltas',self.raw)
