"""第 N 次适应耗时：p1/p3 交替 6 段，16 种子。

问题：同一个体第 N 次遇到同类环境，需要多少 tick 恢复到可用水平？
预期若「有进步」：p1 的三次（段1/3/5）应单调下降；p3 的三次（段2/4/6）同理。

判据（跑前冻结，不再改）：
  recovery(thr) = 该段内第一次出现 mse <= thr 的 tick 偏移（1..120）
                  未达到则记 121（右删失）
  thr 取 1e-2 与 1e-3 两档，两档都要报。
  配对比较在同一 seed 内做，用 bootstrap 95% CI。

协议与之前完全一致：4 个候选、argmax(5+4p-dist)、EXPLORE=0.15、NOISE=0.035。
评估集固定（seed 20261224，512 点），每 5 tick 评估一次，只为观测，不参与学习。
"""
import json
import sys

import numpy as np

from yuan_minimal_v2 import YuanMinimalV2

D = 32
SEG = 120
NSEG = 6
NOISE = 0.035
EXPLORE = 0.15
EVAL_N = 512
THRS = (1e-2, 1e-3)

RULE_SEQ = ['p1', 'p3', 'p1', 'p3', 'p1', 'p3']  # p1 段号 1,3,5；p3 段号 2,4,6


def f1(X):
    return np.clip(X[:, 1] * X[:, 5] + 0.4 * np.tanh(3.0 * X[:, 9]), -1, 1)


def f3(X):
    return np.clip(np.tanh(3.0 * X[:, 3] * X[:, 11] * X[:, 15]), -1, 1)


RULES = {'p1': f1, 'p3': f3}


def run_one(seed):
    rng = np.random.default_rng(seed)
    ag = YuanMinimalV2(D)

    rng_e = np.random.default_rng(20261224)
    Xe = rng_e.uniform(-1.0, 1.0, (EVAL_N, D))
    Ye = {'p1': f1(Xe), 'p3': f3(Xe)}

    segs = []
    for si, name in enumerate(RULE_SEQ):
        rf = RULES[name]
        ye = Ye[name]
        trace = []          # [(offset, mse)]
        for k in range(1, SEG + 1):
            X = rng.uniform(-1.0, 1.0, (4, D))
            y = rf(X)
            p = np.clip(np.asarray(ag.predict(X)).ravel(), -1, 1)
            dist = rng.uniform(0.2, 1.4, 4)
            pick = (int(rng.integers(0, 4)) if rng.random() < EXPLORE
                    else int(np.argmax(5 + 4 * p - dist)))
            ag.observe(X[pick], float(np.clip(y[pick] + rng.normal(0, NOISE), -1, 1)))

            if k % 5 == 0 or k == 1:
                pv = np.clip(np.asarray(ag.predict(Xe)).ravel(), -1, 1)
                trace.append((k, float(np.mean((pv - ye) ** 2))))

        rec = {}
        for thr in THRS:
            key = f'{thr:.0e}'
            hit = next((k for k, m in trace if m <= thr), None)
            rec[key] = hit if hit is not None else SEG + 1
        ms = [m for _, m in trace]
        segs.append({
            'seg': si + 1,
            'rule': name,
            'start_mse': trace[0][1],
            'best_mse': min(ms),
            'final_mse': ms[-1],
            'recovery': rec,
            'n_expr': int(len(ag.brain.exprs)),
            'bank': int(len(ag.bank)),
            'trace': trace,
        })
    return {'seed': seed, 'D': D, 'segs': segs}


SEEDS = list(range(9101, 9117))   # 16 个

if __name__ == '__main__':
    out = []
    for s in SEEDS:
        r = run_one(s)
        out.append(r)
        line = ' '.join(f"{g['rule']}:{g['recovery']['1e-02']:3d}/{g['recovery']['1e-03']:3d}"
                        for g in r['segs'])
        print(f"seed {s} | {line} | bank {r['segs'][-1]['bank']}", flush=True)

    with open('prog_n.json', 'w', encoding='utf-8') as fh:
        json.dump(out, fh)
    print('DONE_PROG_N', flush=True)
