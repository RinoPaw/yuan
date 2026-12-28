from summary import *
import gzip,json,collections
algs=['hybrid','keep','frozen','lean','five','periodic']
def errs(x,raw=False):
    return ((x[:,2:10] if raw else np.clip(x[:,2:10],-1,1))-x[:,0:1])**2
out=[];cnt=collections.Counter()
for seed,k,T,start,tr,vals in map(json.loads,gzip.open('scored.jsonl.gz','rt')):
    cnt[seed,k]+=1;A=np.array(vals)
    assert A.shape==(120,15)
    r=dict(seed=seed,kind=k,trigger=int(tr>=0),recut=0,used=A[start:start+24,10].sum(),drops=A[start:start+60,11].sum(),cpu=A[:,14].mean())
    J=np.flatnonzero(A[start:start+60,11])
    assert tr==(J[0]+start if len(J) else -1)
    if tr>=0:r.update(recut=int(A[tr+1,13]>0))
    for n in [12,24,48]:
        for raw,tag in [(True,'raw'),(False,'m')]:
            E=errs(A[start:start+n],raw).mean(axis=0)
            for j,alg in enumerate(algs):r[alg+tag+str(n)]=E[j]
            p=errs(A[tr+1:tr+1+n],raw).mean(axis=0) if tr>=0 else np.zeros(8)
            for label,x in [('reject',p[6]-p[0]),('oracle',min(0,p[6]-p[0])),('follow',p[7]-p[0])]:
                r[label+tag+str(n)]=x
    out.append(r)
assert len(cnt)==288 and max(cnt.values())==1
export('paired',out)
kinds=['stable','noise','shrink','flip','patch','delay']
metrics=list(out[0])[2:]
def avg(seed):
    a=[r for r in out if r['seed']==seed]
    assert len(a)==6
    return dict(seed=seed,**{m:np.mean([r[m] for r in a]) for m in metrics})
allrows=list(map(avg,range(61241001,61241049)))
S=Study(48)
for k in kinds+['avg']:
    D=S.vector(allrows if k=='avg' else [r for r in out if r['kind']==k],k,metrics)
    fields=['trigger','recut','used']+[a+'m24' for a in algs]+['rejectm24','oraclem24','followm24','keepraw24','hybridraw24']
    print(k,*[round(D[m].mean(),6) for m in fields])
    for n in [12,24,48]:
        for tag in ['m','raw']:
            f=tag+str(n)
            for j in ['reject','oracle','follow']:
                S.compare(k+'-'+j,D[j+f],np.zeros(48),f)
            for alt in ['hybrid','five','periodic','lean','frozen']:
                S.compare(k+'-keep-'+alt,D['keep'+f],D[alt+f],f)
S.save()
