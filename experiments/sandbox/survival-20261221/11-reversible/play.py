from live import *
def play(i,log):
    seed=61243001+i
    env=np.random.default_rng(seed*43)
    boundary=int(env.integers(90,151));u=env.uniform(.25,.75)
    w=env.choice([-1,1],2)*[u,1-u]
    ax=i%2;direction=(-1)**((i//2)%2);cut=np.random.default_rng(seed*83).uniform(-.35,.35)
    def world(label,X,noise):
        a=X@w;b=.75*np.sin(np.pi*X[:,1])
        if q.t<240:v=a if q.t<boundary else b
        elif k=='noise':v=b;noise=noise*4
        elif k=='flip':v=-a
        else:v=np.where(direction*(X[:,ax]-cut)>0,-a,a)
        return np.clip(v+noise,-1,1)
    y.world=world
    ref={}
    for m,agent in [('hybrid',Plane('hybrid')),('blend',Blend()),('five',Five())]:
        q=y.Experiment(seed);q.brain=agent
        for _ in range(240):q.step()
        anchor=q
        for k in ['noise','patch','flip']:
            q=copy.deepcopy(anchor);rows=[];t0=time.process_time()
            for _ in range(120):
                r=q.step()['row']
                rows.append([r['net'],r['pick'],r['explore'],r['y'],r['scores'],r['allow']])
            cpu=time.process_time()-t0
            log.write(json.dumps([seed,m,k,rows],separators=(',',':'))+'\n')
            if m=='hybrid':ref[k]=rows
            assert all(a[2]==b[2] for a,b in zip(rows,ref[k]))
            diff=sum(a[1]!=b[1] for a,b in zip(rows,ref[k]))
            U=np.cumsum([r[0] for r in rows])
            yield dict(seed=seed,model=m,kind=k,n24=U[23],n48=U[47],net=U[-1],
              life=int(min(24+U-5.25*np.arange(1,121))>0),diff=diff,cpu=cpu)
if __name__=='__main__':
    out=[]
    with gzip.open('action.jsonl.gz','xt',compresslevel=1) as log:
        for i in range(48):
            out.extend(play(i,log))
            if i%8==0:print(i,time.ctime(),flush=True)
    export('action',out)
    print('done',time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
