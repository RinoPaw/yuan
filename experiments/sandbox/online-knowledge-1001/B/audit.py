import hashlib, itertools, json, math, gzip
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
with gzip.open(P/'pairs.jsonl.gz','rt') as f: rows=list(map(json.loads,f))
s=json.loads((P/'summary.json').read_text())
assert [r['pair'] for r in rows]==list(range(1,33))
laws=['quadratic','cubic','smooth']
levels=[0.,.5,1.,1.5,2.]
reserves=[1.,1.5,4.]
models=['frozen','yuan','poly2']
n=0
for r in rows:
    seed=int.from_bytes(hashlib.sha256(('LEO-20261222-1001/B/prior-robustness/dev/%02d'%r['pair']).encode()).digest()[:8],'big')
    assert int(r['seed'],16)==seed and r['paid_n']==24 and r['paid_cost']==.72 and r['deploy_feedback']==0
    g=np.random.default_rng(seed)
    tape=[g.uniform(-1,1,(24,2)),g.normal(0,.06,24),g.uniform(-1,1,(96,2,2)),
          1.2+g.uniform(-.36,.26,(96,2)),g.uniform(-.9,.9,(96,2)),g.uniform(-1,1,(96,2))]
    digest=hashlib.sha256(json.dumps([a.tolist() for a in tape],separators=(',',':')).encode()).hexdigest()
    assert digest==r['tape_sha256'] and len(r['arms'])==45
    X, gross, shock=tape[2:5]
    a,b=X.transpose(2,0,1)
    for law,m,k,res in itertools.product(laws,levels,models,reserves):
        interaction={'quadratic':a*b,'cubic':a*b*b,'smooth':np.tanh(3*a*b)}[law]
        gain=gross-(1.2+.45*a+.25*b+.35*interaction)+shock
        arm=r['arms'][f'{law}/{m}/{k}']
        v=arm['reserves'][str(res)]
        assert 0<=arm['ops']<=40
        bal=res-.72
        actions=v['actions']
        assert 0<len(actions)<=96 and v['steps']==len(actions)
        assert v['risky']==len(actions)-actions.count('0')
        for i,action in enumerate(map(int,actions)):
            assert bal>0 and action in (0,1,2)
            bal+=.025 if action==0 else gain[i,action-1]
        assert math.isclose(bal-res,v['net'],abs_tol=1e-10)
        assert math.isclose(bal,v['terminal'],abs_tol=1e-10)
        assert v['death']==(bal<=0) and (v['death'] or len(actions)==96)
        n+=1
assert n==4320
print('AUDIT PASS 32 paired identities, exact exogenous tape SHA, 4320 paid/absorbing terminal endpoints')
for model in models[1:]:
    adj=end=0
    for c in s:
        law,res=c['law'],str(c['reserve'])
        def g(row,m):
            def net(k): return row['arms'][f'{law}/{m}/{k}']['reserves'][res]['net']
            return net(model)-net('frozen')
        for j,(h,i) in enumerate(zip(levels,[.5,1.,1.5,2.,2.])):
            if j==4: h=0.
            diff=[g(r,i)-g(r,h) for r in rows]
            mean=math.fsum(diff)/32
            pos=sum(x>1e-10 for x in diff)
            gate=mean>=.5 and pos>=24
            exp=c['gates'][model]['adjacent'][j] if j<4 else c['gates'][model]['endpoint']
            assert math.isclose(mean,exp['mean'],abs_tol=1e-10) and pos==exp['pos'] and gate==exp['passed']
            if j<4:adj+=gate
            else:end+=gate
    print(model,'audited adjacent',adj,'/36 endpoint',end,'/9')
