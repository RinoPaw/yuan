from core import *
import heapq,gzip,json
def solve(X,y,rng,how,cap):
    pool=[];seen=set();best=();score0=0.
    t0=time.process_time_ns();bill=1;longest=0;length=0
    for step in range(37):
        if not step:ops=base;bill+=len(base)
        else:
            p=heapq.heappop(pool)[2];bill+=1+D
            ops=[a for a in children(p) if a not in seen]
            bill+=sum(len(a)+1 for a in ops)
        if ops:
            Z=columns(X,ops);sc=score(Z,y,ops);mg=mag(Z,y)
            for a,m,e in zip(ops,mg,sc):
                assert a not in seen
                seen.add(a);length+=len(a);longest=max(longest,len(a))
                if e>score0:best=a;score0=e
                tie=rng.random()
                if len(a)>=2 and (not cap or len(a)<4):
                    weight={'mag':m,'evidence':e,'random':0.}[how]
                    heapq.heappush(pool,(-float(weight),tie,a))
        yield step,ops,best,bill,len(seen),length,longest,(time.process_time_ns()-t0)/1e6
def walk(seed,log):
    for pattern in ['distinct','repeat']:
        for k in range(3,7):
            r=np.random.default_rng([seed,k,int(pattern=='repeat')])
            g=r.permutation(6).tolist()
            goal=tuple(sorted(g[:k] if pattern=='distinct' else g[:k-1]+[g[0]]))
            A=r.uniform(-1.1,1.1,(60,D));f=value(A,goal);X=A[:30]
            y=f[:30]+.04*r.normal(size=30)
            modes=[(h,c) for h in ['mag','evidence','random'] for c in (True,False)]
            r.shuffle(modes)
            for how,cap in modes:
                rr=random.Random(seed*100+k)
                path=list(solve(X,y,rr,how,cap))
                assert len(path)==37
                print(json.dumps([seed,k,pattern,how,cap,goal,path],separators=(',',':')),file=log)
                first=next((j for j,ops,*_ in path if goal in ops),-1)
                win=next((j for j,ops,best,*_ in path if best==goal),-1)
                sg=score(columns(X,[goal]),y,[goal])[0]
                for j in (6,18,36,500):
                    i=max(x[0] for x in path if x[3]<=j) if j==500 else j
                    _,_,b,bill,n,L,deep,ms=path[i]
                    sb=score(columns(X,[b]),y,[b])[0] if b else 0.
                    seen=int(0<=first<=i)
                    assert not (cap and k>4 and seen)
                    yield dict(seed=seed,kind=pattern,k=k,method=how,cap=int(cap),budget=j,
                          hit=int(b==goal),offered=seen,oracle=int(sg>sb or b==goal),loss=test(b,X,y,A[30:],f[30:]),
                          steps=i,cost=bill,unique=n,length=L,degree=deep,cpu=ms,first=first,win=win)
if __name__=='__main__':
    R=[]
    with gzip.open('B.jsonl.gz','xt',compresslevel=1) as log:
        for i in range(362000,362064):
            R.extend(walk(i,log))
            if i%8==7:print(i,time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
    write('B',R)
