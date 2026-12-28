from b import *
def tasks(s,log):
    r=np.random.default_rng(s)
    A=r.uniform(-1.1,1.1,(286,6));g=r.permutation(6).tolist()
    eps=r.normal(size=30)
    for tag,K in [('deep',[5,6]),('repeat',[5,6]),('sign',[5,6]),('mix',[5,6]),('low',[3,4]),('null',[0]),('loud',[0])]:
        for k in K:
            t=tuple(sorted(g[:k-1]+[g[0]] if tag=='repeat' else g[:k]))
            H=np.sign(A) if tag=='sign' else A
            X,Q=H[:30],H[30:]
            f=value(H,t) if t else np.zeros(len(H))
            if tag=='mix':f+=.5*H[:,g[0]]
            T=f[30:];y=f[:30]+(.14 if tag=='loud' else .04)*eps
            ops=[]
            for step,add,best,bill,*_ in solve(X,y,random.Random(s),'mag',False):
                if bill>500:break
                ops+=add;amount=bill
            Z=columns(X,ops);scale=np.sqrt(np.mean(Z**2,axis=0))
            assert scale.min()>0 and len(ops)==len(set(ops))
            old=choose(ops,score(Z,y,ops))
            new=choose(ops,score(Z/scale,y,ops))
            oldloss=test(old,X,y,Q,T);refit=test(new,X,y,Q,T)
            loss=refit
            if new:
                j=ops.index(new)
                w=nig_log_evidence(np.column_stack((np.ones(30),Z[:,j]/scale[j])),y)[1]
                loss=float(np.mean((w[0]+w[1]*(value(Q,new)/scale[j])-T)**2))
            if tag=='sign':
                assert old==new and abs(loss-oldloss)<1e-10
            print(json.dumps([s,tag,k,t,ops]),file=log)
            yield dict(seed=s,tag=tag,k=k,old=old,new=new,offered=int(t in ops),
                hit=int(old==t) if tag!='mix' else '',hit2=int(new==t) if tag!='mix' else '',
                oldloss=oldloss,refit=refit,loss=loss,cost=amount)
if __name__=='__main__':
    R=[]
    with gzip.open('E.jsonl.gz','xt') as log:
        for s in range(365000,365256):
            R.extend(tasks(s,log))
            if s%32==31:print(s,len(R),time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
    write('E',R)
