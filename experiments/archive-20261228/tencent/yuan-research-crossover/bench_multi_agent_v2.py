import time, tracemalloc
import numpy as np
from yuan_minimal_v2 import YuanMinimalV2

def eval_rule(rule, X):
    if rule == 'p1': return X[:, 1] * X[:, 5]
    if rule == 'p3': return np.tanh(3.0 * X[:, 3] * X[:, 11] * X[:, 15])
    raise ValueError(rule)

def bench_pop(D, n_agents, steps=240, seed=6000):
    rng = np.random.default_rng(seed)
    agents = [YuanMinimalV2(D) for _ in range(n_agents)]
    for i, ag in enumerate(agents): ag.steps_since_check = i % ag.check_every
    rules = ['p1', 'p3']
    tracemalloc.start(); m0 = tracemalloc.get_traced_memory()[0]
    tick_ms, divs = [], {}
    t0 = time.perf_counter()
    for step in range(steps):
        rule = rules[(step // 120) % 2]; ts = time.perf_counter()
        X_all = rng.uniform(-1.0, 1.0, (n_agents, 4, D))
        dists = rng.uniform(0.2, 1.4, (n_agents, 4))
        for i, ag in enumerate(agents):
            X = X_all[i]; truth = np.clip(eval_rule(rule, X), -1, 1)
            pred = np.clip(ag.predict(X), -1, 1)
            pick = int(rng.integers(0, 4)) if rng.random() < 0.18 else int(np.argmax(5 + 4*pred - dists[i]))
            ag.observe(X[pick], float(np.clip(truth[pick] + rng.normal(0, 0.035), -1, 1)))
        tick_ms.append((time.perf_counter() - ts) * 1000.0)
        if step in (155, 239):
            Xt = rng.uniform(-1.0, 1.0, (50, D))
            preds = np.array([np.clip(ag.predict(Xt), -1, 1) for ag in agents])
            ef, af, hf = (preds > 0.15).mean(0), (preds < -0.15).mean(0), (preds < 0.05).mean(0)
            op, sp = float(((ef >= 0.15) & (af >= 0.15)).mean()), float(((ef >= 0.2) & (hf >= 0.2)).mean())
            mses = np.mean((preds - np.clip(eval_rule(rule, Xt), -1, 1)[None, :])**2, axis=1)
            divs[step] = (len(set(ag.brain.exprs for ag in agents)), sp, op, float(mses.min()), float(np.median(mses)), float(mses.max()))
    dt = time.perf_counter() - t0; mc, mp = tracemalloc.get_traced_memory(); tracemalloc.stop()
    print(f"D={D:2d} N={n_agents:2d} | {dt:5.2f}s | tick mean={np.mean(tick_ms):5.1f}ms p50={np.percentile(tick_ms,50):5.1f}ms p95={np.percentile(tick_ms,95):5.1f}ms | RAM={(mc-m0)/1e6:.2f}MB (peak {(mp-m0)/1e6:.2f}MB)", flush=True)
    for k, lb in [(155, 'P3_mid(t+35)'), (239, 'P3_end(t+120)')]:
        u, sp, op, mn, md, mx = divs[k]
        print(f"   {lb}: uniq={u:2d}/{n_agents}, eat_vs_hesit={sp*100:4.1f}%, eat_vs_avoid={op*100:4.1f}%, MSE={mn:.4f}/{md:.4f}/{mx:.4f}", flush=True)

def bench_mem(D=64, n_agents=20, steps=1000, seed=7000):
    rng = np.random.default_rng(seed)
    agents = [YuanMinimalV2(D) for _ in range(n_agents)]
    for i, ag in enumerate(agents): ag.steps_since_check = i % ag.check_every
    rules = ['p1', 'p3']
    tracemalloc.start(); snaps = {}; t0 = time.perf_counter()
    for step in range(steps):
        rule = rules[(step // 120) % 2]
        X_all = rng.uniform(-1.0, 1.0, (n_agents, 4, D))
        for i, ag in enumerate(agents):
            X = X_all[i]; truth = np.clip(eval_rule(rule, X), -1, 1)
            pred = np.clip(ag.predict(X), -1, 1)
            pick = int(rng.integers(0, 4)) if rng.random() < 0.18 else int(np.argmax(pred))
            ag.observe(X[pick], float(np.clip(truth[pick] + rng.normal(0, 0.035), -1, 1)))
        if step + 1 in (200, 500, 1000):
            cur, pk = tracemalloc.get_traced_memory()
            snaps[step + 1] = (round(cur / 1e6, 2), round(pk / 1e6, 2))
    dt = time.perf_counter() - t0; tracemalloc.stop()
    print(f"\n=== Long-run Memory Stability (D={D}, N={n_agents}, 1000 steps, {dt:.2f}s) ===", flush=True)
    for k, (c, p) in snaps.items(): print(f"   step {k:4d}: current={c:.2f}MB, peak={p:.2f}MB", flush=True)

if __name__ == '__main__':
    print("=== Multi-Agent Staggered Concurrency Benchmark (Python 1-core, rino-tx) ===", flush=True)
    for D in [32, 64]:
        for N in [10, 30, 50]:
            bench_pop(D, N, steps=240, seed=6000 + D + N)
    bench_mem(D=64, n_agents=20, steps=1000)
    print("DONE_MULTI", flush=True)
