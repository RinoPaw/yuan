import json, time
import numpy as np
from models import FixedLinear, FixedRich, OnlineMLP, RecursiveYuan

SEEDS = list(range(1000, 1016))
PHASE_LEN = 120

def eval_truth(rule, X):
    if rule == 'A_01': return X[:, 0] * X[:, 1]
    if rule == 'B_0':  return 0.8 * np.tanh(3.0 * X[:, 0])
    if rule == 'C_01': return -(X[:, 0] * X[:, 1])
    if rule == 'B_4':  return 0.8 * np.tanh(3.0 * X[:, 4])
    if rule == 'D_79': return X[:, 7] * X[:, 9]
    if rule == 'D2_th01': return np.tanh(3.0 * (X[:, 0] * X[:, 1]))
    if rule == 'D2_012':  return 0.9 * (X[:, 0] * X[:, 1]) * X[:, 2]
    if rule == 'D2_n012': return -0.9 * (X[:, 0] * X[:, 1]) * X[:, 2]
    if rule == 'B_5':  return 0.8 * np.tanh(3.0 * X[:, 5])
    if rule == 'H_th311': return np.tanh(3.0 * (X[:, 3] * X[:, 11]))
    if rule == 'H_mix':   return 0.65 * (X[:, 2] * X[:, 8]) + 0.55 * np.tanh(3.0 * X[:, 14])
    if rule == 'H_par3':  return X[:, 1] * X[:, 6] * X[:, 12]
    if rule == 'H_nth311': return -np.tanh(3.0 * (X[:, 3] * X[:, 11]))
    raise ValueError(rule)

REGIMES = {
    'R1_lowD_d1':      (2,  ['A_01', 'B_0', 'A_01', 'C_01'], 2, 3),
    'R2_highD_d1':     (12, ['A_01', 'B_4', 'D_79', 'A_01', 'C_01', 'B_4'], 3, 4),
    'R3_midD_d2_lad':  (8,  ['A_01', 'D2_th01', 'D2_012', 'B_5', 'A_01', 'D2_n012'], 4, 5),
    'R4_highD_d2_hrd': (16, ['H_th311', 'H_mix', 'H_par3', 'H_th311', 'H_nth311', 'H_mix'], 3, 4),
}

def make_models(D, seed):
    return {
        'FixedLinear':     FixedLinear(D),
        'FixedRich+Mem':   FixedRich(D, memory=True),
        'OnlineMLP':       OnlineMLP(D, H=32, lr=0.03, epochs=35, seed=seed),
        'Yuan-NoTransfer': RecursiveYuan(D, memory=True, transfer=False),
        'Yuan-Recursive':  RecursiveYuan(D, memory=True, transfer=True),
    }

def run_regime(name, D, rules, ret_idx, rev_idx):
    T = len(rules) * PHASE_LEN
    agg = {k: {'all': [], 'ret': [], 'rev': [], 'net': [], 'par': [], 'ms': [], 'par3': [], 'depth': [], 'ops': []} for k in make_models(D, 0)}
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        Xs = rng.uniform(-1.0, 1.0, (T, 4, D))
        dists = rng.uniform(0.2, 1.4, (T, 4))
        noises = rng.normal(0.0, 0.035, (T, 4))
        coins = rng.random(T)
        rpicks = rng.integers(0, 4, T)
        for mname, m in make_models(D, seed).items():
            t0 = time.perf_counter()
            mses, ret_m, rev_m, par3_m, nets, pars = [], [], [], [], [], []
            for step in range(T):
                pidx = step // PHASE_LEN; rule = rules[pidx]; X = Xs[step]
                truth = np.clip(eval_truth(rule, X), -1.0, 1.0)
                pred = np.clip(m.predict(X), -1.0, 1.0)
                mse = float(np.mean((pred - truth) ** 2))
                mses.append(mse); pos = step % PHASE_LEN
                if pidx == ret_idx and pos < 36: ret_m.append(mse)
                if pidx == rev_idx and pos < 36: rev_m.append(mse)
                if rule == 'H_par3' and pos >= 60: par3_m.append(mse)
                pick = int(rpicks[step]) if coins[step] < 0.18 else int(np.argmax(5.0 + 4.0 * pred - dists[step]))
                obs = float(np.clip(truth[pick] + noises[step, pick], -1.0, 1.0))
                nets.append(float(5.0 + 4.0 * obs - dists[step, pick]))
                pars.append(m.param_count()); m.observe(X[pick], obs)
            dt = (time.perf_counter() - t0) * 1000.0
            a = agg[mname]
            a['all'].append(np.mean(mses)); a['ret'].append(np.mean(ret_m))
            a['rev'].append(np.mean(rev_m)); a['net'].append(np.mean(nets))
            a['par'].append(np.mean(pars)); a['ms'].append(dt)
            if par3_m: a['par3'].append(np.mean(par3_m))
            if hasattr(m, 'stats'):
                a['depth'].append(m.stats['max_depth_seen']); a['ops'].append(m.stats.copy())
    return agg

out = {}
for name, cfg in REGIMES.items():
    agg = run_regime(name, *cfg)
    print(f"\n=== {name} (D={cfg[0]}, phases={len(cfg[1])}) ===")
    print(f"{'Model':17s} | {'AllMSE':7s} | {'Ret36':7s} | {'Rev36':7s} | {'Net':6s} | {'Params':6s} | {'ms':6s}")
    out[name] = {}
    for mname, a in agg.items():
        row = {k: float(np.mean(a[k])) for k in ['all', 'ret', 'rev', 'net', 'par', 'ms']}
        if a['par3']: row['par3_late'] = float(np.mean(a['par3']))
        if a['depth']: row['max_depth'] = float(np.mean(a['depth']))
        if a['ops']:
            row['ops'] = {k: float(np.mean([d[k] for d in a['ops']])) for k in ['grow','prune','recall','transfer']}
        out[name][mname] = row
        print(f"{mname:17s} | {row['all']:.4f}  | {row['ret']:.4f}  | {row['rev']:.4f}  | {row['net']:.3f} | {row['par']:6.1f} | {row['ms']:6.1f}")
        if 'par3_late' in row: print(f"   -> H_par3(late60) MSE = {row['par3_late']:.4f}")
        if 'ops' in row: print(f"   -> depth={row['max_depth']:.2f}, ops={row['ops']}")

with open('/home/ubuntu/yuan-research-crossover/results.json', 'w') as f:
    json.dump(out, f, indent=2)
