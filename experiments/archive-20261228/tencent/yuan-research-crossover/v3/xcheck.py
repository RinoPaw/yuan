"""验证 v2 mode='hard' 是否逐位复现 v1。若不一致，说明重构改了行为。"""
import numpy as np
from run_v3 import REGIMES, PHASE_LEN, eval_t
from yuan_minimal import YuanMinimal
from yuan_minimal_v2 import YuanMinimalV2

bad = 0
for name in ['R1_lowD_d1', 'R2_highD_d1', 'R4_highD_d2_org', 'R5_true_depth2']:
    D, rules, ri, vi = REGIMES[name]
    T = len(rules) * PHASE_LEN
    for seed in (2000, 2001):
        rng = np.random.default_rng(seed)
        Xs = rng.uniform(-1, 1, (T, 4, D)); dists = rng.uniform(.2, 1.4, (T, 4))
        noises = rng.normal(0, .035, (T, 4)); coins = rng.random(T); rp = rng.integers(0, 4, T)
        a = YuanMinimal(D)
        b = YuanMinimalV2(D, mode='hard')
        for step in range(T):
            pidx = step // PHASE_LEN; rule = rules[pidx]; X = Xs[step]
            truth = np.clip(eval_t(rule, X), -1, 1)
            pa = np.clip(a.predict(X), -1, 1); pb = np.clip(b.predict(X), -1, 1)
            if not np.allclose(pa, pb, atol=0, rtol=0):
                print(f"DIFF pred {name} seed{seed} step{step}: {pa} vs {pb}"); bad += 1; break
            pick = int(rp[step]) if coins[step] < .18 else int(np.argmax(5 + 4 * pa - dists[step]))
            obs = float(np.clip(truth[pick] + noises[step, pick], -1, 1))
            a.observe(X[pick], obs); b.observe(X[pick], obs)
        else:
            print(f"OK  {name} seed{seed}  stats v1={a.stats} v2={ {k:v for k,v in b.stats.items() if v} }")
print("BAD =", bad)
