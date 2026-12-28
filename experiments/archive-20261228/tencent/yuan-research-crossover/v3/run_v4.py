"""v4 最终实验：向量化 HSIC（消除耗时混杂） + 逐种子原始数据存档（支持配对 CI）。

四臂：
  SparseOMP-D2+Fast   原基线（每12步批量）—— 复现基准
  SparseOMP-Online    公平基线（每步卡尔曼 + 逐步记忆，D2 全字典）
  Yuan-Minimal-v1     极简版原版（硬清缓存）—— 复现基准
  Yuan-Minimal-v2     极简版 + 衰减式换季检测

另存每 (regime, model, seed) 的细粒度指标，供配对检验。
"""
import json, time, sys
import numpy as np

from run_v3 import REGIMES, SEEDS, PHASE_LEN, eval_t, MODELS

OUT_RAW = 'results_v4_raw.json'
OUT_SUM = 'results_v4.json'

KEYS = ['all', 'ret12', 'ret36', 'rev12', 'rev36', 'net', 'par', 'ms', 'ev', 'p1', 'p2', 'p3']


def run_regime(name, D, rules, ret_idx, rev_idx):
    T = len(rules) * PHASE_LEN
    raw = {mn: [] for mn, _ in MODELS}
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
            raw[mname].append({
                'seed': seed,
                'all': float(np.mean(mses)), 'ret12': float(np.mean(rt12)),
                'ret36': float(np.mean(rt36)), 'rev12': float(np.mean(rv12)),
                'rev36': float(np.mean(rv36)), 'net': float(np.mean(nets)),
                'par': float(np.mean(pars)), 'ms': (time.perf_counter() - t0) * 1000,
                'ev': float(getattr(m, 'cand_evals', 0)),
                'p1': float(np.mean(p1)), 'p2': float(np.mean(p2)), 'p3': float(np.mean(p3)),
                'st': dict(getattr(m, 'stats', {})),
            })
        print(f"  [{name}] seed {seed} done", flush=True)
    return raw


def main():
    raw_all, summary = {}, {}
    for name, cfg in REGIMES.items():
        print(f"\n=== {name} (D={cfg[0]}) ===", flush=True)
        raw = run_regime(name, *cfg)
        raw_all[name] = raw
        summary[name] = {}
        print(f"{'Model':19s} | {'AllMSE':7s} | {'Ret12':7s} | {'Rev12':7s} | {'Net':6s} "
              f"| {'P1/P2/P3':18s} | {'ms':6s}", flush=True)
        for mname, _ in MODELS:
            rows = raw[mname]
            r = {k: float(np.mean([x[k] for x in rows])) for k in KEYS}
            sd = {k: float(np.std([x[k] for x in rows], ddof=1)) for k in ['all', 'ret12', 'rev12']}
            r['sd'] = sd
            st = {}
            if rows[0]['st']:
                allk = sorted({k for x in rows for k in x['st']})
                st = {k: round(float(np.mean([x['st'].get(k, 0) for x in rows])), 2) for k in allk}
            r['st'] = st
            summary[name][mname] = r
            print(f"{mname:19s} | {r['all']:.4f} | {r['ret12']:.4f} | {r['rev12']:.4f} | "
                  f"{r['net']:.3f} | {r['p1']:.3f}/{r['p2']:.3f}/{r['p3']:.3f} | {r['ms']:6.0f}", flush=True)
            if st:
                print(f"    -> {st}", flush=True)
    json.dump(raw_all, open(OUT_RAW, 'w'), separators=(',', ':'))
    json.dump(summary, open(OUT_SUM, 'w'), indent=2)
    print("\nDONE_V4", flush=True)


if __name__ == '__main__':
    main()
