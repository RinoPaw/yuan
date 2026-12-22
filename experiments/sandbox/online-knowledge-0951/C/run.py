import hashlib,gzip,json,time,sys,os
from pathlib import Path
import numpy as np
from blocks import Builder,design,degree,factors,product
from yuan_dyn import eval_exprs

N=16
ROOT=Path(__file__).resolve().parent
ARMS=('frozen_product','generic_symbolic','cold_dictionary','source_refit')
TASKS=('compatible','reverse','alternate_sum')
GRAMMAR=tuple(sorted({p for d in range(1,5) for p in degree(8,d)}))
LOOKUP=set(GRAMMAR)
def digest(s):return hashlib.sha256(s).hexdigest()
def elapsed(t):return (time.perf_counter_ns()-t)/1e6
def sq(x):return float(np.mean(x*x))
def lifted(e,k):return () if e[0]=='bias' else tuple(i+k for i in factors(e))
def evaluate_term(e,x):return np.prod(x[:,e],axis=1) if e else np.ones(len(x))

def source(rng,off):
    x=rng.uniform(-1,1,(48,4))
    relevant=tuple(sorted(int(i) for i in rng.choice(4,2,replace=False)))
    gain=float(rng.choice([-1,1])*rng.uniform(.75,1.45))
    y=gain*np.prod(x[:,relevant],axis=1)+rng.normal(0,.005,len(x))
    t=time.perf_counter_ns()
    b=Builder(4,every=6,depth=1)
    for a,z in zip(x,y):b.observe(a,z)
    local=[tuple(factors(e)) for e in b.g if e[0]!='bias']
    pad=np.zeros((len(x),8))
    pad[:,off:off+4]=x
    return dict(offset=off,x=pad.tolist(),y=y.tolist(),truth_factors=[i+off for i in relevant],
        truth_gain=gain,ast=b.g,weights=b.w.tolist(),source_recovery=local==[relevant],
        candidate_scores=b.evals,source_ms=elapsed(t),trace=b.trace),b

def fit(D,y):
    K=D.T@D + .0001*np.eye(D.shape[1]); return np.linalg.solve(K,D.T@y)

def assess(pred,y,a,cache):
    probe, test=pred[:12], pred[12:]
    zero_probe, zero_test=sq(y[:12]),sq(y[12:])
    error_probe,error_test=sq(probe-y[:12]),sq(test-y[12:])
    accepted=error_probe<=.25*zero_probe
    return dict(accepted=accepted,sound=accepted and error_test<=.25*zero_test,mse_probe=error_probe,
        mse_test_raw=error_test,mse_test_fallback=error_test if accepted else zero_test,
        null_mse_probe=zero_probe,null_mse_test=zero_test,prediction=pred.tolist(),**cache)

def runpair(i):
    seed=digest(f'LEO-20261222-0951/C/composition/dev/{i:02d}'.encode())[:16]
    r=np.random.default_rng(int(seed,16))
    a,ma=source(r,0);b,mb=source(r,4)
    X=r.uniform(-1,1,(108,8)); noise=r.normal(0,.005,len(X))
    true_a=a['truth_gain']*evaluate_term(tuple(a['truth_factors']),X)
    true_b=b['truth_gain']*evaluate_term(tuple(b['truth_factors']),X)
    ys={'compatible':true_a*true_b+noise,'reverse':-true_a*true_b+noise,'alternate_sum':true_a+true_b+noise}
    # Time each candidate construction; shared source fitting costs are separately preserved.
    t=time.perf_counter_ns()
    component_a=design(ma.g,X[:,:4])@ma.w
    component_b=design(mb.g,X[:,4:])@mb.w
    frozen=component_a*component_b
    time_frozen=elapsed(t)
    t=time.perf_counter_ns()
    terms={}
    for ga,wa in zip(ma.g,ma.w):
        for gb,wb in zip(mb.g,mb.w):
            key=tuple(sorted(lifted(ga,0)+lifted(gb,4)))
            if key:assert product(key) in LOOKUP
            terms[key]=terms.get(key,0.)+float(wa*wb)
    generic=sum(v*evaluate_term(k,X) for k,v in sorted(terms.items()))
    time_generic=elapsed(t)
    t=time.perf_counter_ns()
    ids=r.permutation(len(GRAMMAR))[:64]
    cold_candidates=[GRAMMAR[j] for j in ids]
    Z=eval_exprs(cold_candidates,X,None,None)
    dictionary_build_ms=elapsed(t)
    design_refit=np.column_stack((np.ones(len(X)),component_a,component_b,frozen))
    rows={}
    for name in TASKS:
        y=ys[name]
        t=time.perf_counter_ns()
        best=None
        for j in range(len(ids)):
            z=np.column_stack((np.ones(len(X)),Z[:,j]))
            w=fit(z[:12],y[:12])
            out=z@w;score=sq(out[:12]-y[:12])
            if best is None or score<best[0]:best=(score,j,w,out)
        cold_ms=elapsed(t)
        t=time.perf_counter_ns()
        wr=fit(design_refit[:12],y[:12]);pr=design_refit@wr
        refit_ms=elapsed(t)
        ar={}
        ar[ARMS[0]]=assess(frozen,y,ARMS[0],dict(semantic_models=1,target_fits=0,derived_columns=1,target_build_ms=time_frozen,fit_ms=0,weights_frozen=True))
        ar[ARMS[1]]=assess(generic,y,ARMS[1],dict(semantic_models=1,target_fits=0,derived_columns=len(terms),target_build_ms=time_generic,fit_ms=0,weights_frozen=True))
        ar[ARMS[2]]=assess(best[3],y,ARMS[2],dict(semantic_models=64,target_fits=64,derived_columns=64,target_build_ms=dictionary_build_ms,fit_ms=cold_ms,weights=best[2].tolist(),selected=cold_candidates[best[1]]))
        ar[ARMS[3]]=assess(pr,y,ARMS[3],dict(semantic_models=1,target_fits=1,derived_columns=4,target_build_ms=time_frozen,fit_ms=refit_ms,weights=wr.tolist()))
        rows[name]=dict(labels=y.tolist(),arms=ar)
    raw=rows['compatible']['arms']
    f=raw[ARMS[0]]['mse_test_raw']
    e=[raw[n]['mse_test_raw'] for n in (ARMS[1],ARMS[3])]
    mx=float(np.max(np.abs(frozen-generic)))
    gate=raw[ARMS[0]]['sound'] and all(not rows[n]['arms'][ARMS[0]]['accepted'] for n in TASKS[1:]) and all(f<=.90*k and f<k for k in e)
    return dict(pair=i,seed_hex=seed,source=[a,b],x=X.tolist(),probe_n=12,holdout_n=96,
        grammar_n=len(GRAMMAR),dictionary_indices=ids.tolist(),
        expansion=[(k,v) for k,v in sorted(terms.items())],max_generic_difference=mx,joint_h1=gate,rows=rows)

def selftest():
    pred=np.linspace(-.9,.9,108)
    assert assess(pred,pred,'x',{})['sound']
    assert not assess(pred,-pred,'x',{})['accepted']
    X=np.arange(24,dtype=float).reshape(3,8)*.1
    p=(2+X[:,0]*X[:,1])*(3-X[:,4]*X[:,5])
    q=6+3*evaluate_term((0,1),X)-2*evaluate_term((4,5),X)-evaluate_term((0,1,4,5),X)
    assert np.max(np.abs(p-q))<1e-12
    assert product((0,1,4,5)) in LOOKUP
    print('SELFTEST PASS freeze/probe, same-X reversal, old grammar product expansion',file=sys.stderr)
def main():
    selftest()
    if sys.argv[1:]==['--selftest']:return
    assert sys.argv[1:]==[]
    for row in (ROOT/'LOCK.sha256').read_text().splitlines():
        h,p=row.split();assert digest((ROOT/p).read_bytes())==h,p
    dest=ROOT/'pairs.jsonl.gz'
    rows=[]
    with dest.open('xb') as raw:
        with gzip.GzipFile(filename='',fileobj=raw,mtime=0,mode='wb') as g:
            for i in range(1,N+1):
                v=runpair(i);rows.append(v);g.write((json.dumps(v,allow_nan=False)+'\n').encode())
                m=v['rows']['compatible']['arms']
                print(f"PAIR {i:02d} source={[x['source_recovery'] for x in v['source']]} mse={[m[a]['mse_test_raw'] for a in ARMS]} delta={v['max_generic_difference']} h1={v['joint_h1']}",flush=True)
    report=dict(pairs=N,joint_h1=sum(r['joint_h1'] for r in rows),
        exact_reproduction=sum(r['max_generic_difference']<=1e-11 for r in rows),
        max_delta=max(r['max_generic_difference'] for r in rows),
        both_sources=sum(all(m['source_recovery'] for m in r['source']) for r in rows),
        medians={t:{a:float(np.median([r['rows'][t]['arms'][a]['mse_test_raw'] for r in rows])) for a in ARMS} for t in TASKS},
        were_accepted={t:{a:sum(r['rows'][t]['arms'][a]['accepted'] for r in rows) for a in ARMS} for t in TASKS},
        compatible_sound={a:sum(r['rows']['compatible']['arms'][a]['sound'] for r in rows) for a in ARMS},
        grammar_n=len(GRAMMAR))
    print(json.dumps(report,sort_keys=True))
    (ROOT/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
