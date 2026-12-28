"""v3 收口实验：修掉误清缓存 + 对照组升级到同等单步在线。

严格复用 run_minimal.py 的协议（REGIMES / SEEDS / 观测流 / 指标），只替换模型集合。
对比五臂：
  1. SparseOMP-D2+Fast   —— 原基线（每12步批量）
  2. SparseOMP-Online    —— 新公平基线（每步卡尔曼 + 逐步记忆，字典更大）
  3. Yuan-V2-Full        —— 补丁版
  4. Yuan-Minimal (v1)   —— 极简版，原「硬清缓存」
  5. Yuan-Minimal-v2     —— 极简版，衰减式换季检测（本次改动）
"""
import json, time, sys
import numpy as np

# 注意：run_minimal.py 的主循环在模块顶层，import 会重跑 v1 实验并覆盖结果文件。
# 故此处内联其协议常量（与 run_minimal.py 逐行核对一致）。
SEEDS = list(range(2000, 2016))
PHASE_LEN = 120


def eval_t(rule, X):
    if rule == 'A_01': return X[:, 0] * X[:, 1]
    if rule == 'B_0': return 0.8 * np.tanh(3.0 * X[:, 0])
    if rule == 'B_4': return 0.8 * np.tanh(3.0 * X[:, 4])
    if rule == 'D_79': return X[:, 7] * X[:, 9]
    if rule == 'C_01': return -(X[:, 0] * X[:, 1])
    if rule == 'H_th311': return np.tanh(3.0 * (X[:, 3] * X[:, 11]))
    if rule == 'H_mix': return 0.65 * (X[:, 2] * X[:, 8]) + 0.55 * np.tanh(3.0 * X[:, 14])
    if rule == 'H_par3': return X[:, 1] * X[:, 6] * X[:, 12]
    if rule == 'H_nth311': return -np.tanh(3.0 * (X[:, 3] * X[:, 11]))
    if rule == 'T_3way': return 2.5 * X[:, 1] * X[:, 6] * X[:, 12]
    if rule == 'T_n3way': return -2.5 * X[:, 1] * X[:, 6] * X[:, 12]
    if rule == 'T_xsq': return 1.5 * X[:, 0] * (X[:, 4] ** 2 - 1.0 / 3.0)
    if rule == 'T_tt': return np.tanh(3.0 * X[:, 2]) * np.tanh(3.0 * X[:, 9])
    raise ValueError(rule)


REGIMES = {
    'R1_lowD_d1':      (2,  ['A_01', 'B_0', 'A_01', 'C_01'], 2, 3),
    'R2_highD_d1':     (12, ['A_01', 'B_4', 'D_79', 'A_01', 'C_01', 'B_4'], 3, 4),
    'R4_highD_d2_org': (16, ['H_th311', 'H_mix', 'H_par3', 'H_th311', 'H_nth311', 'H_mix'], 3, 4),
    'R5_true_depth2':  (16, ['T_3way', 'T_xsq', 'T_tt', 'T_3way', 'T_n3way', 'T_tt'], 3, 4),
}

from models_v2 import YuanV2
from fair_baselines import SparseOMPFast
from yuan_minimal import YuanMinimal
from yuan_minimal_v2 import YuanMinimalV2
from sparse_omp_online import SparseOMPOnline

MODELS = [
    ('SparseOMP-D2+Fast', lambda D: SparseOMPFast(D, depth=2, memory=True, fast_adapt=True)),
    ('SparseOMP-Online',  lambda D: SparseOMPOnline(D, depth=2)),
    ('Yuan-V2-Full',      lambda D: YuanV2(D, max_depth=3, fast_adapt=True, energy_probe=True)),
    ('Yuan-Minimal-v1',   lambda D: YuanMinimal(D)),
    ('Yuan-Minimal-v2',   lambda D: YuanMinimalV2(D, mode='decay')),
]

KEYS = ['all', 'ret12', 'ret36', 'rev12', 'rev36', 'net', 'par', 'ms', 'ev', 'p1', 'p2', 'p3']


def run_one(name, D, rules, ret_idx, rev_idx):
    T = len(rules) * PHASE_LEN
    agg = {mn: {k: [] for k in KEYS + ['st']} for mn, _ in MODELS}
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        Xs = rng.uniform(-1.0, 1.0, (T, 4, D))
        dists = rng.uniform(0.2, 1.4, (T, 4))
        noises = rng.normal(0.0, 0.035, (T, 4))
        coins = rng.random(T)
        rpicks = rng.integers(0, 4, T)
        for mname, factory in MODELS:
            m = factory(D)
            t0 = time.perf_counter()
            mses, rt12, rt36, rv12, rv36, nets, pars, p1, p2, p3 = ([] for _ in range(10))
            for step in range(T):
                pidx = step // PHASE_LEN
                rule = rules[pidx]
                X = Xs[step]
                truth = np.clip(eval_t(rule, X), -1, 1)
                pred = np.clip(m.predict(X), -1, 1)
                mse = float(np.mean((pred - truth) ** 2))
                mses.append(mse)
                pos = step % PHASE_LEN
                if pidx == ret_idx:
                    if pos < 12: rt12.append(mse)
                    if pos < 36: rt36.append(mse)
                if pidx == rev_idx:
                    if pos < 12: rv12.append(mse)
                    if pos < 36: rv36.append(mse)
                if pidx == 0 and pos >= 60: p1.append(mse)
                if pidx == 1 and pos >= 60: p2.append(mse)
                if pidx == 2 and pos >= 60: p3.append(mse)
                if coins[step] < 0.18:
                    pick = int(rpicks[step])
                else:
                    pick = int(np.argmax(5 + 4 * pred - dists[step]))
                obs = float(np.clip(truth[pick] + noises[step, pick], -1, 1))
                nets.append(float(5 + 4 * obs - dists[step, pick]))
                pars.append(m.param_count())
                m.observe(X[pick], obs)
            a = agg[mname]
            a['all'].append(np.mean(mses)); a['ret12'].append(np.mean(rt12))
            a['ret36'].append(np.mean(rt36)); a['rev12'].append(np.mean(rv12))
            a['rev36'].append(np.mean(rv36)); a['net'].append(np.mean(nets))
            a['par'].append(np.mean(pars)); a['ms'].append((time.perf_counter() - t0) * 1000)
            a['ev'].append(getattr(m, 'cand_evals', 0))
            a['p1'].append(np.mean(p1)); a['p2'].append(np.mean(p2)); a['p3'].append(np.mean(p3))
            if hasattr(m, 'stats'):
                a['st'].append(dict(m.stats))
    return agg


def main():
    out = {}
    for name, cfg in REGIMES.items():
        agg = run_one(name, *cfg)
        print(f"\n=== {name} (D={cfg[0]}, seeds={SEEDS[0]}..{SEEDS[-1]}) ===", flush=True)
        print(f"{'Model':19s} | {'AllMSE':6s} | {'Ret12':6s} | {'Rev12':6s} | {'Rev36':6s} "
              f"| {'Net':5s} | {'P1/P2/P3':17s} | {'ms':6s} | {'evals':7s}", flush=True)
        out[name] = {}
        for mname, _ in MODELS:
            a = agg[mname]
            r = {k: float(np.mean(a[k])) for k in KEYS}
            if a['st']:
                allk = sorted({k for d in a['st'] for k in d})
                r['st'] = {k: round(float(np.mean([d.get(k, 0) for d in a['st']])), 2) for k in allk}
            out[name][mname] = r
            print(f"{mname:19s} | {r['all']:.4f} | {r['ret12']:.4f} | {r['rev12']:.4f} | "
                  f"{r['rev36']:.4f} | {r['net']:.3f} | {r['p1']:.3f}/{r['p2']:.3f}/{r['p3']:.3f} "
                  f"| {r['ms']:6.0f} | {r['ev']:7.0f}", flush=True)
            if mname.startswith('Yuan-Minimal'):
                print(f"    -> {r['st']}", flush=True)
    with open('results_v3.json', 'w') as f:
        json.dump(out, f, indent=2)
    print("\nDONE_V3", flush=True)


if __name__ == '__main__':
    main()
