import stream, models, inspect, csv, gzip
import numpy as np
from bounds import export
def alter(src,a,b):
    assert src.count(a)==1
    return src.replace(a,b)
p=alter(inspect.getsource(models.Plane),'class Plane(Lean):','class NoTime(Lean):')
p=alter(p,'        a,b,c=np.unravel_index','        val[:n-5]=np.inf\n        a,b,c=np.unravel_index')
exec(p,models.__dict__)
f=alter(inspect.getsource(stream.one),'        for t in range(T):b.observe',"        if m!='hybrid':continue\n        for t in range(T):b.observe")
f=alter(f,'q=copy.deepcopy(b);L=[];', 'q=copy.deepcopy(b);q.__class__=models.NoTime;L=[];')
exec(f,stream.__dict__)
out=[]
with gzip.open('blocked.jsonl.gz','xt',compresslevel=2) as log:
    for i in range(48):
        for row in stream.one(i,log):
            assert row['discard']==0
            row['method']='blocked'
            out.append(row)
export('blocked',out)
old={(int(r['seed']),r['kind']):r for r in csv.DictReader(open('stream.csv')) if r['method']=='hybrid'}
assert len(out)==len(old)==288
results=[]
for k in ['stable','noise','shrink','flip','patch','delay']:
    B=[r for r in out if r['kind']==k]
    A=[old[r['seed'],k] for r in B]
    idx=np.random.default_rng(3721).integers(0,48,(20000,48))
    for field in ['raw12','raw24','raw48','clipped48','unchanged48','changed48']:
        a=np.array([float(r[field]) for r in A])
        b=np.array([float(r[field]) for r in B])
        x=b-a;lo,hi=np.quantile(x[idx].mean(axis=1),[.025,.975])
        results.append(dict(kind=k,field=field,anycut=sum(float(r['discard'])>0 for r in A),normal=a.mean(),blocked=b.mean(),diff=x.mean(),lo=lo,hi=hi))
export('posthoc',results)
