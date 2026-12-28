# 换季回来：p1 -> p3 -> p1，看第三次回到旧规则时会不会比新生更差
import json, numpy as np
from yuan_minimal_v2 import YuanMinimalV2

D, NOISE, EXPLORE, EVAL_N = 32, 0.035, 0.15, 512
f1 = lambda X: np.clip(X[:,1]*X[:,5] + 0.4*np.tanh(3.0*X[:,9]), -1, 1)
f3 = lambda X: np.clip(np.tanh(3.0*X[:,3]*X[:,11]*X[:,15]), -1, 1)
R = {'p1': f1, 'p3': f3}

def run(seed, seq):
    rng = np.random.default_rng(seed); ag = YuanMinimalV2(D)
    rng_e = np.random.default_rng(20261224)
    Xe = rng_e.uniform(-1,1,(EVAL_N,D)); y1, y3 = f1(Xe), f3(Xe)
    out=[]; t=0
    def snap(tag):
        p = np.clip(np.asarray(ag.predict(Xe)).ravel(),-1,1)
        out.append(dict(t=t, tag=tag,
                        m1=float(np.mean((p-y1)**2)), m3=float(np.mean((p-y3)**2)),
                        ne=int(len(ag.brain.exprs)), bank=int(len(ag.bank))))
    snap('init')
    for name,n in seq:
        rf=R[name]
        for _ in range(n):
            X=rng.uniform(-1,1,(4,D)); y=rf(X)
            p=np.clip(np.asarray(ag.predict(X)).ravel(),-1,1)
            dist=rng.uniform(0.2,1.4,4)
            pick=int(rng.integers(0,4)) if rng.random()<EXPLORE else int(np.argmax(5+4*p-dist))
            ag.observe(X[pick], float(np.clip(y[pick]+rng.normal(0,NOISE),-1,1)))
            t+=1
            if t%25==0: snap(name)
    return out

seq=[('p1',150),('p3',150),('p1',150)]
runs=[run(s,seq) for s in [9101,9102,9103,9104,9105]]
print(f"{'t':>4} {'phase':>5} | {'mse_p1':>9} {'mse_p3':>9} | {'n_expr':>6} {'bank':>4}")
print('-'*58)
for i in range(len(runs[0])):
    r=runs[0][i]
    med=lambda k: float(np.median([x[i][k] for x in runs]))
    print(f"{r['t']:>4} {r['tag']:>5} | {med('m1'):>9.5f} {med('m3'):>9.5f} | {int(med('ne')):>6} {int(med('bank')):>4}")
print()
init1=float(np.median([x[0]['m1'] for x in runs])); init3=float(np.median([x[0]['m3'] for x in runs]))
# 第一段末尾（t=150）与第三段末尾（t=450）
i150=max(i for i,x in enumerate(runs[0]) if x['t']==150)
i450=len(runs[0])-1
print(f"p1 初值(新生)={init1:.5f}")
print(f"p1 第一段末 t=150 : {float(np.median([x[i150]['m1'] for x in runs])):.5f}")
print(f"p1 回归后末 t={runs[0][i450]['t']} : {float(np.median([x[i450]['m1'] for x in runs])):.5f}")
print(f"p3 初值(新生)={init3:.5f}   p3 第二段末: {float(np.median([x[i150+6]['m3'] for x in runs])):.5f}")
print(f"bank 最大值: {max(x['bank'] for r in runs for x in r)}")
print('DONE_RET', flush=True)
