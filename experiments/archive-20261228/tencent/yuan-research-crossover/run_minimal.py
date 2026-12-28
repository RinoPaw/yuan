import json, time
import numpy as np
from models_v2 import YuanV2
from fair_baselines import SparseOMPFast
from yuan_minimal import YuanMinimal
SEEDS = list(range(2000, 2016))
PHASE_LEN = 120

def eval_t(rule, X):
    if rule == 'A_01': return X[:, 0] * X[:, 1]
    if rule == 'B_0':  return 0.8 * np.tanh(3.0 * X[:, 0])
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
    'R1_lowD_d1':      (2,  ['A_01', 'B_0', 'A_01', 'C_01'], 2, 3),
    'R2_highD_d1':     (12, ['A_01', 'B_4', 'D_79', 'A_01', 'C_01', 'B_4'], 3, 4),
    'R4_highD_d2_org': (16, ['H_th311', 'H_mix', 'H_par3', 'H_th311', 'H_nth311', 'H_mix'], 3, 4),
    'R5_true_depth2':  (16, ['T_3way', 'T_xsq', 'T_tt', 'T_3way', 'T_n3way', 'T_tt'], 3, 4),
}

def run_one(name, D, rules, ret_idx, rev_idx):
    T = len(rules) * PHASE_LEN
    mnames = ['SparseOMP-D2+Fast', 'Yuan-V2-Full', 'Yuan-Minimal']
    agg = {k: {'all':[],'ret12':[],'ret36':[],'rev12':[],'rev36':[],'net':[],'par':[],'ms':[],'ev':[],'p1':[],'p2':[],'p3':[],'st':[]} for k in mnames}
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        Xs = rng.uniform(-1.0, 1.0, (T, 4, D))
        dists = rng.uniform(0.2, 1.4, (T, 4))
        noises = rng.normal(0.0, 0.035, (T, 4))
        coins = rng.random(T); rpicks = rng.integers(0, 4, T)
        ms = {
            'SparseOMP-D2+Fast': SparseOMPFast(D, depth=2, memory=True, fast_adapt=True),
            'Yuan-V2-Full':      YuanV2(D, max_depth=3, fast_adapt=True, energy_probe=True),
            'Yuan-Minimal':      YuanMinimal(D),
        }
        for mname, m in ms.items():
            t0 = time.perf_counter()
            mses,rt12,rt36,rv12,rv36,nets,pars,p1,p2,p3 = [],[],[],[],[],[],[],[],[],[]
            for step in range(T):
                pidx = step // PHASE_LEN; rule = rules[pidx]; X = Xs[step]
                truth = np.clip(eval_t(rule, X), -1, 1); pred = np.clip(m.predict(X), -1, 1)
                mse = float(np.mean((pred - truth) ** 2)); mses.append(mse); pos = step % PHASE_LEN
                if pidx == ret_idx:
                    if pos < 12: rt12.append(mse)
                    if pos < 36: rt36.append(mse)
                if pidx == rev_idx:
                    if pos < 12: rv12.append(mse)
                    if pos < 36: rv36.append(mse)
                if pidx == 0 and pos >= 60: p1.append(mse)
                if pidx == 1 and pos >= 60: p2.append(mse)
                if pidx == 2 and pos >= 60: p3.append(mse)
                pick = int(rpicks[step]) if coins[step] < 0.18 else int(np.argmax(5 + 4*pred - dists[step]))
                obs = float(np.clip(truth[pick] + noises[step, pick], -1, 1))
                nets.append(float(5 + 4*obs - dists[step, pick]))
                pars.append(m.param_count()); m.observe(X[pick], obs)
            a = agg[mname]
            a['all'].append(np.mean(mses)); a['ret12'].append(np.mean(rt12)); a['ret36'].append(np.mean(rt36))
            a['rev12'].append(np.mean(rv12)); a['rev36'].append(np.mean(rv36)); a['net'].append(np.mean(nets))
            a['par'].append(np.mean(pars)); a['ms'].append((time.perf_counter()-t0)*1000)
            a['ev'].append(m.cand_evals); a['p1'].append(np.mean(p1)); a['p2'].append(np.mean(p2)); a['p3'].append(np.mean(p3))
            if hasattr(m, 'stats'): a['st'].append(m.stats.copy())
    return agg

out = {}
for name, cfg in REGIMES.items():
    agg = run_one(name, *cfg)
    print(f"\n=== {name} (D={cfg[0]}, seeds=2000..2015) ===", flush=True)
    print(f"{'Model':17s} | {'AllMSE':6s} | {'Ret12':6s} | {'Ret36':6s} | {'Rev12':6s} | {'Rev36':6s} | {'Net':5s} | {'P1/P2/P3':19s} | {'ms':5s}", flush=True)
    out[name] = {}
    for mname, a in agg.items():
        r = {k: float(np.mean(a[k])) for k in ['all','ret12','ret36','rev12','rev36','net','par','ms','ev','p1','p2','p3']}
        if a['st']: r['st'] = {k: round(float(np.mean([d[k] for d in a['st']])), 1) for k in a['st'][0]}
        out[name][mname] = r
        print(f"{mname:17s} | {r['all']:.4f} | {r['ret12']:.4f} | {r['ret36']:.4f} | {r['rev12']:.4f} | {r['rev36']:.4f} | {r['net']:.3f} | {r['p1']:.3f}/{r['p2']:.3f}/{r['p3']:.3f} | {r['ms']:5.0f}", flush=True)
        if mname == 'Yuan-Minimal':
            print(f"   -> readout={r['par']:.1f}, evals={r['ev']:.0f}, stats={r['st']}", flush=True)

with open('/home/ubuntu/yuan-research-crossover/results_minimal.json', 'w') as f:
    json.dump(out, f, indent=2)
print("\nDONE_MINIMAL", flush=True)
