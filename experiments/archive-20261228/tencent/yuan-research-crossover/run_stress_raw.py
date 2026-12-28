"""S 系列复现：逐种子存档 + 补齐 S6 的 12 种子 D2 对照。

动机（三条测量问题）：
  1) results_stress.json 只存均值 -> 无法做配对 CI，S2/S5 的「全场第一」
     差值是 0.0002~0.0006，必须用配对检验判定是否只是噪声。
  2) S6 的 Dict-D2 只跑了单种子（seed 3000），却与 12 种子的均值并列比较，口径不一致。
     本脚本让 D2 在 S6 上也跑满 12 种子。
  3) 存逐种子 ms/ev，便于检查「62 倍搜索量」是否与耗时一致。

严格复用 run_stress_suite.py 的 make_X / eval_stress_rule / TESTS / SEEDS，不改协议。
"""
import json, time
import numpy as np
from models_v2 import OnlineMLPMem
from yuan_minimal_v2 import YuanMinimalV2, DictOnlineBaseline
from run_stress_suite import SEEDS, make_X, eval_stress_rule, TESTS

OUT = 'results_stress_raw.json'


def run_test(name, D, phase_len, rules, noise_std, corr, include_d2, force_d2=True):
    T = len(rules) * phase_len
    arms = ['Dict-D1-Online', 'Dict-D2-Online', 'OnlineMLP+Mem', 'Yuan-Minimal-v2']
    raw = {a: [] for a in arms}
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        Xs = make_X(rng, T, D, corr=corr)
        dists = rng.uniform(0.2, 1.4, (T, 4))
        noises = rng.normal(0.0, noise_std, (T, 4))
        coins = rng.random(T); rpicks = rng.integers(0, 4, T)
        lib = {
            'Dict-D1-Online':  lambda: DictOnlineBaseline(D, depth=1),
            'Dict-D2-Online':  lambda: DictOnlineBaseline(D, depth=2),
            'OnlineMLP+Mem':   lambda: OnlineMLPMem(D, H=32, lr=0.03, epochs=35, seed=seed),
            'Yuan-Minimal-v2': lambda: YuanMinimalV2(D),
        }
        for a in arms:
            m = lib[a](); t0 = time.perf_counter()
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
            raw[a].append({
                'seed': seed, 'all': float(np.mean(mses)), 'late': float(np.mean(late_m)),
                'net': float(np.mean(nets)), 'par': float(np.mean(pars)),
                'ms': (time.perf_counter() - t0) * 1000.0,
                'ev': float(getattr(m, 'cand_evals', 0)),
                'st': dict(getattr(m, 'stats', {})),
            })
        print(f"  [{name}] seed {seed} ok", flush=True)
    return raw


if __name__ == '__main__':
    out = {}
    for cfg in TESTS:
        print(f"\n=== {cfg[0]} ===", flush=True)
        out[cfg[0]] = run_test(*cfg)
    json.dump(out, open(OUT, 'w'), separators=(',', ':'))
    print("\nDONE_RAW", flush=True)
