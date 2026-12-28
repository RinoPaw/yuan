from b import *
def task(s,k,log):
    r=np.random.default_rng(s)
    A=r.uniform(-1.1,1.1,(158,6));p=r.permutation(6).tolist()
    t=tuple(sorted(p[:k])) if k>0 else ()
    T=value(A,t) if t else np.zeros(len(A));X=A[:30]
    y=T[:30]+r.normal(0,.14 if k<0 else .04,30)
    ops=[]
    for step,add,best,bill,n,*_ in solve(X,y,random.Random(s),'mag',False):
        if bill>500:break
        ops+=add;amount=bill
    M=len(ops);assert M==len(set(ops))
    Z=columns(X,ops);QQ=columns(A[30:],ops)
    pr=np.array([cost(v) for v in ops])
    for norm in (False,True):
        w=np.sqrt(np.mean(Z**2,axis=0)) if norm else np.ones(M)
        assert np.min(w)>0
        raw=score(Z/w,y,ops)
        for name,sc in [('original',raw),('count',raw+pr-math.log(M)),('none',raw+pr)]:
            if norm and name=='none':continue
            z=choose(ops,sc);j=ops.index(z) if z else -1
            B=np.ones((len(y),1));V=np.ones((len(QQ),1))
            if z:
                B=np.column_stack((B,Z[:,j]/w[j]))
                V=np.column_stack((V,QQ[:,j]/w[j]))
            bcoef=nig_log_evidence(B,y)[1]
            l=np.mean((V@bcoef-T[30:])**2)
            method=('norm_' if norm else '')+name
            if method=='original':
                assert abs(l-test(z,X,y,A[30:],T[30:]))<1e-9
            yield dict(seed=s,k=k,method=method,offered=int(t in ops),hit=int(z==t),loss=float(l),num=M,work=amount,selected=z)
    print(json.dumps([s,k,t,ops]),file=log)
if __name__=='__main__':
    R=[]
    with gzip.open('D.jsonl.gz','xt') as log:
        for s in range(364000,364128):
            for k in (0,-1,3,4,5,6):R.extend(task(s,k,log))
    write('D',R)
    print(len(R),time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
