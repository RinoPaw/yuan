import json, time
import numpy as np
from models import FixedRich, OnlineMLP
from models_v2 import SparseOMPD1, OnlineMLPMem, YuanV2

SEEDS = list(range(2000, 2016))  # 16 fresh dev seeds
PHASE_LEN = 120

def eval_truth(rule, X):
    if rule == 'A_01': return X[:, 0] * X[:, 1]
    if rule == 'B_4':  return 0.8 * np.tanh(3.0 * X[:, 4])
    if rule == 'D_79': return X[:, 7] * X[:, 9]
    if rule == 'C_01': return -(X[:, 0] * X[:, 1])
    if rule == 'H_th311':  return np.tanh(3.0 * (X[:, 3] * X[:, 11]))
    if rule == 'H_mix':    return 0.65 * (X[:, 2] * X[:, 8]) + 0.55 * np.tanh(3.0 * X[:, 14])
    if rule == 'H_par3':   return X[:, 1] * X[:, 6] * X[:, 12]
    if rule == 'H_nth311': return -np.tanh(3.0 * (X[:, 3] * X[:, 11]))
    if rule == 'T_3way':   return 2.5 * X[:, 1] * X[:, 6] * X[:, 12]
    if rule == 'T_n3way':  return -2.5 * X[:, 1] * X[:, 6] * X[:, 12]
    if rule == 'T_xsq':    return 1.5 * X[:, 0] * (X[:, 4] ** 2 - 1.0 / 3.0)
    if rule == 'T_tt':     return np.tanh(3.0 * X[:, 2]) * np.tanh(3.0 * X[:, 9])
    raise ValueError(rule)

REGIMES = {
    'R2_highD_d1':     (12, ['A_01', 'B_4', 'D_79', 'A_01', 'C_01', 'B_4'], 3, 4),
    'R4_highD_d2_org': (16, ['H_th311', 'H_mix', 'H_par3', 'H_th311', 'H_nth311', 'H_mix'], 3, 4),
    'R5_true_depth2':  (16, ['T_3way', 'T_xsq', 'T_tt', 'T_3way', 'T_n3way', 'T_tt'], 3, 4),
}

def make_models(D, seed):
    return {
        'FixedRich-D1+Mem': FixedRich(D, memory=True),
        'SparseOMP-D1+Mem': SparseOMPD1(D, memory=True),
        'OnlineMLP':        OnlineMLP(D, H=32, lr=0.03, epochs=35, seed=seed),
        'OnlineMLP+Mem':    OnlineMLPMem(D, H=32, lr=0.03, epochs=35, seed=seed),
        'Yuan-D1-Only':     YuanV2(D, max_depth=1, fast_adapt=False, energy_probe=False),
        'Yuan-V1':          YuanV2(D, max_depth=3, fast_adapt=False, energy_probe=False),
        'Yuan-V2-Fast':     YuanV2(D, max_depth=3, fast_adapt=True,  energy_probe=False),
        'Yuan-V2-Full':     YuanV2(D, max_depth=3, fast_adapt=True,  energy_probe=True),
    }

def run_regime(name, D, rules, ret_idx, rev_idx):
    T = len(rules) * PHASE_LEN
    agg = {k: {'all':[], 'ret':[], 'rev':[], 'net':[], 'par':[], 'ms':[], 'ev':[], 'p1':[], 'p2':[], 'p3':[], 'ops':[]} for k in make_models(D, 0)}
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        Xs = rng.uniform(-1.0, 1.0, (T, 4, D))
        dists = rng.uniform(0.2, 1.4, (T, 4))
        noises = rng.normal(0.0, 0.035, (T, 4))
        coins = rng.random(T); rpicks = rng.integers(0, 4, T)
        for mname, m in make_models(D, seed).items():
            t0 = time.perf_counter()
            mses, ret_m, rev_m, nets, pars, p1, p2, p3 = [], [], [], [], [], [], [], []
            for step in range(T):
                pidx = step // PHASE_LEN; rule = rules[pidx]; X = Xs[step]
                truth = np.clip(eval_truth(rule, X), -1.0, 1.0)
                pred = np.clip(m.predict(X), -1.0, 1.0)
                mse = float(np.mean((pred - truth) ** 2))
                mses.append(mse); pos = step % PHASE_LEN
                if pidx == ret_idx and pos < 36: ret_m.append(mse)
                if pidx == rev_idx and pos < 36: rev_m.append(mse)
                if pidx == 0 and pos >= 60: p1.append(mse)
                if pidx == 1 and pos >= 60: p2.append(mse)
                if pidx == 2 and pos >= 60: p3.append(mse)
                pick = int(rpicks[step]) if coins[step] < 0.18 else int(np.argmax(5.0 + 4.0 * pred - dists[step]))
                obs = float(np.clip(truth[pick] + noises[step, pick], -1.0, 1.0))
                nets.append(float(5.0 + 4.0 * obs - dists[step, pick]))
                pars.append(m.param_count()); m.observe(X[pick], obs)
            dt = (time.perf_counter() - t0) * 1000.0
            a = agg[mname]
            a['all'].append(np.mean(mses)); a['ret'].append(np.mean(ret_m))
            a['rev'].append(np.mean(rev_m)); a['net'].append(np.mean(nets))
            a['par'].append(np.mean(pars)); a['ms'].append(dt)
            a['ev'].append(getattr(m, 'cand_evals', 0))
            a['p1'].append(np.mean(p1)); a['p2'].append(np.mean(p2)); a['p3'].append(np.mean(p3))
            if hasattr(m, 'stats'): a['ops'].append(m.stats.copy())
    return agg

out = {}
for name, cfg in REGIMES.items():
    agg = run_regime(name, *cfg)
    print(f"\n=== {name} (D={cfg[0]}, seeds=2000..2015) ===", flush=True)
    print(f"{'Model':17s} | {'AllMSE':6s} | {'Ret36':6s} | {'Rev36':6s} | {'Net':5s} | {'P1L':6s} | {'P2L':6s} | {'P3L':6s} | {'ms':5s}", flush=True)
    out[name] = {}
    for mname, a in agg.items():
        row = {k: float(np.mean(a[k])) for k in ['all','ret','rev','net','par','ms','ev','p1','p2','p3']}
        if a['ops']:
            row['ops'] = {k: float(np.mean([d[k] for d in a['ops']])) for k in ['grow','e_grow','prune','recall','transfer','fast_adapt']}
        out[name][mname] = row
        print(f"{mname:17s} | {row['all']:.4f} | {row['ret']:.4f} | {row['rev']:.4f} | {row['net']:.3f} | {row['p1']:.4f} | {row['p2']:.4f} | {row['p3']:.4f} | {row['ms']:5.0f}", flush=True)
        if 'ops' in row:
            print(f"   -> readout={row['par']:.1f}, evals={row['ev']:.0f}, ops={ {k:round(v,1) for k,v in row['ops'].items()} }", flush=True)
with open('/home/ubuntu/yuan-research-crossover/results_v2.json', 'w') as f:
    json.dump(out, f, indent=2)
print("\nDONE_V2", flush=True)
