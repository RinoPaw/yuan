"""进步测试：单个体，300 tick 学习曲线。

之前的全部实验都是「终点快照」——只在 t=90 / t=180 各测一次。
从没有一条曲线，所以「有没有变好」这件事其实从未被测量过。

本脚本每个 checkpoint 同时评估两条规则：
  mse_p1 = 固定验证集上对简单规则 p1 的误差
  mse_p3 = 同一验证集上对困难规则 p3 的误差
一次前向给出两个数，可看出「学会一个是否破坏另一个」。

判定（事后按下表，不调整）：
  A 学会并保持  : 最佳值出现在 t<=120，且终值 <= 1.2*最佳
  B 学了又忘    : 最佳值出现在 t<=120，且终值 >  2.0*最佳
  C 始终没学会  : 最佳值就是 t=0 的初值（改善 < 10%）
  D 平台        : 其余
"""
import json
import sys

import numpy as np

from yuan_minimal_v2 import YuanMinimalV2

D = 32
TICKS = 300
NOISE = 0.035
EXPLORE = 0.15
EVAL_N = 512


def rule_p1(X):
    return np.clip(X[:, 1] * X[:, 5] + 0.4 * np.tanh(3.0 * X[:, 9]), -1, 1)


def rule_p3(X):
    return np.clip(np.tanh(3.0 * X[:, 3] * X[:, 11] * X[:, 15]), -1, 1)


RULES = {'p1': rule_p1, 'p3': rule_p3}


def run(seed, seq):
    """seq: [(rule_name, n_ticks), ...] 顺序学习计划。"""
    rng = np.random.default_rng(seed)
    ag = YuanMinimalV2(D)

    rng_e = np.random.default_rng(20261224)
    Xe = rng_e.uniform(-1.0, 1.0, (EVAL_N, D))
    ye1 = rule_p1(Xe)
    ye3 = rule_p3(Xe)

    curve = []

    def snap(t):
        p = np.clip(np.asarray(ag.predict(Xe)).ravel(), -1, 1)
        curve.append({
            't': t,
            'mse_p1': float(np.mean((p - ye1) ** 2)),
            'mse_p3': float(np.mean((p - ye3) ** 2)),
            'n_expr': int(len(ag.brain.exprs)),
        })

    snap(0)
    t = 0
    for name, n in seq:
        rf = RULES[name]
        for _ in range(n):
            X = rng.uniform(-1.0, 1.0, (4, D))
            y = rf(X)
            p = np.clip(np.asarray(ag.predict(X)).ravel(), -1, 1)
            dist = rng.uniform(0.2, 1.4, 4)
            pick = (int(rng.integers(0, 4)) if rng.random() < EXPLORE
                    else int(np.argmax(5 + 4 * p - dist)))
            ag.observe(X[pick], float(np.clip(y[pick] + rng.normal(0, NOISE), -1, 1)))
            t += 1
            if t % 10 == 0:
                snap(t)
    return curve


def verdict(curve, key):
    vals = [c[key] for c in curve]
    ts = [c['t'] for c in curve]
    init, best = vals[0], min(vals)
    t_best = ts[vals.index(best)]
    final = vals[-1]
    if best >= init * 0.9:
        return 'C 没学会', t_best, init, best, final
    if t_best <= 120 and final <= best * 1.2:
        return 'A 学会并保持', t_best, init, best, final
    if t_best <= 120 and final > best * 2.0:
        return 'B 学了又忘', t_best, init, best, final
    return 'D 平台', t_best, init, best, final


CONFIGS = [
    ('p1 固定 300', [('p1', 300)]),
    ('p3 固定 300', [('p3', 300)]),
    ('p1→p3 换', [('p1', 150), ('p3', 150)]),
    ('p3→p1 换', [('p3', 150), ('p1', 150)]),
]

SEEDS = [9101, 9102, 9103, 9104, 9105]

if __name__ == '__main__':
    all_out = {}
    for label, seq in CONFIGS:
        runs = [run(s, seq) for s in SEEDS]
        all_out[label] = runs

        print(f"\n{'='*76}")
        print(f"### {label}   (中位 5 seed)")
        print(f"{'t':>4} | {'mse_p1':>9} | {'mse_p3':>9} | {'n_expr':>6}")
        print('-' * 76)
        for i in range(len(runs[0])):
            row = [np.median([r[i][k] for r in runs])
                   for k in ('t', 'mse_p1', 'mse_p3', 'n_expr')]
            print(f"{int(row[0]):>4} | {row[1]:>9.5f} | {row[2]:>9.5f} | {int(row[3]):>6}")

        for key, tag in (('mse_p1', 'p1'), ('mse_p3', 'p3')):
            med = []
            for c in range(len(runs[0])):
                med.append({
                    't': runs[0][c]['t'],
                    key: float(np.median([r[c][key] for r in runs])),
                })
            v, tb, ini, be, fi = verdict(med, key)
            print(f"  [{tag}] {v:12s} 最佳@{tb:3d}  初={ini:.5f} 最佳={be:.5f} 末={fi:.5f}"
                  f"  末/最佳={fi/be if be > 0 else float('inf'):.2f}x")

    with open('prog_curve.json', 'w', encoding='utf-8') as f:
        json.dump(all_out, f)
    print('\nDONE_PROG', flush=True)
