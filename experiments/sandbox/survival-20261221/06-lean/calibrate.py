"""Analysis only. Compare extra candidates after the unmodified learner's own update."""
import numpy as np,copy,csv,sys,gzip,json,time,yuan as y
def take(s,mode):
    b=s.brain
    before=None
    if mode!='plain' and len(b.new)==y.B-1 and len(b.past)>=y.B and b.bank:
        before=(b.past[-y.B:],b.new,b.bank)
    r=s.step()['row']
    flag=0;a=0.;key=0
    if before and r['update']:
        hist,v,bank=before
        assert len(v)==12 and len(hist)==12 and len(bank)<=4
        H,V=np.array(hist),np.array(v)
        X,F=y.features(H[:,:2]),y.features(V[:,:2])
        c=r['update']['candidates']
        best=min(w['cost'] for w in c)
        cutoff=c[0]['cost']-y.MARGIN
        for k,m in bank:
            if mode=='scale':
                p=m.predict(X)
                z=float((p@H[:,2]+.04)/(p@p+.04))
                fit=y.Model(m.graph,tuple(float(t*z) for t in m.weights))
            else:
                z=0.
                fit=y.fit(m.graph,X,H[:,2])
            err=float(np.mean((fit.predict(F)-V[:,2])**2))+y.PEN*(len(m.graph)-3)
            if err<best and err<cutoff:
                best=err
                b.model=fit
                flag=1;a=z;key=k
    return [r['net'],r['pick'],int(r['y'] is None),flag,a,key,sum(1<<i for i in r['graph']),r['update']['event'] if r['update'] else '',int(r['explore'])]
def run(seed,log):
    stream=None
    def emit(m,mode,kind,T):
        log.write(json.dumps([seed,m,mode,kind,T],separators=(',',':'),allow_nan=False)+'\n')
        u=[r[0] for r in T]
        return dict(seed=seed,model=m,mode=mode,kind=kind,net=sum(u),d24=sum(u[:24]),d48=sum(u[:48]),deploy=sum(r[3] for r in T),negative=sum(r[4]<0 for r in T),fail=sum(r[2] for r in T),size=sum(r[6].bit_count() for r in T)/len(T))
    for m in ['Y','R']:
        for mode in ['plain','scale','shape']:
            s=y.Experiment(seed)
            if m=='R':s.brain=y.Learner(rich=True)
            T=[take(s,mode) for _ in range(240)]
            mid=copy.deepcopy(s)
            if mode=='plain' and m=='Y':anchor=mid
            T+=[take(s,mode) for _ in range(240)]
            if stream is None:stream=s.rng.bit_generator.state
            assert stream==s.rng.bit_generator.state
            yield emit(m,mode,'full',T)
            yield emit(m,mode,'A',T[240:360])
            yield emit(m,mode,'last',T[360:])
            for scene,start in [('C',360),('B',120)]:
                f=copy.deepcopy(mid);f.t=start
                L=[take(f,mode) for _ in range(120)]
                yield emit(m,mode,scene,L)
            if m=='Y' and mode!='plain':
                for scene,start in [('A',240),('C',360),('B',120)]:
                    f=copy.deepcopy(anchor);f.t=start
                    L=[take(f,mode) for _ in range(120)]
                    yield emit(m,mode,'same'+scene,L)
if __name__=='__main__':
    with gzip.open('cal.jsonl.gz','xt',compresslevel=2) as log, open('cal.csv','x') as f:
        w=None
        for seed in range(59437001,59437145):
            for r in run(seed,log):
                if w is None:w=csv.DictWriter(f,fieldnames=list(r));w.writeheader()
                w.writerow(r)
            if (seed-59437000)%6==0:
                f.flush()
                print(seed,time.ctime(),flush=True)
