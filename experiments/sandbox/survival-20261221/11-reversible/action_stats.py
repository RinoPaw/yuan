from summary import *
S=Study(48)
out=table('action');assert len(out)==432
metrics='n24 n48 net life diff cpu'.split()
def avg(seed,m):
    a=[r for r in out if int(r['seed'])==seed and r['model']==m]
    assert len(a)==3
    return dict(seed=seed,**{j:np.mean([float(r[j]) for r in a]) for j in metrics})
for k in ['noise','patch','flip','avg']:
    D={}
    for m in ['hybrid','blend','five']:
        a=([avg(s,m) for s in range(61243001,61243049)] if k=='avg' else
            [r for r in out if r['kind']==k and r['model']==m])
        D[m]=S.vector(a,k+'-'+m,metrics)
    for m in ['hybrid','five']:
        for f in metrics:S.compare(k+'-blend-'+m,D['blend'][f],D[m][f],f)
export('actionmeans',S.desc);export('actioneffects',S.pairs);export('actiondeltas',S.raw)
