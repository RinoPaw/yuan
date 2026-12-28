from run import *
from functools import lru_cache
@lru_cache(None)
def pre(seed,T):
    r=np.random.default_rng(seed);assert T==r.integers(72,121)
    X=r.uniform(-1,1,(T+120,2));g=r.normal(size=T+120)
    rg=np.random.default_rng(seed*43);u=rg.uniform(.25,.75);w=rg.choice([-1,1],2)*[u,1-u]
    O=np.clip(X[:T]@w+.035*g[:T],-1,1);K=Keeper();F=y.features(X)
    R=[]
    for t in range(T):
        (h,b,s,use,cut,n),_=K.step(X[t],F[t:t+1],O[t])
        R.append([0,O[t],h,b,s,0,0,0,0,0,use,cut,n,0,0])
    return R
methods='hybrid keep half blend fresh lean five periodic'.split()
out=[];kinds=['stable','noise','shrink','flip','patch','delay']
with gzip.open('weights.jsonl.gz','xt',compresslevel=1) as log:
 for seed,k,T,j,tr,L in map(json.loads,gzip.open('new.jsonl.gz','rt')):
    assert tr==-1
    B=D=0.;prev=0;raw=[];bounded=[];weights=[]
    for i,row in enumerate(pre(seed,T)+L):
        z,o,h,keep,s,lean,five,per,_,_,use,cut,*_=row
        a=min(1.,max(0.,B/D)) if D else .5
        if i>=T:
            vals=[h,keep,.5*(h+s),h+a*(s-h),h if prev else keep,lean,five,per]
            raw.append((np.array(vals)-z)**2)
            tmp=np.clip(vals,-1,1)
            tmp[2]=.5*(clip(h)+clip(s))
            tmp[3]=clip(h)+a*(clip(s)-clip(h))
            bounded.append((tmp-z)**2);weights.append(a)
        d=clip(s)-clip(h)
        B+=d*(o-clip(h));D+=d*d
        if cut:B=D=0.
        prev=cut
    log.write(json.dumps([seed,k,weights])+'\n')
    R=dict(seed=seed,kind=k,w24=np.mean(weights[j:j+24]))
    for n in [12,24,48]:
        for tag,E in [('raw',raw),('m',bounded)]:
            R.update({m+tag+str(n):x for m,x in zip(methods,np.mean(E[j:j+n],axis=0))})
    out.append(R)
export('newpaired',out)
metrics=list(out[0])[2:]
def avg(seed):
    a=[r for r in out if r['seed']==seed]
    assert len(a)==6
    return dict(seed=seed,**{m:np.mean([r[m] for r in a]) for m in metrics})
allrows=list(map(avg,range(61242001,61242049)))
S=Study(48)
print(methods,'weight')
for k in kinds+['avg']:
    D=S.vector(allrows if k=='avg' else [r for r in out if r['kind']==k],k,metrics)
    print(k,*[round(D[a+'m24'].mean(),6) for a in methods],round(D['w24'].mean(),3))
    for n in [12,24,48]:
        for tag in ['m','raw']:
            f=tag+str(n)
            for m in ['blend','fresh','half']:
                for alt in methods:
                    if alt!=m:S.compare(k+'-'+m+'-'+alt,D[m+f],D[alt+f],f)
export('newmeans',S.desc);export('neweffects',S.pairs);export('newdeltas',S.raw)
