import json, time
import numpy as np
from models_v2 import OnlineMLPMem
from yuan_minimal_v2 import YuanMinimalV2, DictOnlineBaseline

PHASE_LEN = 120
RULES = ['p1_mul2', 'p2_mix', 'p3_deep3']

def eval_rule(rule, X):
    if rule == 'p1_mul2':  return X[:, 1] * X[:, 5]
    if rule == 'p2_mix':   return 0.65 * (X[:, 2] * X[:, 8]) + 0.55 * np.tanh(3.0 * X[:, 14])
    if rule == 'p3_deep3': return np.tanh(3.0 * X[:, 3] * X[:, 11] * X[:, 15])
    raise ValueError(rule)

def run_one(m, D, seed):
    T = len(RULES) * PHASE_LEN
    rng = np.random.default_rng(seed)
    X_core = rng.uniform(-1.0, 1.0, (T, 4, 16))
    dists = rng.uniform(0.2, 1.4, (T, 4))
    noises = rng.normal(0.0, 0.035, (T, 4))
    coins = rng.random(T); rpicks = rng.integers(0, 4, T)
    if D > 16:
        X_extra = np.random.default_rng(seed + 99999).uniform(-1.0, 1.0, (T, 4, D - 16))
        Xs = np.concatenate([X_core, X_extra], axis=2)
    else:
        Xs = X_core
    t0 = time.perf_counter()
    mses, p1, p2, p3, nets = [], [], [], [], []
    for step in range(T):
        pidx = step // PHASE_LEN; rule = RULES[pidx]; X = Xs[step]
        truth = np.clip(eval_rule(rule, X), -1.0, 1.0)
        pred = np.clip(m.predict(X), -1.0, 1.0)
        mse = float(np.mean((pred - truth) ** 2))
        mses.append(mse); pos = step % PHASE_LEN
        if pidx == 0 and pos >= 60: p1.append(mse)
        if pidx == 1 and pos >= 60: p2.append(mse)
        if pidx == 2 and pos >= 60: p3.append(mse)
        pick = int(rpicks[step]) if coins[step] < 0.18 else int(np.argmax(5.0 + 4.0 * pred - dists[step]))
        obs = float(np.clip(truth[pick] + noises[step, pick], -1.0, 1.0))
        nets.append(float(5.0 + 4.0 * obs - dists[step, pick]))
        m.observe(X[pick], obs)
    return {
        's': time.perf_counter() - t0, 'all': float(np.mean(mses)),
        'p1': float(np.mean(p1)), 'p2': float(np.mean(p2)), 'p3': float(np.mean(p3)),
        'net': float(np.mean(nets)), 'ev': int(getattr(m, 'cand_evals', 0)),
        'lib': len(m.lib) if hasattr(m, 'lib') else 0,
    }

def bench_model(tag, factory, D, seeds):
    res = [run_one(factory(D, s), D, s) for s in seeds]
    avg = {k: float(np.mean([r[k] for r in res])) for k in ['s','all','p1','p2','p3','net','ev','lib']}
    avg['n_seeds'] = len(seeds)
    h1, h2, h3 = sum(r['p1']<0.02 for r in res), sum(r['p2']<0.02 for r in res), sum(r['p3']<0.02 for r in res)
    avg['hits'] = [h1, h2, h3]
    print(f"D={D:4d} | {tag:15s} (n={len(seeds)}) | {avg['s']:6.3f}s | All={avg['all']:.4f} | P1/P2/P3={avg['p1']:.3f}/{avg['p2']:.3f}/{avg['p3']:.3f} ({h1}/{h2}/{h3}) | Net={avg['net']:.3f} | ev={avg['ev']:7.0f}", flush=True)
    return avg

if __name__ == '__main__':
    print("=== Data-Scale (Dimension D) Benchmark at FIXED T=360 steps ===", flush=True)
    out = {'yuan': {}, 'mlp': {}, 'd1': {}, 'd2': {}}
    for D in [16, 32, 64, 128, 256, 512, 1024]:
        seeds = list(range(5000, 5004)) if D <= 256 else list(range(5000, 5002))
        out['yuan'][str(D)] = bench_model('Yuan-Minimal-v2', lambda d, s: YuanMinimalV2(d), D, seeds)
    print("\n--- OnlineMLP+Mem (same fixed T=360) ---", flush=True)
    for D in [16, 32, 64, 128, 256, 512, 1024]:
        seeds = list(range(5000, 5004)) if D <= 256 else list(range(5000, 5002))
        out['mlp'][str(D)] = bench_model('OnlineMLP+Mem', lambda d, s: OnlineMLPMem(d, H=32, lr=0.03, epochs=35, seed=s), D, seeds)
    print("\n--- Dict-D1-Online (O(D^2)) ---", flush=True)
    for D in [16, 32, 64, 128, 256]:
        seeds = list(range(5000, 5004)) if D <= 64 else list(range(5000, 5002)) if D == 128 else [5000]
        out['d1'][str(D)] = bench_model('Dict-D1-Online', lambda d, s: DictOnlineBaseline(d, depth=1), D, seeds)
    print("\n--- Dict-D2-Online (O(D^3)) ---", flush=True)
    for D in [16, 32, 64]:
        seeds = list(range(5000, 5004)) if D <= 32 else [5000]
        out['d2'][str(D)] = bench_model('Dict-D2-Online', lambda d, s: DictOnlineBaseline(d, depth=2), D, seeds)
    with open('/home/ubuntu/yuan-research-crossover/results_dim_scale.json', 'w') as f:
        json.dump(out, f, indent=2)
    print("DONE_DIM_SCALE", flush=True)
