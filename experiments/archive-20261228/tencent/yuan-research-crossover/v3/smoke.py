"""冒烟测试：只跑 R1 和 R5，只跑 1 个种子（2000），验证五臂均能跑通。"""
import json, time
import numpy as np
from run_v3 import REGIMES, PHASE_LEN, eval_t, MODELS

SEEDS = [2000]


def run_one(name, D, rules, ret_idx, rev_idx):
    T = len(rules) * PHASE_LEN
    res = {}
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        Xs = rng.uniform(-1.0, 1.0, (T, 4, D))
        dists = rng.uniform(0.2, 1.4, (T, 4))
        noises = rng.normal(0.0, 0.035, (T, 4))
        coins = rng.random(T)
        rpicks = rng.integers(0, 4, T)
        for mname, factory in MODELS:
            m = factory(D)
            t0 = time.perf_counter()
            mses, rv12, p1 = [], [], []
            for step in range(T):
                pidx = step // PHASE_LEN
                rule = rules[pidx]
                X = Xs[step]
                truth = np.clip(eval_t(rule, X), -1, 1)
                pred = np.clip(m.predict(X), -1, 1)
                mse = float(np.mean((pred - truth) ** 2))
                mses.append(mse)
                pos = step % PHASE_LEN
                if pidx == rev_idx and pos < 12: rv12.append(mse)
                if pidx == 0 and pos >= 60: p1.append(mse)
                pick = int(rpicks[step]) if coins[step] < 0.18 else int(np.argmax(5 + 4 * pred - dists[step]))
                obs = float(np.clip(truth[pick] + noises[step, pick], -1, 1))
                m.observe(X[pick], obs)
            res[mname] = dict(all=float(np.mean(mses)), rev12=float(np.mean(rv12)) if rv12 else -1,
                              p1=float(np.mean(p1)), ms=(time.perf_counter() - t0) * 1000,
                              st=getattr(m, 'stats', None))
    return res


for name in ['R1_lowD_d1', 'R5_true_depth2']:
    print(f"\n=== SMOKE {name} ===", flush=True)
    r = run_one(name, *REGIMES[name])
    for k, v in r.items():
        print(f"{k:20s} all={v['all']:.4f} rev12={v['rev12']:.4f} p1={v['p1']:.3f} ms={v['ms']:.0f} st={v['st']}", flush=True)
print("\nSMOKE_OK")
