import argparse,signal,os,sys,time,math,json,hashlib,itertools
from pathlib import Path
import numpy as np
from models import canon_mul,eval_exprs
from yuan_minimal_v2 import YuanMinimalV2
ROOT=Path(__file__).parent
DIMS=(16,64,128)
ARMS=('yuan','sparse_omp','genetic','truncdict','poly2')
MODES=('count','wall')
CASES=('continuous','binary-parity')
CAP=2048
WALL=.040
PAIRS=16
R=np.random.default_rng
class StopSearch(Exception): pass
def alarm(signum, frame):raise StopSearch()
def inp(i): return ('in',int(i))
def tt(a): return ('tanh',a)
def mul(a,b): return canon_mul(a,b)
def pool(idx):
    q=[inp(i) for i in idx]
    return [*q,*map(tt,q),*(mul(a,b) for a,b in itertools.combinations_with_replacement(q,2)),
            *(mul(mul(a,b),c) for a,b,c in itertools.combinations(q,3)),
            *(mul(a,mul(b,b)) for a,b in itertools.permutations(q,2)),
            *(tt(mul(a,b)) for a,b in itertools.combinations(q,2)),
            *(mul(tt(a),tt(b)) for a,b in itertools.combinations(q,2))]
def sample_ast(D,r):
    t=int(r.integers(8)); a,b,c=map(inp,r.integers(D,size=3))
    return [a,tt(a),mul(a,b),mul(mul(a,b),c),mul(a,mul(b,b)),tt(mul(a,b)),mul(tt(a),tt(b)),tt(mul(mul(a,b),c))][t]
def mutate(e,D,r):
    n=int(r.integers(4))
    if n==0:return sample_ast(D,r)
    if n==1:return tt(e)
    if n==2:return mul(e,inp(r.integers(D)))
    if e[0]=='in':return inp(r.integers(D))
    if e[0]=='tanh':return tt(mutate(e[1],D,r))
    return mul(e[1],mutate(e[2],D,r)) if r.integers(2) else mul(mutate(e[1],D,r),e[2])
def corr(F,v):
    z=F-F.mean(0); q=v-v.mean()
    return abs(q@z)/(np.linalg.norm(q)*np.linalg.norm(z,axis=0)+1e-12)
def power(e):
    if e[0]=='in':return 1
    if e[0]=='tanh': return 1+power(e[1])
    return 1+power(e[1])+power(e[2])
def support(e):
    if e[0]=='in':return {e[1]}
    if e[0]=='bias':return set()
    if e[0]=='tanh':return support(e[1])
    return support(e[1])|support(e[2])
def fit(X,y,expr):
    A=eval_exprs(expr,X)
    return np.linalg.solve(A.T@A+np.diag([1e-9]+[.02]*(len(expr)-1)),A.T@y)
def mse(pred,y): return float(np.mean((pred-y)**2))
def build_tape(seed,D,case):
    g=R(seed+int(case=='binary-parity')*17); N=384
    u=g.uniform(-1,1,(N,128))
    if case=='continuous':
        y=.45*u[:,0]+.35*np.tanh(3*u[:,1])+.9*(u[:,0]*u[:,1]*u[:,2])
        noise=g.normal(0,.03,N)
    else:
        u=np.where(u>=0,1.,-1.);y=u[:,0]*u[:,1]*u[:,2]
        noise=np.zeros(N)
    p=R(seed+D*71).permutation(D)
    X=u[:,:D][:,p]
    return X,y+noise,y,tuple(sorted(np.flatnonzero(p<3).tolist()))
def armfit(arm,mode,X,y,T,z,hidden,seed):
    D=X.shape[1];a,b=72,128
    train,vt=X[:a],X[a:b]; tr,vy=y[:a],y[a:b]
    bias=(('bias',),)
    expr,w=bias,np.array([float(tr.mean())])
    best=mse(np.full(b-a,w[0]),vy)
    used=dict(screen=0,corr=0,fit_validate=0)
    deadline=None; over=False; timed=False; fitted=None; elites=[]
    def charge(k,v):
        if mode=='count' and sum(used.values())+v>CAP:raise StopSearch()
        used[k]+=v
    t0=time.perf_counter()
    if mode=='wall':
        signal.signal(signal.SIGALRM,alarm);signal.setitimer(signal.ITIMER_REAL,WALL)
    try:
        r=R(seed)
        if arm=='poly2':
            base=(1.+(train@train.T)/D)**2
            alpha=np.linalg.solve(base+np.eye(a)*.05,tr)
            fitted=alpha
            best=mse((1.+(vt@train.T)/D)**2@alpha,vy)
        else:
            yuan=YuanMinimalV2(D) if arm=='yuan' else None
            for step in range(4):
                resid=tr-eval_exprs(expr,train)@w
                if arm=='yuan':
                    charge('screen',D);yuan.brain.exprs=expr
                    candidates=yuan._build_pool(train,resid)
                elif arm=='sparse_omp':
                    charge('screen',3*D)
                    scores=[corr(train,resid),corr(train**2,resid**2),corr(np.tanh(3*train),resid)]
                    idx=np.argsort(-np.maximum.reduce(scores),kind='stable')[:min(10,D)]
                    candidates=pool(list(map(int,idx)))
                elif arm=='genetic':
                    candidates=[]
                    for j in range(256):
                        child=mutate(elites[j%len(elites)],D,r) if elites and j<192 else sample_ast(D,r)
                        if power(child)<=9:candidates.append(child)
                else:
                    candidates=[] if step else [sample_ast(D,r) for _ in range(1200)]
                    if not candidates:candidates=elites
                candidates=list(dict.fromkeys(e for e in candidates if e not in expr))
                if mode=='count':candidates=candidates[:max(0,CAP-sum(used.values())-16)]
                if not candidates:break
                charge('corr',len(candidates))
                order=np.argsort(-corr(eval_exprs(candidates,train),resid),kind='stable')
                elites=([candidates[i] for i in order[:24]] if arm!='truncdict' else candidates)
                prior=expr
                for j in order[:8]:
                    q=prior+(candidates[j],)
                    charge('fit_validate',2)
                    wj=fit(train,tr,q)
                    loss=mse(eval_exprs(q,vt)@wj,vy)
                    if loss<best*.995:
                        expr,w,best=q,wj,loss
    except StopSearch:timed=True
    finally:
        if mode=='wall':signal.setitimer(signal.ITIMER_REAL,0)
    elapsed=time.perf_counter()-t0
    if mode=='wall':over=elapsed>WALL*1.10
    ti=time.perf_counter()
    pred=(1.+(T@train.T)/D)**2@fitted if fitted is not None else eval_exprs(expr,T)@w
    infer=time.perf_counter()-ti
    if arm=='poly2': sup=None
    else:sup=sorted(set().union(*(support(e) for e in expr)))
    return dict(mse=mse(pred,z),nmse=mse(pred,z)/float(np.var(z)),wall_ms=1000*elapsed,
      infer_ms=1000*infer,cost=None if arm=='poly2' else sum(used.values()),breakdown=used,
      fixed_implicit_width=((D+1)*(D+2)//2 if arm=='poly2' else None),timed=timed,overrun=over,
      expr=expr,support=sup,support_hit=(set(hidden).issubset(sup) if sup is not None else None),
      validation=best,elapsed_cap_ms=(WALL*1000 if mode=='wall' else None),
      score_cap=(CAP if mode=='count' else None))
def root(i):return int(hashlib.sha256(f'LEO-20261222-0951/A/dev/{i:02d}'.encode()).hexdigest()[:16],16)
def run():
    for line in (ROOT/'LOCK.sha256').read_text().splitlines():
        h,p=line.split();assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h
    for i in range(1,PAIRS+1):
      s=root(i)
      for D in DIMS:
        for condition in CASES:
          X,y,z,h=build_tape(s,D,condition)
          for mode in MODES:
            order=R(s+D*123+int(mode=='wall')+int(condition=='binary-parity')*103).permutation(ARMS)
            arms={arm:armfit(arm,mode,X[:128],y[:128],X[128:],z[128:],h,s+D*61) for arm in order}
            print(json.dumps(dict(pair=i,seed_hex=f'{s:016x}',d=D,case=condition,mode=mode,support=h,order=order.tolist(),arms=arms),allow_nan=False),flush=True)
def selfcheck():
    for d in DIMS:
      for case in CASES:
        X,y,z,h=build_tape(0,d,case)
        assert len(set(h))==3 and len(y)==384
        for arm in ARMS:
          r=armfit(arm,'count',X[:128],y[:128],X[128:],z[128:],h,55)
          assert r['cost'] is None or r['cost']<=CAP
    print('SELFTEST PASS')
if __name__=='__main__':
  if sys.argv[1:]==['--selfcheck']:selfcheck()
  else:
    assert not sys.argv[1:]
    run()
