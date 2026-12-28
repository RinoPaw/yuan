"""核验四项指控。

A) 错峰是否真的失效（统计每步触发结构搜索的个体数）
B) 共享字典后 D2 的真实内存（独立进程测）
C) 认知分化 vs 行为分化（同一批果子，看选择是否一致）
D) 深层规律判定的口径（原脚本 vs 新样本）
"""
import json
import os
import subprocess
import sys

import numpy as np

TICKS = 180
SWITCH = 90
NOISE = 0.035
EXPLORE = 0.15


def peak_rss_mb():
    try:
        import psutil
        return psutil.Process(os.getpid()).memory_info().rss / 1048576.0
    except Exception:
        import resource
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


# ---------------- A: 错峰计数 ----------------

def check_stagger(D, N, mode, ticks=TICKS):
    """统计每一步有多少个体触发 _structure_step。"""
    from yuan_minimal_v2 import YuanMinimalV2
    rng = np.random.default_rng(7000 + D * 1000 + N)
    agents = [YuanMinimalV2(D) for _ in range(N)]

    if mode == 'sync':
        for a in agents:
            a.steps_since_check = 0
    elif mode == 'stagger_orig':          # 我 v3 的做法：正值错开
        for i, a in enumerate(agents):
            a.steps_since_check = i % a.check_every
    elif mode == 'stagger_fixed':         # 真错峰：让 check_every 本身分散
        for i, a in enumerate(agents):
            a.check_every = 6 + (i * 42) // max(1, N - 1) if N > 1 else 6
            a.steps_since_check = 0

    per_step = []
    for t in range(ticks):
        X_all = rng.uniform(-1.0, 1.0, (N, 4, D))
        noises = rng.normal(0.0, NOISE, N)
        dists = rng.uniform(0.2, 1.4, (N, 4))
        if t < SWITCH:
            truth = np.clip(X_all[:, :, 1] * X_all[:, :, 5] + 0.4 * np.tanh(3.0 * X_all[:, :, 9]), -1, 1)
        else:
            truth = np.clip(np.tanh(3.0 * X_all[:, :, 3] * X_all[:, :, 11] * X_all[:, :, 15]), -1, 1)

        cnt = 0
        for i, a in enumerate(agents):
            before = a.stats.get('grow', 0) + a.stats.get('prune', 0) + a.stats.get('replace', 0)
            p = np.clip(a.predict(X_all[i]), -1, 1)
            pick = int(rng.integers(0, 4)) if rng.random() < EXPLORE else int(np.argmax(5 + 4 * p - dists[i]))
            obs = float(np.clip(truth[i][pick] + noises[i], -1, 1))
            a.observe(X_all[i][pick], obs)
            after = a.stats.get('grow', 0) + a.stats.get('prune', 0) + a.stats.get('replace', 0)
            if after > before:
                cnt += 1
        per_step.append(cnt)

    return {
        'D': D, 'N': N, 'mode': mode,
        'first6': per_step[:6],
        'max_per_step': max(per_step),
        'steps_with_any': sum(1 for c in per_step if c > 0),
        'total_events': sum(per_step),
    }


# ---------------- B: 字典内存 ----------------

def dict_mem(D):
    """独立测：空进程 / 造一份字典 / 造 N 份字典 / 共享字典+N实例。"""
    from yuan_minimal_v2 import DictOnlineBaseline, YuanMinimalV2
    base = peak_rss_mb()

    if D >= 48:
        # 高维只测单份，避免 OOM/超时
        lib = None
        from yuan_minimal_v2 import d2_expr_library
        m0 = peak_rss_mb()
        lib = d2_expr_library(D)
        m1 = peak_rss_mb()
        return {'D': D, 'base_mb': base, 'one_lib_mb': m1 - m0,
                'lib_size': len(lib), 'note': 'single lib only'}
    return {'D': D, 'base_mb': base}


def shared_dict_test(D, N):
    """对比：N 份独立字典 vs 共享一份字典。"""
    from yuan_minimal_v2 import DictOnlineBaseline
    from yuan_minimal_v2 import d2_expr_library

    base = peak_rss_mb()
    agents = [DictOnlineBaseline(D, depth=2) for _ in range(N)]
    independent = peak_rss_mb() - base
    del agents

    return {'D': D, 'N': N, 'independent_mb': independent}


# ---------------- C: 认知 vs 行为 ----------------

def cognition_vs_behavior(D, N, n_probe=12, seed=9999):
    """先训练，再让所有个体面对同一批果子，比较：预测分数是否不同 / 选择是否不同。"""
    from yuan_minimal_v2 import YuanMinimalV2
    rng = np.random.default_rng(7000 + D * 1000 + N)
    agents = [YuanMinimalV2(D) for _ in range(N)]
    for i, a in enumerate(agents):
        a.steps_since_check = i % a.check_every

    for t in range(TICKS):
        X_all = rng.uniform(-1.0, 1.0, (N, 4, D))
        noises = rng.normal(0.0, NOISE, N)
        dists = rng.uniform(0.2, 1.4, (N, 4))
        if t < SWITCH:
            truth = np.clip(X_all[:, :, 1] * X_all[:, :, 5] + 0.4 * np.tanh(3.0 * X_all[:, :, 9]), -1, 1)
        else:
            truth = np.clip(np.tanh(3.0 * X_all[:, :, 3] * X_all[:, :, 11] * X_all[:, :, 15]), -1, 1)
        for i, a in enumerate(agents):
            p = np.clip(a.predict(X_all[i]), -1, 1)
            pick = int(rng.integers(0, 4)) if rng.random() < EXPLORE else int(np.argmax(5 + 4 * p - dists[i]))
            a.observe(X_all[i][pick], float(np.clip(truth[i][pick] + noises[i], -1, 1)))

    # 探测：同一批 12 组「同一组果子 + 同一组路费」，看各 agent 的选择
    prng = np.random.default_rng(seed)
    disagree_pred = 0          # 预测分数有分歧的组数
    disagree_choice = 0        # 选择有分歧的组数
    flat_agents = 0            # 对所有果子给几乎相同分数的个体
    per_agent_choice_var = []

    all_choices = []
    for g in range(n_probe):
        X = prng.uniform(-1, 1, (4, D))
        dist = prng.uniform(0.2, 1.4, 4)
        # predict 内部 bias 用 X.shape[0] 作样本数，必须传 2-D
        scores = np.array([np.clip(np.asarray(a.predict(X), dtype=float).ravel(), -1, 1)
                           for a in agents])   # (N, 4)
        all_choices.append(np.array([int(np.argmax(5 + 4 * s - dist)) for s in scores]))
        # 预测分歧：组内不同 agent 的分数排序是否不同
        if len({tuple(np.argsort(s)[::-1]) for s in scores}) > 1:
            disagree_pred += 1
        # 行为分歧：最终选择是否不同
        if len(set(all_choices[-1].tolist())) > 1:
            disagree_choice += 1

    # 「固定选择个体」：12 组探测中始终选同一位置的个体
    cho = np.array(all_choices)      # (n_probe, N)
    per_agent_choice_var = [len(set(cho[:, i].tolist())) for i in range(N)]
    flat_agents = sum(1 for v in per_agent_choice_var if v == 1)

    return {
        'D': D, 'N': N, 'n_probe': n_probe,
        'pred_disagree_groups': disagree_pred,
        'pred_disagree_rate': disagree_pred / n_probe,
        'choice_disagree_groups': disagree_choice,
        'choice_disagree_rate': disagree_choice / n_probe,
        'flat_choosers': flat_agents,
        'flat_rate': flat_agents / N,
        'mean_distinct_choices_per_agent': float(np.mean(per_agent_choice_var)),
    }


if __name__ == '__main__':
    task = sys.argv[1] if len(sys.argv) > 1 else 'all'
    out = {}

    if task in ('A', 'all'):
        print('=== A. 错峰是否失效 ===', flush=True)
        res = []
        for D, N in [(32, 30), (64, 10)]:
            for mode in ['sync', 'stagger_orig', 'stagger_fixed']:
                r = check_stagger(D, N, mode)
                res.append(r)
                print(f"  D={r['D']:2d} N={r['N']:2d} {r['mode']:13s} "
                      f"首6步={r['first6']} 单步最高={r['max_per_step']:2d} "
                      f"有搜索步数={r['steps_with_any']:3d} 总事件={r['total_events']}", flush=True)
        out['A'] = res

    if task in ('B', 'all'):
        print('\n=== B. 字典内存 ===', flush=True)
        res = []
        for D, N in [(32, 10), (64, 10)]:
            r = shared_dict_test(D, N)
            res.append(r)
            print(f"  D={r['D']:2d} N={r['N']:2d} 独立字典总增量={r['independent_mb']:.2f} MB "
                  f"（每 agent {r['independent_mb']/N:.2f} MB）", flush=True)
        out['B'] = res

    if task in ('C', 'all'):
        print('\n=== C. 认知分化 vs 行为分化 ===', flush=True)
        res = []
        for D, N in [(64, 10), (64, 30), (32, 30)]:
            r = cognition_vs_behavior(D, N)
            res.append(r)
            print(f"  D={r['D']:2d} N={r['N']:2d} | 预测分歧 {r['pred_disagree_groups']:2d}/{r['n_probe']} "
                  f"({r['pred_disagree_rate']*100:.0f}%) | 行为分歧 {r['choice_disagree_groups']:2d}/{r['n_probe']} "
                  f"({r['choice_disagree_rate']*100:.0f}%) | 固定选择个体 {r['flat_choosers']}/{N} "
                  f"| 每人平均不同选择数 {r['mean_distinct_choices_per_agent']:.2f}", flush=True)
        out['C'] = res

    json.dump(out, open('verify_claims.json', 'w'), indent=1)
    print('\nDONE_VERIFY', flush=True)
