import json, time
import numpy as np
from models_v2 import OnlineMLPMem
from yuan_minimal_v2 import YuanMinimalV2, DictOnlineBaseline

SEEDS = list(range(3000, 3012))  # 12 fresh dev seeds

def make_X(rng, T, D, corr=0.0):
    if corr <= 0.0:
        return rng.uniform(-1.0, 1.0, (T, 4, D))
    # Correlated Gaussian mapped smoothly to [-1, 1] via tanh
    idx = np.arange(D)
    cov = corr ** np.abs(idx[:, None] - idx[None, :])
    L = np.linalg.cholesky(cov)
    Z = rng.normal(0.0, 1.0, (T * 4, D)) @ L.T
    return np.tanh(0.85 * Z).reshape(T, 4, D)

def eval_stress_rule(rule, X, step=0, T=360):
    if rule == 'misspec_sin_abs':
        return 0.7 * np.sin(np.pi * X[:, 1]) + 0.6 * (np.abs(X[:, 5]) - 0.5)
    if rule == 'misspec_radial':
        return 2.0 * np.exp(-2.2 * (X[:, 2]**2 + X[:, 7]**2)) - 1.0
    if rule == 'misspec_step':
        return np.where(X[:, 0] * X[:, 4] + 0.3 * X[:, 9] > 0.0, 0.85, -0.85)
    if rule == 'd32_deep3':
        return np.tanh(3.0 * X[:, 3] * X[:, 14] * X[:, 27])
    if rule == 'd32_mix':
        return 0.65 * X[:, 5] * X[:, 19] - 0.55 * np.tanh(3.0 * X[:, 29])
    if rule == 'corr_rule1':
        return X[:, 1] * X[:, 6]
    if rule == 'corr_rule2':
        return 0.8 * np.tanh(3.0 * X[:, 10]) - 0.5 * X[:, 2]
    if rule == 'noisy_r1':
        return np.tanh(3.0 * X[:, 2] * X[:, 9])
    if rule == 'noisy_r2':
        return -np.tanh(3.0 * X[:, 2] * X[:, 9])
    if rule == 'drift_rot':
        th = (np.pi * step) / float(T)
        return np.cos(th) * (X[:, 0] * X[:, 5]) + np.sin(th) * (0.8 * np.tanh(3.0 * X[:, 11]))
    if rule == 'multi3_a':
        return 0.45 * X[:, 0] - 0.55 * (X[:, 3] * X[:, 7]) + 0.45 * np.tanh(3.0 * X[:, 12])
    if rule == 'multi3_b':
        return 0.45 * X[:, 0] + 0.55 * (X[:, 3] * X[:, 7]) - 0.45 * np.tanh(3.0 * X[:, 12])
    raise ValueError(rule)

TESTS = [
    # (name, D, phase_len, rules, noise_std, corr, include_d2)
    ('S1_Misspecified_OutOfLib', 12, 120, ['misspec_sin_abs', 'misspec_radial', 'misspec_step'], 0.035, 0.0, True),
    ('S2_Correlated_Inputs',     16, 120, ['corr_rule1', 'corr_rule2', 'corr_rule1'],            0.035, 0.75, True),
    ('S3_HighNoise_0.20',        16, 120, ['noisy_r1', 'noisy_r2', 'noisy_r1'],                  0.20,  0.0, True),
    ('S4_SmoothDrift_360',       16, 360, ['drift_rot'],                                         0.035, 0.0, True),
    ('S5_MultiTerm_3Active',     16, 120, ['multi3_a', 'multi3_b', 'multi3_a'],                  0.035, 0.0, True),
    ('S6_Scale_D32_Depth3',      32, 120, ['d32_deep3', 'd32_mix', 'd32_deep3'],                 0.035, 0.0, False),
]

def run_test(name, D, phase_len, rules, noise_std, corr, include_d2):
    T = len(rules) * phase_len
    mnames = ['Dict-D1-Online', 'OnlineMLP+Mem', 'Yuan-Minimal-v2']
    if include_d2: mnames.insert(1, 'Dict-D2-Online')
    agg = {k: {'all':[], 'late':[], 'net':[], 'par':[], 'ms':[], 'ev':[], 'st':[]} for k in mnames}
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        Xs = make_X(rng, T, D, corr=corr)
        dists = rng.uniform(0.2, 1.4, (T, 4))
        noises = rng.normal(0.0, noise_std, (T, 4))
        coins = rng.random(T); rpicks = rng.integers(0, 4, T)
        ms = {
            'Dict-D1-Online':  DictOnlineBaseline(D, depth=1),
            'OnlineMLP+Mem':   OnlineMLPMem(D, H=32, lr=0.03, epochs=35, seed=seed),
            'Yuan-Minimal-v2': YuanMinimalV2(D),
        }
        if include_d2: ms['Dict-D2-Online'] = DictOnlineBaseline(D, depth=2)
        for mname in mnames:
            m = ms[mname]; t0 = time.perf_counter()
            mses, late_m, nets, pars = [], [], [], []
            for step in range(T):
                pidx = step // phase_len; rule = rules[pidx]; X = Xs[step]
                truth = np.clip(eval_stress_rule(rule, X, step, T), -1, 1)
                pred = np.clip(m.predict(X), -1, 1)
                mse = float(np.mean((pred - truth) ** 2))
                mses.append(mse)
                if (step % phase_len) >= (phase_len // 2): late_m.append(mse)
                pick = int(rpicks[step]) if coins[step] < 0.18 else int(np.argmax(5 + 4*pred - dists[step]))
                obs = float(np.clip(truth[pick] + noises[step, pick], -1, 1))
                nets.append(float(5 + 4*obs - dists[step, pick]))
                pars.append(m.param_count()); m.observe(X[pick], obs)
            a = agg[mname]
            a['all'].append(np.mean(mses)); a['late'].append(np.mean(late_m))
            a['net'].append(np.mean(nets)); a['par'].append(np.mean(pars))
            a['ms'].append((time.perf_counter() - t0) * 1000.0)
            a['ev'].append(getattr(m, 'cand_evals', 0))
            if hasattr(m, 'stats'): a['st'].append(m.stats.copy())
    return agg

if __name__ == '__main__':
    out = {}
    for cfg in TESTS:
        name = cfg[0]
        agg = run_test(*cfg)
        print(f"\n=== {name} (D={cfg[1]}, noise={cfg[4]}, corr={cfg[5]}, 12 seeds) ===", flush=True)
        print(f"{'Model':16s} | {'AllMSE':6s} | {'LateMSE':7s} | {'Net':5s} | {'Nodes':5s} | {'Evals':7s} | {'ms':5s}", flush=True)
        out[name] = {}
        for mname, a in agg.items():
            r = {k: float(np.mean(a[k])) for k in ['all','late','net','par','ms','ev']}
            if a['st']: r['st'] = {k: round(float(np.mean([d[k] for d in a['st']])), 1) for k in a['st'][0]}
            out[name][mname] = r
            print(f"{mname:16s} | {r['all']:.4f} | {r['late']:.4f}  | {r['net']:.3f} | {r['par']:5.1f} | {r['ev']:7.0f} | {r['ms']:5.0f}", flush=True)
            if mname == 'Yuan-Minimal-v2': print(f"   -> stats={r['st']}", flush=True)

    d2_32 = DictOnlineBaseline(32, depth=2)
    rng = np.random.default_rng(3000)
    Xs = make_X(rng, 360, 32, 0.0); dists = rng.uniform(0.2, 1.4, (360, 4))
    noises = rng.normal(0, 0.035, (360, 4)); coins = rng.random(360); rpicks = rng.integers(0, 4, 360)
    t0 = time.perf_counter(); mses = []
    rules = ['d32_deep3', 'd32_mix', 'd32_deep3']
    for step in range(360):
        rule = rules[step // 120]; X = Xs[step]
        truth = np.clip(eval_stress_rule(rule, X, step, 360), -1, 1)
        pred = np.clip(d2_32.predict(X), -1, 1)
        mses.append(float(np.mean((pred - truth) ** 2)))
        pick = int(rpicks[step]) if coins[step] < 0.18 else int(np.argmax(5 + 4*pred - dists[step]))
        d2_32.observe(X[pick], float(np.clip(truth[pick] + noises[step, pick], -1, 1)))
    dt = (time.perf_counter() - t0) * 1000.0
    print(f"\n[Scale Check] Dict-D2 at D=32 (1 seed): dict={len(d2_32.lib)}, AllMSE={np.mean(mses):.4f}, evals={d2_32.cand_evals}, ms={dt:.0f}", flush=True)
    out['S6_DictD2_1seed'] = {'dict_size': len(d2_32.lib), 'all': float(np.mean(mses)), 'evals': d2_32.cand_evals, 'ms': dt}
    with open('/home/ubuntu/yuan-research-crossover/results_stress.json', 'w') as f:
        json.dump(out, f, indent=2)
    print("DONE_STRESS", flush=True)
