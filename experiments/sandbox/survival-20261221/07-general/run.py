"""Analytical replay on the unchanged game kernel with experimental environment outcomes."""
from calibrate import take,copy,y,np,gzip,json,sys,time,csv
from models import Lean,Plane,Online
from summary import export
real=y.world
def one(seed,mode,log):
    start=time.process_time()
    s=y.Experiment(seed)
    simple=mode in ['lean','plane','hybrid']
    if simple:s.brain=Lean(mode) if mode=='lean' else Plane(mode)
    if mode=='online':s.brain=Online()
    if mode=='rich':s.brain=y.Learner(rich=True)
    alg='scale' if mode in ['scale','rich'] else 'plain'
    offset=seed-91483001
    axis=offset%2
    direction=(-1)**((offset//2)%2)
    threshold=np.random.default_rng(seed*83).uniform(-.35,.35)
    env=np.random.default_rng(seed*43)
    boundary=int(env.integers(90,151))
    u=env.uniform(.25,.75)
    wx,wz=env.choice([-1,1],2)*[u,1-u]
    def segment(q,scene,n):
        rec=[];b=q.brain
        def reader(label,X,noise):
            x,z=X.T; value=x*z if name=='product' else wx*x+wz*z
            if scene=='prefix':
                val=value if q.t<boundary else (.8*np.tanh(3*x) if name=='product' else .75*np.sin(np.pi*z))
                alt=np.zeros(4,bool)
            else:
                if scene=='patch':alt=direction*(X[:,axis]-threshold)>0
                elif scene=='diag':alt=direction*((x+(-1)**axis*z)/np.sqrt(2)-threshold)>0
                else:alt=np.full(4,scene=='C')
                val=np.where(alt,-value,value)
            pred=b.model.predict(y.features(X)) if not simple else b.model.predict(np.column_stack((np.ones(4),X)))
            err=(pred-val)**2
            stats[:]=[int(alt.sum()),float(err[alt].sum()),float(err[~alt].sum())]
            return np.clip(val+noise,-1,1)
        y.world=reader
        stats=[]
        E=24.;exit_at=0
        for j in range(n):
            descr=[b.split,b.cut,b.left[0],b.right[0],len(b.past),b.changes] if simple else [list(b.model.graph)]
            v=take(q,alg)
            E+=v[0]-5.25
            if E<=0 and not exit_at:exit_at=j+1
            rec.append([v[0],v[1],v[2],v[8],*stats,descr])
        y.world=real
        log.write(json.dumps([seed,mode,scene,rec],separators=(',',':'),allow_nan=False)+'\n')
        cnt=sum(v[4] for v in rec)
        return dict(seed=seed,mode=mode,scene=scene,axis=axis,direction=direction,threshold=threshold,
         net=sum(v[0] for v in rec),early=sum(v[0] for v in rec[:24]),late=sum(v[0] for v in rec[-60:]),
         survival=int(not exit_at),exit=exit_at,loss=sum(v[5]+v[6] for v in rec)/(4*n),
         changed=sum(v[5] for v in rec)/cnt if cnt else '',unchanged=sum(v[6] for v in rec)/(4*n-cnt) if cnt<4*n else '',
         splits=sum(v[7][0]>=0 for v in rec) if simple else '',changes=b.changes if simple else '',
         cpu=time.process_time()-start)
    yield segment(s,'prefix',240)
    initial=time.process_time()-start
    for kind in ['A','C','patch','diag']:
        q=copy.deepcopy(s)
        start=time.process_time()-initial
        yield segment(q,kind,120)
if __name__=='__main__':
    name=sys.argv[1];rows=[]
    with gzip.open(name+'.jsonl.gz','xt',compresslevel=2) as log:
        for i in range(int(sys.argv[2]),int(sys.argv[3])):
            for m in ['scale','online','lean','plane','hybrid']:
                rows.extend(one(i+91483001,m,log))
            if i%4==0:print(i+1,time.ctime(),flush=True)
    export(name,rows)
