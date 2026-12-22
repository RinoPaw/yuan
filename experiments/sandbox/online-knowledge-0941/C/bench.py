"""Offline C pilot. OPENBLAS_NUM_THREADS=1 python3 -B bench.py."""
import hashlib,json,itertools as it,sys,time
import numpy as np
from dataclasses import dataclass
import blocks,blocks_open,yuan_dyn,archived_web
from env_lab import eval_physics
I=tuple(('in',j) for j in range(3))
B=('bias',)
def m(*a):
    if len(a)==1:return a[0]
    return yuan_dyn.canon_mul(a[0],m(*a[1:]))
def t(a):return ('tanh',a)
def normalized(e):
    if e[0]=='mul': return m(normalized(e[1]),normalized(e[2]))
    if e[0]=='tanh':return t(normalized(e[1]))
    assert e[0] in {'in','bias'}
    return e
def legacy():
    mon=set(blocks_open.open_library({(1,),(2,),(1,1),(3,),(2,1),(1,1,1),(4,),(3,1),(2,2),(2,1,1)},3))
    assert mon==set(it.chain.from_iterable(blocks.degree(3,k) for k in range(1,5)))
    return {**{e:'L5 blocks.py:14-47 degree/bind + blocks_open.py:6-13' for e in mon},
            **{t(x):'yuan_dyn.py:385-387 raw tanh' for x in I},
            **{t(m(x,y)):'yuan_dyn.py:388-394 product then active tanh' for x,y in it.combinations_with_replacement(I,2)},
            **{m(t(x),y):'yuan_dyn.py:385-387,391-396 tanh then leaf extension' for x,y in it.product(I,repeat=2)}}
def grow():
    mon=set(I);active=set(I)
    for _ in range(3):
        active={m(e,x) for e in active for x in I}
        mon.update(active)
    return mon|{t(x) for x in I}|{t(m(x,y)) for x in I for y in I}|{m(t(x),y) for x in I for y in I}
def web_prior():
    a={0:B,1:I[0],2:I[1]}
    for j,p in archived_web.PARENTS.items():
        a[j]=t(a[p[0]]) if len(p)==1 else m(*[a[k] for k in p])
    return a
def phys(domain,X,suite):
    u,q,_=X.T
    if suite=='planted':return (-.25 if domain=='flow' else .45)*u*q
    raw=np.zeros((len(X),10)); raw[:,0]=u
    ctrl=raw.copy(); d=np.zeros_like(raw); mu=np.zeros_like(raw)
    if domain=='mud': raw[:,4]=q
    if domain=='headwind': raw[:,5]=q; d[:,5]=q
    if domain=='river':raw[:,2]=q
    if domain=='flow':raw[:,3]=q; raw[:,1]=u; ctrl[:,1]=u
    env='river' if domain=='flow' else domain
    return eval_physics(env,raw,d,mu)[1]-eval_physics(env,ctrl,np.zeros_like(d),mu)[1]
def draw(r,n):
    return np.column_stack([r.uniform(.15,.95,n),r.uniform(.05,.9,n),r.uniform(-1,1,n)])
def f(es,X):
    return yuan_dyn.eval_exprs(es,X,None,None)
def mse(p,y):return float(np.mean((p-y)**2))
@dataclass(frozen=True)
class Fit:
    ast:tuple
    w:tuple
    counts:tuple
    def predict(self,X):return f(self.ast,X)@self.w
    def record(self):
        return {'ast':self.ast,'w':self.w,'fit_count_and_candidate_rows':self.counts,
                'id':hashlib.sha256(repr((self.ast,self.w)).encode()).hexdigest()}
def fit_pool(X,y,pool):
    candidates=tuple(sorted(pool,key=repr));best=None
    for e in candidates:
        z=f((B,e),X)
        w=np.linalg.lstsq(z,y,rcond=None)[0]
        loss=mse(z@w,y)
        if best is None or loss<best[0]:best=(loss,(B,e),tuple(map(float,w)))
    return Fit(*best[1:],(len(candidates),len(candidates)*len(X)))
def quad(X,y):
    es=(B,)+tuple(sorted((*blocks.degree(3,1),*blocks.degree(3,2)),key=repr))
    z=f(es,X);w=np.linalg.lstsq(z,y,rcond=None)[0]
    return Fit(es,tuple(map(float,w)),(1,len(es)*len(X)))
def assess(model,px,py,qx,qy):
    pp=model.predict(px);yp=model.predict(qx)
    accept=bool(pp@py>0 and mse(pp,py)<=.9*mse(0.,py))
    return {'accept':accept,'probe_mse':mse(pp,py),'probe_zero_mse':mse(0.,py),
            'forced_mse':mse(yp,qy),'scored_mse':mse(yp if accept else 0.,qy),'probe_rows':len(py),'test_rows':len(qy)}
def one(i,suite,L,G):
    seed=int(hashlib.sha256(f'LEO-20261222-0941/C/dev/{i:02d}'.encode()).hexdigest()[:16],16)
    r=np.random.default_rng(seed)
    xa,xb,px,qx=(draw(r,k) for k in (48,48,12,96))
    ns=[r.normal(0,.01,k) for k in (48,48,12,12)]
    ya,yb=(phys(env,x,suite)+n for env,x,n in zip(('mud','headwind'),(xa,xb),ns))
    x=np.concatenate((xa,xb));y=np.concatenate((ya,yb))
    wall={}
    def timed(key,call):
        tick=time.perf_counter_ns(); out=call(); wall[key]=time.perf_counter_ns()-tick
        return out
    models={k:timed(k+'_source_fit_ns',job) for k,job in (
        ('reuse',lambda:fit_pool(x,y,G)),('legacy_frozen',lambda:fit_pool(x,y,L)),('quadratic_frozen',lambda:quad(x,y)))}
    source={d:fit_pool(xx,yy,G).record() for d,xx,yy in zip(('mud','headwind'),(xa,xb),(ya,yb))}
    result={};fits={k:v.record() for k,v in models.items()}
    for j,domain in enumerate(('river','flow')):
        py=phys(domain,px,suite)+ns[j+2];qy=phys(domain,qx,suite)
        fresh=timed('fresh_'+domain+'_fit_ns',lambda:fit_pool(px,py,L))
        result[domain]={k:timed(k+'_'+domain+'_assess_ns',lambda:assess(v,px,py,qx,qy)) for k,v in {**models,'fresh':fresh}.items()}
        fits['fresh_'+domain]=fresh.record()
    copy=fits['reuse']
    assert copy==models['reuse'].record()
    assert (copy['ast'],copy['w'])==(fits['legacy_frozen']['ast'],fits['legacy_frozen']['w'])
    expr=copy['ast'][1];eq=L.get(normalized(expr))
    re=result['river']['reuse'];fl=result['flow']['reuse']
    gain={k:re['scored_mse']<=.9*result['river'][k]['scored_mse'] for k in ('legacy_frozen','quadratic_frozen','fresh')}
    agree=all(z['ast']==copy['ast'] for z in source.values())
    return {'pair':i,'dev_seed':seed,'suite':suite,'fits':fits,'source_support_audit':source,
       'equivalence':eq,'same_source_expression':agree,'gain_at_least_10pct':gain,
       'reuse_target_reconstructions':0,'fresh_target_reconstructions':2,
       'native_label_cost_calls':0 if suite=='planted' else 2*(2*48+2*(12+96)),
       'passed_joint':bool(agree and re['accept'] and not fl['accept'] and all(gain.values()) and eq is None),
       'wall_clock_observational':wall,'metrics':result}
def selftest(L,G):
    assert L.keys()==G and len(L)==52,len(L)
    assert normalized(('mul',I[1],I[0]))==m(I[0],I[1])
    assert normalized(('mul',I[2],('mul',I[0],I[1])))==m(*I)
    assert all(e in L for j,e in web_prior().items() if j)
    X=np.array([[.5,.6,.2],[.78,.18,.7],[.4,.9,-.2],[.8,.3,.7]])
    expected=[.40*X[:,1]*X[:,0]**2,.55*X[:,1],.45*X[:,1]*X[:,0],-.25*X[:,1]*X[:,0]]
    for env,y in zip(('mud','headwind','river','flow'),expected):
        np.testing.assert_allclose(phys(env,X,'native'),y,atol=1e-14)
    p=Fit((B,m(I[0],I[1])),(0.,.45),(0,0));a=assess(p,X,p.predict(X),X,p.predict(X))
    b=assess(p,X,-p.predict(X),X,-p.predict(X))
    assert a['accept'] and not b['accept'] and p.w==(0.,.45)
    d=draw(np.random.default_rng(0),128);z=f(tuple(sorted(G,key=repr)),d);assert np.min(np.max(abs(z[:,:,None]-z[:,None,:])+np.eye(len(G))[None],axis=0))>1e-10
def main():
    L=legacy();G=grow();selftest(L,G)
    if '--selftest' in sys.argv:
        print('PASS prior exact coverage; web witnesses; native label; freeze; reject; numeric noncollision')
        return
    start=time.perf_counter()
    print(json.dumps({'audit_candidates':len(L),'web_witnesses':web_prior(),'suites':['native','planted']},sort_keys=True))
    for suite in ('native','planted'):
        for i in range(1,17):
            print(json.dumps(one(i,suite,L,G),sort_keys=True))
    print(f'run_elapsed_seconds={time.perf_counter()-start:.6f}',file=sys.stderr)
if __name__=='__main__':main()
