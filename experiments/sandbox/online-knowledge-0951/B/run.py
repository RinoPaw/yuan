from pathlib import Path
import hashlib, itertools, json, math, sys, time
import numpy as np
from yuan_source import Learner
HERE=Path(__file__).resolve().parent
PRIORS=('correct','neutral','reversed')
RES=(1.5,4.)
def real(X):
    x,z=X.T
    return .45*x+.25*z+.35*x*z
def prior(X,i): return 1.2+(1-i)*real(X)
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
    return dict(net=float(reserve-(res+.72)),death=bool(reserve<=0),steps=len(trace), trace=trace)
def selfcheck():
    x=np.array([[1.,1.],[-1.,1.]])
    np.testing.assert_allclose(real(x),[1.05,-.55])
    np.testing.assert_allclose(prior(x,0)+prior(x,2),[2.4,2.4])
    c=np.zeros((3,2)); g=np.ones((3,2)); r=-2*g
    a=play(c,g,r,.78)
    assert a['steps']==1 and a['death'] and abs(a['net']+2.72)<1e-12
    for k in ('yuan','poly2'):
        prediction,n,_,journal=fit(np.array(x.tolist()*12),np.zeros(24),k,True)
        np.testing.assert_allclose(prediction(x),0)
        assert 0<n<=40
    print('SELF_CHECK PASS: absorbing ruin, signed terminal balance, prior symmetry, residual fits',file=sys.stderr)
def lock():
    for line in (HERE/'LOCK.sha256').read_text().splitlines():
        digest,p=line.split()
        assert hashlib.sha256((HERE/p).read_bytes()).hexdigest()==digest,p
def tape(i):
    seed=int.from_bytes(hashlib.sha256(f'LEO-20261222-0951/B/dev/{i:02d}'.encode()).digest()[:8],'big')
    g=np.random.default_rng(seed)
    X=g.uniform(-1,1,(24,2)); y=1.2+real(X)+g.normal(0,.06,24)
    A=g.uniform(-1,1,(96,2,2)); gross=1.2+g.uniform(-.36,.26,(96,2))
    shock=g.uniform(-.9,.9,(96,2)); Q=g.uniform(-1,1,(96,2)); T=A.reshape(-1,2)
    tape=list(x.tolist() for x in (X,y,A,gross,shock,Q))
    digest=hashlib.sha256(json.dumps(tape,separators=(',',':')).encode()).hexdigest()
    trials={}
    for k,p,on in itertools.product(('yuan','poly2'),range(3),(0,1)):
        pred,ops,elapsed,journal=fit(X,y-prior(X,p),k,on)
        assert ops<=40
        costs=(prior(T,p)+pred(T)).reshape(96,2)
        mse=np.mean((prior(Q,p)+pred(Q)-1.2-real(Q))**2)
        trial={str(res):play(costs,gross,gross-(1.2+real(T)).reshape(96,2)+shock,res-.72) for res in RES}
        trials[f'{k}/{PRIORS[p]}/{on}']=dict(mse=float(mse),ops=ops,elapsed=elapsed,survey_n=24,survey_cost=.72,fit_journal=journal,reserves=trial)
    return dict(pair=i,dev_seed=f'{seed:016x}',tape_sha256=digest,tape=tape,trials=trials)
def ci(v):
    m=float(np.mean(v)); d=1.695518782*np.std(v,ddof=1)/math.sqrt(len(v))
    return dict(mean=m,ci90=[m-float(d),m+float(d)],positive=int(np.sum(v>1e-12)),nonpositive=int(np.sum(v<=1e-12)))
def assess(rows):
    summary={}; h1=[];h3=[]
    for reserve in map(str,RES):
        stats={};g={}
        for k,p,on in itertools.product(('yuan','poly2'),PRIORS,(0,1)):
            arm=f'{k}/{p}/{on}'
            r=[v['trials'][arm] for v in rows]
            stats[arm]=dict(net=np.mean([t['reserves'][reserve]['net'] for t in r]),ruin=sum(t['reserves'][reserve]['death'] for t in r),probe_mse=np.mean([t['mse'] for t in r]),mean_ops=np.mean([t['ops'] for t in r]),mean_fit_ms=1000*np.mean([t['elapsed'] for t in r]))
        def metric(k,p,on,field):
            return np.array([float(v['trials'][f'{k}/{p}/{on}']['reserves'][reserve][field]) for v in rows])
        for k,p in itertools.product(('yuan','poly2'),PRIORS):
            g[k,p]=metric(k,p,1,'net')-metric(k,p,0,'net')
        contrasts={ 'wrong_minus_neutral_gain':ci(g['yuan','reversed']-g['yuan','neutral']),
            'neutral_minus_correct_gain':ci(g['yuan','neutral']-g['yuan','correct']),
            'correct_minus_wrong_frozen':ci(metric('yuan','correct',0,'net')-metric('yuan','reversed',0,'net')) }
        for v in contrasts.values(): h1.append(v['mean']>=.5 and v['positive']>=24)
        eq={}
        for p in PRIORS:
            c=ci(g['yuan',p]-g['poly2',p]); d=ci(metric('yuan',p,1,'death')-metric('poly2',p,1,'death'))
            eq[p]=dict(gain=c,ruin=d)
            h3.extend(max(map(abs,v['ci90']))<=limit for v,limit in ((c,1.),(d,.15)))
        summary[reserve]=dict(arms=stats,gains={'/'.join(key):ci(v) for key,v in g.items()},h1_contrasts=contrasts,h3_equivalence=eq)
    return dict(pairs=len(rows),h1=all(h1),h1_passed=sum(h1),h3_equivalent=all(h3),h3_passed=sum(h3),results=summary)
def main():
    selfcheck()
    if '--selfcheck' in sys.argv: return
    lock()
    rows=[tape(i) for i in range(1,33)]
    with (HERE/'pairs.jsonl').open('x') as f:
        for r in rows: f.write(json.dumps(r,allow_nan=False,separators=(',',':'))+'\n')
    result=assess(rows)
    with (HERE/'summary.json').open('x') as f: json.dump(result,f,indent=2,allow_nan=False);f.write('\n')
    print('RESULT',f"pairs={result['pairs']} H1={result['h1']} ({result['h1_passed']}/6) H3={result['h3_equivalent']} ({result['h3_passed']}/12)")
if __name__=='__main__':main()
