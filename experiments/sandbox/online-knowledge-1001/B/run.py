from pathlib import Path
import hashlib, itertools, json, math, sys, time
import numpy as np
from yuan_source import Learner
HERE=Path(__file__).resolve().parent
LAWS=('quadratic','cubic','smooth')
RES=(1.,1.5,4.)
SEV=(0.,.5,1.,1.5,2.)
METHODS=('yuan','poly2')
N=32
def real(X,l):
    x,z=X.T
    k={'quadratic':lambda:x*z,'cubic':lambda:x*z*z,'smooth':lambda:np.tanh(3*x*z)}[l]()
    return .45*x+.25*z+.35*k
def prior(X,l,m): return 1.2+(1-m)*real(X,l)
def quadratic(X):
    x,z=X.T
    return np.column_stack((1+0*x,x,z,x*x,x*z,z*z))
def fit(X,y,kind,learn):
    t=time.perf_counter()
    if not learn:
        return lambda v: np.zeros(len(v)),0,time.perf_counter()-t, []
    if kind=='yuan':
        m=Learner()
        journal=[ev for u,d in zip(X,y) if (ev:=m.observe(u,d)) is not None]
        ops=sum(len(e['candidates'])+sum(c['op'] in ('grow','prune','refit') for c in e['candidates'])+int(e['event']!='recall') for e in journal)
        from yuan_source import features
        return lambda v:m.model.predict(features(v)),ops,time.perf_counter()-t,journal
    w=None
    for j in (12,24):
        F=quadratic(X[max(0,j-36):j])
        w=np.linalg.solve(F.T@F+.04*np.eye(6),F.T@y[max(0,j-36):j])
    return lambda v:quadratic(v)@w,2,time.perf_counter()-t,[{'final_coefficients':w.tolist()}]
def play(cost,gross,real_gain,res):
    predicted=np.column_stack((np.full(len(gross),.025),gross-cost))
    moves=np.argmax(predicted,axis=1)
    reserve=res
    trace=[]
    for i,k in enumerate(moves):
        v=.025 if k==0 else real_gain[i,k-1]
        reserve+=v
        trace.append([int(k),float(v),float(reserve)])
        if reserve<=0:break
    return dict(net=float(reserve-(res+.72)),death=bool(reserve<=0),steps=len(trace), actions=''.join(str(a) for a,g,e in trace),risky=sum(a!=0 for a,g,e in trace),terminal=reserve)
def lock():
    for line in (HERE/'LOCK.sha256').read_text().splitlines():
        digest,p=line.split()
        assert hashlib.sha256((HERE/p).read_bytes()).hexdigest()==digest,p
def selfcheck():
    X=np.array([[1.,1.],[-1.,1.]])
    np.testing.assert_allclose(real(X,'quadratic'),[1.05,-.55])
    for l in LAWS:
        np.testing.assert_allclose(prior(X,l,0)+prior(X,l,2),[2.4,2.4])
    z=play(np.zeros((3,2)),np.ones((3,2)),np.full((3,2),-2.),.28)
    assert z['steps']==1 and z['death'] and abs(z['net']+2.72)<1e-9
    print('SELF_CHECK PASS prior symmetry, absorbing ruin, signed endpoint',file=sys.stderr)
def run(i):
    seed=int.from_bytes(hashlib.sha256(f'LEO-20261222-1001/B/prior-robustness/dev/{i:02d}'.encode()).digest()[:8],'big')
    g=np.random.default_rng(seed)
    X=g.uniform(-1,1,(24,2)); noise=g.normal(0,.06,24)
    A=g.uniform(-1,1,(96,2,2)); T=A.reshape(-1,2)
    gross=1.2+g.uniform(-.36,.26,(96,2)); shock=g.uniform(-.9,.9,(96,2))
    Q=g.uniform(-1,1,(96,2))
    tape=[v.tolist() for v in (X,noise,A,gross,shock,Q)]
    d=hashlib.sha256(json.dumps(tape,separators=(',',':')).encode()).hexdigest()
    out={}
    for l,m,n in itertools.product(LAWS,SEV,('frozen',*METHODS)):
        y=1.2+real(X,l)+noise
        pred,ops,t,journal=fit(X,y-prior(X,l,m),n,n!='frozen')
        assert ops<=40
        C=(prior(T,l,m)+pred(T)).reshape(96,2)
        actual=(1.2+real(T,l)).reshape(96,2)
        mse=np.mean((prior(Q,l,m)+pred(Q)-1.2-real(Q,l))**2)
        out[f'{l}/{m}/{n}']=dict(mse=float(mse),ops=ops,ms=1000*t,
           reserves={str(r):play(C,gross,gross-actual+shock,r-.72) for r in RES})
    return dict(pair=i,seed=f'{seed:016x}',tape_sha256=d,paid_n=24,paid_cost=.72,deploy_feedback=0,arms=out)
def summarize(rows):
    ans=[]
    for l,r in itertools.product(LAWS,RES):
        v=lambda m,n,field: np.array([a['arms'][f'{l}/{m}/{n}']['reserves'][str(r)][field] for a in rows])
        a={}
        for n in ('frozen',*METHODS):
            a[n]=[dict(m=m,net=float(v(m,n,'net').mean()),ruin=int(v(m,n,'death').sum()),
                       risky=float(v(m,n,'risky').mean()),gain=float((v(m,n,'net')-v(m,'frozen','net')).mean()),
                       vs_correct=float((v(m,n,'net')-v(0.,'frozen','net')).mean()),
                       fit_ops=float(np.mean([root['arms'][f'{l}/{m}/{n}']['ops'] for root in rows])),
                       fit_ms=float(np.median([root['arms'][f'{l}/{m}/{n}']['ms'] for root in rows])),
                       ) for m in SEV]
        def compare(v):
            return dict(mean=float(v.mean()),pos=int(sum(v>1e-10)),ties=int(sum(abs(v)<=1e-10)),
                        passed=bool(v.mean()>=.5 and sum(v>1e-10)>=24))
        gates={}
        for n in METHODS:
            gain=lambda m:v(m,n,'net')-v(m,'frozen','net')
            gates[n]=dict(adjacent=[compare(gain(j)-gain(h)) for h,j in zip(SEV,SEV[1:])],
                          endpoint=compare(gain(2.)-gain(0.)))
        diffs=[v(m,'poly2','net')-v(m,'yuan','net') for m in SEV]
        a['poly_minus_yuan']=[dict(net=float(d.mean()),wins=int(sum(d>1e-10)),
                                  death_diff=int(v(m,'poly2','death').sum()-v(m,'yuan','death').sum())) for m,d in zip(SEV,diffs)]
        ans.append(dict(law=l,reserve=r,arms=a,gates=gates,
           wrong_frozen_cost=compare(v(0.,'frozen','net')-v(2.,'frozen','net'))))
    return ans
def main():
    lock();selfcheck()
    if sys.argv[1:]==['--selfcheck']: return
    assert not sys.argv[1:]
    rows=[]
    with (HERE/'pairs.jsonl').open('x') as f:
        for i in range(1,N+1):
            a=run(i);rows.append(a);f.write(json.dumps(a,separators=(',',':'),allow_nan=False)+'\n')
    s=summarize(rows)
    with (HERE/'summary.json').open('x') as f: json.dump(s,f,indent=2,allow_nan=False);f.write('\n')
    for n in METHODS:
        print(n,'adjacent',sum(sum(t['passed'] for t in g['gates'][n]['adjacent']) for g in s),'/36',
              'endpoint',sum(g['gates'][n]['endpoint']['passed'] for g in s),'/9')
    print('rows',len(rows),'deployment_endpoints',len(rows)*len(LAWS)*len(RES)*len(SEV)*3)
if __name__=='__main__':main()
