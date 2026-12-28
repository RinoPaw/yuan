import time
import numpy as np
from yuan_minimal_v2 import YuanMinimalV2, DictOnlineBaseline

def eval_rule(rule, X):
    if rule == 'R_d1':   return 0.65 * (X[:, 1] * X[:, 5]) + 0.55 * np.tanh(3.0 * X[:, 9])
    if rule == 'R_d2':   return 2.0 * X[:, 1] * X[:, 6] * X[:, 12]
    if rule == 'R_neg':  return -2.0 * X[:, 1] * X[:, 6] * X[:, 12]
    if rule == 'R_d3':   return np.tanh(3.0 * X[:, 3] * X[:, 14] * X[:, 27])
    raise ValueError(rule)

def run_scale_bench(D, total_steps, phase_len=240, include_d2=True, seed=4000):
    rng = np.random.default_rng(seed)
    rules_pool = ['R_d1', 'R_d2', 'R_neg'] if D < 28 else ['R_d3', 'R_d1', 'R_d3']
    n_phases = (total_steps + phase_len - 1) // phase_len
    rules = [rules_pool[i % len(rules_pool)] for i in range(n_phases)]

    # Pre-generate chunked or step-wise to reflect realistic memory cost
    dists_base = rng.uniform(0.2, 1.4, (4,))
    noises_std = 0.035
    coins = rng.random(total_steps)
    rpicks = rng.integers(0, 4, total_steps)

    models = {'Yuan-Minimal-v2': YuanMinimalV2(D)}
    if include_d2:
        models['Dict-D2-Online'] = DictOnlineBaseline(D, depth=2)

    results = {}
    for mname, m in models.items():
        t0 = time.perf_counter()
        mses = []
        late_mses = []
        nets = []
        step_rng = np.random.default_rng(seed + 100)
        for step in range(total_steps):
            pidx = step // phase_len
            rule = rules[pidx]
            X = step_rng.uniform(-1.0, 1.0, (4, D))
            truth = np.clip(eval_rule(rule, X), -1.0, 1.0)
            pred = np.clip(m.predict(X), -1.0, 1.0)
            mse = float(np.mean((pred - truth) ** 2))
            mses.append(mse)
            if (step % phase_len) >= (phase_len // 2):
                late_mses.append(mse)
            scores = 5.0 + 4.0 * pred - dists_base
            pick = int(rpicks[step]) if coins[step] < 0.18 else int(np.argmax(scores))
            obs = float(np.clip(truth[pick] + step_rng.normal(0.0, noises_std), -1.0, 1.0))
            nets.append(float(5.0 + 4.0 * obs - dists_base[pick]))
            m.observe(X[pick], obs)
        elapsed_s = time.perf_counter() - t0
        results[mname] = {
            'steps': total_steps,
            'elapsed_s': round(elapsed_s, 3),
            'steps_per_s': round(total_steps / max(elapsed_s, 1e-6), 1),
            'all_mse': round(float(np.mean(mses)), 4),
            'late_mse': round(float(np.mean(late_mses)), 4),
            'net': round(float(np.mean(nets)), 3),
            'evals': int(m.cand_evals),
            'stats': m.stats,
            'lib_size': len(m.lib) if hasattr(m, 'lib') else None,
        }
        print(f"D={D:2d} | T={total_steps:5d} | {mname:15s} | {elapsed_s:6.3f}s ({results[mname]['steps_per_s']:6.1f} st/s) | AllMSE={results[mname]['all_mse']:.4f} | Late={results[mname]['late_mse']:.4f} | Net={results[mname]['net']:.3f} | evals={m.cand_evals}", flush=True)
    return results

if __name__ == '__main__':
    print("=== Second-Scale Scaling Benchmark (1 seed per config, rino-tx) ===", flush=True)
    run_scale_bench(16, 3600,  phase_len=300, include_d2=True,  seed=4001)
    run_scale_bench(16, 9600,  phase_len=400, include_d2=True,  seed=4002)
    run_scale_bench(32, 4800,  phase_len=300, include_d2=False, seed=4003)
    run_scale_bench(32, 12000, phase_len=400, include_d2=False, seed=4004)
