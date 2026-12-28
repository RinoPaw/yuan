import json, time
import numpy as np
from models import OnlineMLP
from models_v2 import YuanV2
from fair_baselines import SparseOMPFast
from run_v2 import REGIMES, eval_truth, SEEDS, PHASE_LEN

def run_fair(name, D, rules, ret_idx, rev_idx):
    T = len(rules) * PHASE_LEN
    names = ['SparseOMP-D1+Fast', 'SparseOMP-D2+Fast', 'Yuan-V2-Full']
    agg = {k: {'all':[],'ret':[],'rev':[],'net':[],'par':[],'ms':[],'ev':[],'p1':[],'p2':[],'p3':[],'hit1':0,'hit2':0,'hit3':0,'ex':[]} for k in names}
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        Xs = rng.uniform(-1.0, 1.0, (T, 4, D))
        dists = rng.uniform(0.2, 1.4, (T, 4))
        noises = rng.normal(0.0, 0.035, (T, 4))
        coins = rng.random(T); rpicks = rng.integers(0, 4, T)
        ms_map = {
            'SparseOMP-D1+Fast': SparseOMPFast(D, depth=1, memory=True, fast_adapt=True),
            'SparseOMP-D2+Fast': SparseOMPFast(D, depth=2, memory=True, fast_adapt=True),
            'Yuan-V2-Full':      YuanV2(D, max_depth=3, fast_adapt=True, energy_probe=True),
        }
        for mname, m in ms_map.items():
            t0 = time.perf_counter()
            mses, ret_m, rev_m, nets, pars, p1, p2, p3 = [], [], [], [], [], [], [], []
            snap = {}
            for step in range(T):
                pidx = step // PHASE_LEN; rule = rules[pidx]; X = Xs[step]
                truth = np.clip(eval_truth(rule, X), -1, 1)
                pred = np.clip(m.predict(X), -1, 1)
                mse = float(np.mean((pred - truth) ** 2))
                mses.append(mse); pos = step % PHASE_LEN
                if pidx == ret_idx and pos < 36: ret_m.append(mse)
                if pidx == rev_idx and pos < 36: rev_m.append(mse)
                if pidx == 0 and pos >= 60: p1.append(mse)
                if pidx == 1 and pos >= 60: p2.append(mse)
                if pidx == 2 and pos >= 60: p3.append(mse)
                pick = int(rpicks[step]) if coins[step] < 0.18 else int(np.argmax(5 + 4*pred - dists[step]))
                obs = float(np.clip(truth[pick] + noises[step, pick], -1, 1))
                nets.append(float(5 + 4*obs - dists[step, pick]))
                pars.append(m.param_count()); m.observe(X[pick], obs)
                if pos == PHASE_LEN - 1 and pidx in (0, 1, 2):
                    snap[pidx] = getattr(m, 'exprs', [m.specs[i] for i in getattr(m, 'active', [])])
            dt = (time.perf_counter() - t0) * 1000.0
            a = agg[mname]
            a['all'].append(np.mean(mses)); a['ret'].append(np.mean(ret_m))
            a['rev'].append(np.mean(rev_m)); a['net'].append(np.mean(nets))
            a['par'].append(np.mean(pars)); a['ms'].append(dt); a['ev'].append(m.cand_evals)
            m1, m2, m3 = float(np.mean(p1)), float(np.mean(p2)), float(np.mean(p3))
            a['p1'].append(m1); a['p2'].append(m2); a['p3'].append(m3)
            if m1 < 0.02: a['hit1'] += 1
            if m2 < 0.02: a['hit2'] += 1
            if m3 < 0.02: a['hit3'] += 1
            if len(a['ex']) < 2: a['ex'].append((seed, str(snap)))
    return agg

out = {}
for name, cfg in REGIMES.items():
    agg = run_fair(name, *cfg)
    print(f"\n=== {name} (D={cfg[0]}, D2_dict={len(SparseOMPFast(cfg[0], depth=2).specs)}) ===", flush=True)
    print(f"{'Model':17s} | {'AllMSE':6s} | {'Ret36':6s} | {'Rev36':6s} | {'Net':5s} | {'P1L(h)':11s} | {'P2L(h)':11s} | {'P3L(h)':11s} | {'evals':7s} | {'ms':5s}", flush=True)
    out[name] = {}
    for mname, a in agg.items():
        r = {k: float(np.mean(a[k])) for k in ['all','ret','rev','net','par','ms','ev','p1','p2','p3']}
        r['hits'] = [a['hit1'], a['hit2'], a['hit3']]
        out[name][mname] = r
        print(f"{mname:17s} | {r['all']:.4f} | {r['ret']:.4f} | {r['rev']:.4f} | {r['net']:.3f} | {r['p1']:.4f}({a['hit1']:2d}) | {r['p2']:.4f}({a['hit2']:2d}) | {r['p3']:.4f}({a['hit3']:2d}) | {r['ev']:7.0f} | {r['ms']:5.0f}", flush=True)
    print("  Yuan-V2-Full samples:", agg['Yuan-V2-Full']['ex'][0][0], agg['Yuan-V2-Full']['ex'][0][1][:180], flush=True)

# Binary 3-XOR boundary test: x in {-1, +1}^16, y = x1 * x6 * x12
print("\n=== Boundary: Binary 3-XOR (x in {-1,+1}, D=16, 120 steps, 16 seeds) ===", flush=True)
b_agg = {k: {'late':[], 'hits':0, 'ev':[], 'ms':[]} for k in ['SparseOMP-D1+Fast', 'SparseOMP-D2+Fast', 'OnlineMLP', 'Yuan-V2-Full']}
for seed in SEEDS:
    rng = np.random.default_rng(seed)
    Xs = rng.choice([-1.0, 1.0], (120, 4, 16))
    dists = rng.uniform(0.2, 1.4, (120, 4))
    noises = rng.normal(0.0, 0.035, (120, 4))
    coins = rng.random(120); rpicks = rng.integers(0, 4, 120)
    ms_map = {
        'SparseOMP-D1+Fast': SparseOMPFast(16, depth=1, memory=True, fast_adapt=True),
        'SparseOMP-D2+Fast': SparseOMPFast(16, depth=2, memory=True, fast_adapt=True),
        'OnlineMLP':         OnlineMLP(16, H=32, lr=0.03, epochs=35, seed=seed),
        'Yuan-V2-Full':      YuanV2(16, max_depth=3, fast_adapt=True, energy_probe=True),
    }
    for mname, m in ms_map.items():
        t0 = time.perf_counter(); pm = []
        for step in range(120):
            X = Xs[step]; truth = X[:, 1] * X[:, 6] * X[:, 12]
            pred = np.clip(m.predict(X), -1, 1)
            if step >= 60: pm.append(float(np.mean((pred - truth) ** 2)))
            pick = int(rpicks[step]) if coins[step] < 0.18 else int(np.argmax(5 + 4*pred - dists[step]))
            m.observe(X[pick], float(np.clip(truth[pick] + noises[step, pick], -1, 1)))
        avg = float(np.mean(pm))
        b_agg[mname]['late'].append(avg); b_agg[mname]['ms'].append((time.perf_counter()-t0)*1000)
        b_agg[mname]['ev'].append(getattr(m, 'cand_evals', 0))
        if avg < 0.05: b_agg[mname]['hits'] += 1
for mname, a in b_agg.items():
    print(f"{mname:17s} | Late60_MSE={np.mean(a['late']):.4f} (guess-0=1.000) | hits(<0.05)={a['hits']:2d}/16 | evals={np.mean(a['ev']):7.0f} | ms={np.mean(a['ms']):5.0f}", flush=True)
out['Boundary_Bin3XOR'] = {k: {'late': float(np.mean(v['late'])), 'hits': v['hits'], 'evals': float(np.mean(v['ev'])), 'ms': float(np.mean(v['ms']))} for k, v in b_agg.items()}
with open('/home/ubuntu/yuan-research-crossover/results_v2_fair.json', 'w') as f:
    json.dump(out, f, indent=2)
print("DONE_FAIR", flush=True)
