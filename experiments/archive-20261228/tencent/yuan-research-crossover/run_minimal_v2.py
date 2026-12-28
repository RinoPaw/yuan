import json, time
import numpy as np
from yuan_minimal_v2 import YuanMinimalV2, DictOnlineBaseline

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
    mnames = ['Dict-D1-Online', 'Dict-D2-Online', 'Yuan-Minimal-v2']
    agg = {k: {'all':[],'ret12':[],'ret36':[],'rev12':[],'rev36':[],'net':[],'par':[],'ms':[],'ev':[],'p1':[],'p2':[],'p3':[],'h1':0,'h2':0,'h3':0,'st':[]} for k in mnames}
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        Xs = rng.uniform(-1.0, 1.0, (T, 4, D))
        dists = rng.uniform(0.2, 1.4, (T, 4))
        noises = rng.normal(0.0, 0.035, (T, 4))
        coins = rng.random(T); rpicks = rng.integers(0, 4, T)
        ms = {
            'Dict-D1-Online':  DictOnlineBaseline(D, depth=1),
            'Dict-D2-Online':  DictOnlineBaseline(D, depth=2),
            'Yuan-Minimal-v2': YuanMinimalV2(D),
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
            a['ev'].append(m.cand_evals)
            m1, m2, m3 = float(np.mean(p1)), float(np.mean(p2)), float(np.mean(p3))
            a['p1'].append(m1); a['p2'].append(m2); a['p3'].append(m3)
            if m1 < 0.02: a['h1'] += 1
            if m2 < 0.02: a['h2'] += 1
            if m3 < 0.02: a['h3'] += 1
            a['st'].append(m.stats.copy())
    return agg

if __name__ == '__main__':
    out = {}
    for name, cfg in REGIMES.items():
        agg = run_one(name, *cfg)
        print(f"\n=== {name} (D={cfg[0]}, seeds=2000..2015) ===", flush=True)
        print(f"{'Model':15s} | {'AllMSE':6s} | {'Ret12':6s} | {'Rev12':6s} | {'Rev36':6s} | {'Net':5s} | {'P1/P2/P3(hits)':26s} | {'evals':6s} | {'ms':4s}", flush=True)
        out[name] = {}
        for mname, a in agg.items():
            r = {k: float(np.mean(a[k])) for k in ['all','ret12','ret36','rev12','rev36','net','par','ms','ev','p1','p2','p3']}
            r['hits'] = [a['h1'], a['h2'], a['h3']]
            r['st'] = {k: round(float(np.mean([d[k] for d in a['st']])), 1) for k in a['st'][0]}
            out[name][mname] = r
            hstr = f"{r['p1']:.3f}/{r['p2']:.3f}/{r['p3']:.3f}({a['h1']:2d}/{a['h2']:2d}/{a['h3']:2d})"
            print(f"{mname:15s} | {r['all']:.4f} | {r['ret12']:.4f} | {r['rev12']:.4f} | {r['rev36']:.4f} | {r['net']:.3f} | {hstr:26s} | {r['ev']:6.0f} | {r['ms']:4.0f}", flush=True)
            print(f"   -> readout={r['par']:.1f}, stats={r['st']}", flush=True)
    with open('/home/ubuntu/yuan-research-crossover/results_minimal_v2.json', 'w') as f:
        json.dump(out, f, indent=2)
    print("\nDONE_MINIMAL_V2", flush=True)
