import resource, time
import numpy as np
from yuan_minimal_v2 import YuanMinimalV2, DictOnlineBaseline

def rss_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0

def bench_agents(D, n_agents, ticks=180, model_type='yuan', stagger=True):
    rng = np.random.default_rng(7000 + D + n_agents)
    t_init0 = time.perf_counter()
    if model_type == 'yuan':
        agents = [YuanMinimalV2(D) for _ in range(n_agents)]
    else:
        agents = [DictOnlineBaseline(D, depth=2) for _ in range(n_agents)]
    init_ms = (time.perf_counter() - t_init0) * 1000.0
    if stagger:
        for i, a in enumerate(agents):
            a.steps_since_check = i % a.check_every

    tick_ms = []
    # Also time pure predict (walk/inspect) vs observe (forage+learn)
    pred_ms, obs_ms = [], []
    for t in range(ticks):
        X_all = rng.uniform(-1.0, 1.0, (n_agents, 4, D))
        noises = rng.normal(0.0, 0.035, n_agents)
        t0 = time.perf_counter()
        preds = []
        for i, a in enumerate(agents):
            preds.append(np.clip(a.predict(X_all[i]), -1, 1))
        t1 = time.perf_counter()
        for i, a in enumerate(agents):
            X = X_all[i]
            if t < 90:
                truth = np.clip(X[:, 1] * X[:, 5] + 0.4 * np.tanh(3.0 * X[:, 9]), -1, 1)
            else:
                truth = np.clip(np.tanh(3.0 * X[:, 3] * X[:, 11] * X[:, 15]), -1, 1)
            pick = int(rng.integers(0, 4)) if rng.random() < 0.15 else int(np.argmax(preds[i]))
            obs = float(np.clip(truth[pick] + noises[i], -1, 1))
            a.observe(X[pick], obs)
        t2 = time.perf_counter()
        pred_ms.append((t1 - t0) * 1000.0)
        obs_ms.append((t2 - t1) * 1000.0)
        tick_ms.append((t2 - t0) * 1000.0)

    arr = np.array(tick_ms)
    uniq = len(set(a.brain.exprs for a in agents))
    # Count how many discovered the exact deep-3 structure or non-bias
    d3_target = ('tanh', ('mul', ('in', 3), ('mul', ('in', 11), ('in', 15))))
    # Match canonical mul order flexibly by checking leaves {3,11,15}
    def has_31115(exprs):
        s = str(exprs)
        return "('in', 3)" in s and "('in', 11)" in s and "('in', 15)" in s
    solved = sum(has_31115(a.brain.exprs) for a in agents)
    return {
        'init_ms': init_ms,
        'pred_ms': float(np.mean(pred_ms)),
        'mean_ms': float(arr.mean()),
        'p95_ms': float(np.percentile(arr, 95)),
        'max_ms': float(arr.max()),
        'uniq': uniq, 'solved': solved, 'rss': rss_mb(),
    }

print("=== Multi-Agent Real-Time Benchmark (NO tracemalloc, 180 forage ticks/agent) ===", flush=True)
print(f"{'Model':6s} | {'D':2s} | {'N':3s} | {'Pred/t':7s} | {'Mean/t':8s} | {'P95/t':8s} | {'Max/t':8s} | {'Uniq':6s} | {'HitD3':6s} | {'RSS':6s}", flush=True)
for D in [16, 32, 64]:
    for N in [10, 30, 60]:
        r = bench_agents(D, N, ticks=180, model_type='yuan')
        print(f"{'YuanV2':6s} | {D:2d} | {N:3d} | {r['pred_ms']:5.2f}ms | {r['mean_ms']:6.2f}ms | {r['p95_ms']:6.2f}ms | {r['max_ms']:6.2f}ms | {r['uniq']:2d}/{N:<3d} | {r['solved']:2d}/{N:<3d} | {r['rss']:5.1f}M", flush=True)
for D, N in [(32, 10), (64, 5)]:
    r = bench_agents(D, N, ticks=120, model_type='d2')
    print(f"{'DictD2':6s} | {D:2d} | {N:3d} | {r['pred_ms']:5.2f}ms | {r['mean_ms']:6.2f}ms | {r['p95_ms']:6.2f}ms | {r['max_ms']:6.2f}ms | {r['uniq']:2d}/{N:<3d} | {r['solved']:2d}/{N:<3d} | {r['rss']:5.1f}M", flush=True)
