from core import *
import gzip,json
def table(seed,k):
    r=np.random.default_rng(seed)
    X=r.uniform(-1.1,1.1,(248,6));N=r.normal(0,.04,120)
    t=tuple(sorted(r.permutation(6).tolist()[:k]))
    return X,N,t
def results(s,k,n,amp,X,T,y,goal,ops,mode):
    Z=columns(X[:n],ops);sc=score(Z,y,ops)
    ev=sc+np.array([cost(a) for a in ops])
    if goal in ops:
        j=ops.index(goal)
        gain=ev[j];margin=sc[j]
    else:gain=margin=np.nan
    for method,m in [('orig',sc),('evidence',ev)]:
        b=choose(ops,m)
        yield dict(seed=s,order=k,n=n,amp=amp,mode=mode,method=method,offered=int(goal in ops),
          hit=int(goal==b),mse=test(b,X[:n],y,X[n:],T),gain=gain,margin=margin,winlen=len(b))
def main():
    ops=base+[t for k in range(3,7) for t in it.combinations(range(6),k)]
    for s in range(363000,363128):
        for k in [0,1,3,4,5,6]:
            X,N,t=table(s,k)
            for amp in (['unit','equal'] if k>=4 else ['unit']):
                scale=1 if amp=='unit' else (1.1**2/3)**((3-k)/2)
                Y=value(X,t)*scale if k else np.zeros(len(X))
                for n in [30,120]:
                    XX=np.vstack((X[:n],X[120:]))
                    yield from results(s,k,n,amp,XX,Y[120:],Y[:n]+N[:n],t,ops,'known')
    for s,k,fam,h,cap,t,L in map(json.loads,gzip.open('B.jsonl.gz','rt')):
        if h!='mag' or cap or fam!='distinct':continue
        r=np.random.default_rng([s,k,0])
        assert sorted(r.permutation(6).tolist()[:k])==t
        X=r.uniform(-1.1,1.1,(60,6));Y=value(X,tuple(t));y=Y[:30]+r.normal(0,.04,30)
        terms0=[tuple(v) for step in L for v in step[1]]
        yield from results(s,k,30,'unit',X,Y[30:],y,tuple(t),terms0,'replay')
if __name__=='__main__':
    rows=list(main());write('C',rows)
    K='mode order n amp method'.split();out=[]
    for key in sorted(set(tuple(r[q] for q in K) for r in rows)):
        a=[v for v in rows if tuple(v[q] for q in K)==key]
        b=[v for v in a if v['offered']]
        L=dict(zip(K,key));L.update(samples=len(a),offered=len(b),beats0=sum(v['margin']>0 for v in b),hit=sum(v['hit'] for v in a),loss=np.mean([v['mse'] for v in a]),gain=np.median([v['gain'] for v in b]) if b else '',avglen=np.mean([v['winlen'] for v in a]))
        out.append(L)
    write('Cmeans',out)
