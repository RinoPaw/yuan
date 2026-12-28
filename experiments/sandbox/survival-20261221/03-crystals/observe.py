"""Isolated study of live snapshot, using original Experiment.step."""
import yuan as y, numpy as np, copy, csv, gzip, json, time, platform, sys
def segment(s,n,mode='keep',boundary=0):
    log=[]
    for t in range(n):
        b=s.brain
        if mode=='refit' and len(b.new)==y.B-1 and b.past:
            orig=b.bank
            data=np.array(b.past)
            F=y.features(data[:,:2])
            b.bank=[(k,y.fit(m.graph,F,data[:,2])) if k<=boundary else (k,m) for k,m in orig]
        r=s.step()['row']
        e=r['update']
        log.append([r['pick'],r['net'],int(r['explore']),int(r['y'] is None),sum(1<<i for i in r['graph']),e['event'] if e else '',e['slot'] if e else None,e['saved'] if e else None,r['y']])
    return log
def row(seed,kind,name,scene,arm,L,limit):
    u=[v[1] for v in L]
    return dict(seed=seed,kind=kind,name=name,scene=scene,arm=arm,net=sum(u),n12=sum(u[:12]),n24=sum(u[:24]),n48=sum(u[:48]),fail=sum(v[3] for v in L),terms=sum(v[4].bit_count() for v in L)/len(L),recalls=sum(v[5]=='recall' for v in L),oldrecalls=sum(v[5]=='recall' and v[6]<=limit for v in L),xz=sum(bool(v[4]&8) for v in L),tanhx=sum(bool(v[4]&16) for v in L))
def run(seed,writer):
    def emit(kind,name,scene,arm,L,limit=0):
        writer.write(json.dumps([seed,kind,name,scene,arm,L],separators=(',',':'),allow_nan=False)+'\n')
        return row(seed,kind,name,scene,arm,L,limit)
    rngend=None
    for name,g,m,r in [('Yuan',1,1,0),('Grow',1,0,0),('LinMem',0,1,0),('RichMem',0,1,1),('Rich',0,0,1),('Lin',0,0,0)]:
        s=y.Experiment(seed)
        if name!='Yuan':s.brain=y.Learner(grow=bool(g),memory=bool(m),rich=bool(r))
        L=segment(s,240)
        if name=='Yuan':base=copy.deepcopy(s)
        L+=segment(s,120)
        if name=='Yuan':stage3=L[240:];rng3=s.rng.bit_generator.state
        L+=segment(s,120)
        if rngend is None:rngend=s.rng.bit_generator.state
        assert s.rng.bit_generator.state==rngend
        yield emit('game',name,'ABAC','full',L)
        for i in range(4):
            yield row(seed,'stage',name,str(i+1),'full',L[i*120:i*120+120],0)
    for scene,start in [('A',240),('C',360),('B',120)]:
        for arm in ['keep','clear','refit']:
            p=copy.deepcopy(base)
            p.t=start
            if arm=='clear':p.brain.bank=[]
            L=segment(p,120,arm,base.brain.serial)
            assert p.rng.bit_generator.state==rng3
            if scene=='A' and arm=='keep':assert L==stage3
            yield emit('fork','Yuan',scene,arm,L,base.brain.serial)
if __name__=='__main__':
    name=sys.argv[1]
    print(platform.python_version(),np.__version__,time.ctime(),flush=True)
    with gzip.open(name+'.jsonl.gz','xt',compresslevel=2) as log,open(name+'.csv','x') as f:
        w=None
        for seed in range(83162001,83162193):
            for r in run(seed,log):
                if w is None:
                    w=csv.DictWriter(f,fieldnames=list(r));w.writeheader()
                w.writerow(r)
            if (seed-83162000)%8==0:
                f.flush()
                print(seed,time.ctime(),flush=True)
