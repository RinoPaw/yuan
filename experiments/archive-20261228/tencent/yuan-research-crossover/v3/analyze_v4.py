"""配对统计：v2 vs 公平基线 SparseOMP-Online，逐种子配对差 + t 区间。

项目纪律（见 review-r0a1 各轮）：单看均值不可，必须配对；16 种子 df=15, t_crit=2.131。
同时报 v1 vs v2（本次改动的净效应）与 v2 vs 原暴力基线（Gemini 原表口径）。
"""
import json
import numpy as np

T_CRIT = 2.131  # df=15, 95%
raw = json.load(open('results_v4_raw.json'))
METRICS = ['all', 'ret12', 'rev12', 'ret36', 'net', 'p1', 'p2', 'p3']


def paired(a_rows, b_rows, key):
    """返回 b - a 的配对差均值/CI/胜率（越小越好，除 net 越大越好）。"""
    da = np.array([r[key] for r in a_rows])
    db = np.array([r[key] for r in b_rows])
    d = db - da
    n = len(d)
    m = float(np.mean(d))
    se = float(np.std(d, ddof=1) / np.sqrt(n))
    lo, hi = m - T_CRIT * se, m + T_CRIT * se
    wins = int(np.sum(d < 0))  # b 更小 = b 更好
    return m, lo, hi, wins, n


def report(title, A, B, aname, bname):
    print(f"\n### {title}")
    print(f"{'metric':7s} | {'Δ(' + bname[:10] + '-' + aname[:10] + ')':>16s} | {'95% CI':>22s} | {'胜/总':>7s} | 显著")
    for k in METRICS:
        m, lo, hi, w, n = paired(raw_reg[A], raw_reg[B], k)
        sig = '★' if (lo > 0 or hi < 0) else ''
        if k == 'net':
            w = int(np.sum(np.array([r[k] for r in raw_reg[B]]) > np.array([r[k] for r in raw_reg[A]])))
        print(f"{k:7s} | {m:+16.4f} | [{lo:+.4f}, {hi:+.4f}] | {w:3d}/{n:<3d} | {sig}")


for reg in ['R1_lowD_d1', 'R2_highD_d1', 'R4_highD_d2_org', 'R5_true_depth2']:
    raw_reg = raw[reg]
    print(f"\n{'='*78}\n{reg}\n{'='*78}")
    report('v2 减去 公平基线 SparseOMP-Online（负= v2 更好）',
           'SparseOMP-Online', 'Yuan-Minimal-v2', 'OMPOnline', 'v2')
    report('v2 减去 原暴力基线 SparseOMP-D2+Fast（负= v2 更好）',
           'SparseOMP-D2+Fast', 'Yuan-Minimal-v2', 'OMPD2Fast', 'v2')
    report('v2 减去 v1（本次改动的净效应）',
           'Yuan-Minimal-v1', 'Yuan-Minimal-v2', 'v1', 'v2')

print(f"\n\n{'='*78}\n换季检测触发次数（v1 硬清 vs v2 衰减）\n{'='*78}")
print(f"{'regime':20s} | {'v1 resets':>10s} | {'v2 resets':>10s} | {'v2 decays':>10s}")
for reg in ['R1_lowD_d1', 'R2_highD_d1', 'R4_highD_d2_org', 'R5_true_depth2']:
    v1 = np.mean([r['st'].get('resets', 0) for r in raw[reg]['Yuan-Minimal-v1']])
    v2r = np.mean([r['st'].get('resets', 0) for r in raw[reg]['Yuan-Minimal-v2']])
    v2d = np.mean([r['st'].get('decays', 0) for r in raw[reg]['Yuan-Minimal-v2']])
    print(f"{reg:20s} | {v1:10.2f} | {v2r:10.2f} | {v2d:10.2f}")

print(f"\n\n{'='*78}\n耗时对比（ms，向量化 HSIC 之后）\n{'='*78}")
print(f"{'regime':20s} | {'OMP-Online':>11s} | {'v1':>8s} | {'v2':>8s} | {'v2/OMP':>7s}")
for reg in ['R1_lowD_d1', 'R2_highD_d1', 'R4_highD_d2_org', 'R5_true_depth2']:
    o = np.mean([r['ms'] for r in raw[reg]['SparseOMP-Online']])
    a = np.mean([r['ms'] for r in raw[reg]['Yuan-Minimal-v1']])
    b = np.mean([r['ms'] for r in raw[reg]['Yuan-Minimal-v2']])
    print(f"{reg:20s} | {o:11.0f} | {a:8.0f} | {b:8.0f} | {b/o:7.2f}x")
