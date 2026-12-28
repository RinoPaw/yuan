import time, tracemalloc
import numpy as np
from yuan_minimal_v2 import YuanMinimalV2, DictOnlineBaseline

def eval_rule(rule, X):
    if rule == 'p1': return X[:, 1] * X[:, 5]
    if rule == 'p2': return 0.65 * (X[:, 2] * X[:, 8]) + 0.55 * np.tanh(3.0 * X[:, 14])
    if rule == 'p3': return np.tanh(3.0 * X[:, 3] * X[:, 11] * X[:, 15])
    raise ValueError(rule)

def bench_population(D, n_agents, steps=240, seed=6000):
    rng = np.random.default_rng(seed)
    agents = [YuanMinimalV2(D) for _ in range(n_agents)]
    # Stagger check_every phase offsets? Keep identical default to measure true worst-case & average
    rules = ['p1', 'p3']  # 120 steps each
    tracemalloc.start()
    mem_start = tracemalloc.get_traced_memory()[0]
    tick_ms = []
    t0 = time.perf_counter()
    for step in range(steps):
        rule = rules[step // 120]
        ts = time.perf_counter()
        # Each creature encounters its own local 4 fruits
        X_all = rng.uniform(-1.0, 1.0, (n_agents, 4, D))
        dists = rng.uniform(0.2, 1.4, (n_agents, 4))
        for i, ag in enumerate(agents):
            X = X_all[i]
            truth = np.clip(eval_rule(rule, X), -1.0, 1.0)
            pred = np.clip(ag.predict(X), -1.0, 1.0)
            pick = int(rng.integers(0, 4)) if rng.random() < 0.18 else int(np.argmax(5.0 + 4.0 * pred - dists[i]))
            obs = float(np.clip(truth[pick] + rng.normal(0.0, 0.035), -1.0, 1.0))
            ag.observe(X[pick], obs)
        tick_ms.append((time.perf_counter() - ts) * 1000.0)
        if step in (119, 239):
            # Measure cognitive divergence on 50 shared fruits
            X_test = rng.uniform(-1.0, 1.0, (50, D))
            preds = np.array([np.clip(ag.predict(X_test), -1.0, 1.0) for ag in agents])
            # Fraction of fruits where >=20% predict >0.15 (eat) AND >=20% predict <-0.15 (avoid)
            eat_frac = (preds > 0.15).mean(axis=0)
            avoid_frac = (preds < -0.15).mean(axis=0)
            split_rate = float(((eat_frac >= 0.2) & (avoid_frac >= 0.2)).mean())
            uniq_graphs = len(set(ag.brain.exprs for ag in agents))
            truth_t = np.clip(eval_rule(rule, X_test), -1.0, 1.0)
            mses = np.mean((preds - truth_t[None, :]) ** 2, axis=1)
            if step == 119: div1 = (uniq_graphs, split_rate, float(np.min(mses)), float(np.median(mses)), float(np.max(mses)))
            else:           div2 = (uniq_graphs, split_rate, float(np.min(mses)), float(np.median(mses)), float(np.max(mses)))
    total_s = time.perf_counter() - t0
    mem_cur, mem_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    p50 = float(np.percentile(tick_ms, 50))
    p95 = float(np.percentile(tick_ms, 95))
    mean_ms = float(np.mean(tick_ms))
    print(f"D={D:2d} N={n_agents:3d} | total={total_s:5.2f}s | tick mean={mean_ms:5.1f}ms p50={p50:5.1f}ms p95={p95:5.1f}ms | RAM cur={(mem_cur-mem_start)/1e6:.2f}MB peak={(mem_peak-mem_start)/1e6:.2f}MB", flush=True)
    print(f"   P1(x1*x5) end: uniq_graphs={div1[0]:2d}/{n_agents}, split_fruit={div1[1]*100:4.1f}%, MSE min/med/max={div1[2]:.4f}/{div1[3]:.4f}/{div1[4]:.4f}", flush=True)
    print(f"   P3(deep3) end: uniq_graphs={div2[0]:2d}/{n_agents}, split_fruit={div2[1]*100:4.1f}%, MSE min/med/max={div2[2]:.4f}/{div2[3]:.4f}/{div2[4]:.4f}", flush=True)

if __name__ == '__main__':
    print("=== Multi-Agent Ecological Concurrency & Memory Benchmark (Python single-core, rino-tx) ===", flush=True)
    for D in [32, 64]:
        for N in [10, 30, 60]:
            bench_population(D, N, steps=240, seed=6000 + D + N)
